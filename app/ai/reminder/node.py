from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.appliance.models import ApplianceLookup
from app.ai.reminder.models import ReminderRequest
from app.ai.reminder.parser import ReminderParser
from app.ai.shared.tracing import observe_step
from app.ai.shared.utils import format_conversation_history, get_last_user_message
from app.ai.state import HomeOpsState
from app.schemas.reminder import ReminderCreate
from app.services.appliance_service import ApplianceService
from app.services.reminder_service import ReminderService


class ReminderNode:
    def __init__(self, db: Session):
        self.parser = ReminderParser()
        self.service = ReminderService(db)
        self.appliance_service = ApplianceService(db)

    def __call__(self, state: HomeOpsState) -> dict:
        print("\n========== REMINDER NODE ==========")

        user_message = get_last_user_message(state["messages"])
        history = format_conversation_history(state["messages"])
        user_id: UUID = state["user_id"]

        observation_context = observe_step(
            "Reminder",
            as_type="tool",
            metadata={"user_id": str(user_id)},
            input_data={"message": user_message},
        )

        with observation_context as observation:
            try:
                extracted = self.parser.extract(user_message, history)
                print(f"Extracted: {extracted}")

                result = self._resolve(extracted, user_id)

                print(f"Error: {result['reminder_error']}")
                print(f"Created reminder: {bool(result['created_reminder'])}")
                print(f"Dismissed reminder: {bool(result['dismissed_reminder'])}")
                print(f"Reminder list: {len(result['reminder_list'] or [])}")
                print("====================================\n")

                if observation is not None:
                    observation.update(
                        output={
                            "error": result["reminder_error"],
                            "created_reminder": bool(result["created_reminder"]),
                            "dismissed_reminder": bool(result["dismissed_reminder"]),
                            "reminder_count": len(result["reminder_list"] or []),
                        }
                    )

                return result
            except Exception as exc:
                if observation is not None:
                    observation.update(
                        output={"error": str(exc)},
                        level="ERROR",
                        status_message=str(exc),
                    )
                raise

    def _result(
        self,
        *,
        created_reminder=None,
        dismissed_reminder=None,
        reminder_list=None,
        error: str | None = None,
    ) -> dict:
        return {
            "created_reminder": created_reminder,
            "dismissed_reminder": dismissed_reminder,
            "reminder_list": reminder_list,
            "reminder_error": error,
        }

    def _resolve(self, extracted: ReminderRequest, user_id: UUID) -> dict:
        if extracted.intent == "list":
            reminders = self.service.get_active(user_id)
            return self._result(reminder_list=reminders)

        if extracted.intent == "cancel":
            return self._resolve_cancel(extracted, user_id)

        # Default to 'create' — the supervisor only routes here when it
        # already believes the message is about setting a reminder.
        return self._resolve_create(extracted, user_id)

    def _resolve_create(self, extracted: ReminderRequest, user_id: UUID) -> dict:
        if not extracted.title and not extracted.due_date:
            return self._result(error="What would you like to be reminded about, and when?")
        if not extracted.title:
            return self._result(error="What would you like to be reminded about?")
        if not extracted.due_date:
            return self._result(error=f"When should I remind you to {extracted.title[0].lower()}{extracted.title[1:]}?")

        due_date = self._parse_date(extracted.due_date)
        if due_date is None:
            return self._result(
                error="I couldn't quite parse that date — could you give a specific date, e.g. 2026-08-15?"
            )

        # Conversation history is re-parsed on every turn, so an
        # already-created reminder can resurface here. Skip the duplicate
        # silently rather than re-confirming the same thing every turn.
        existing = self.service.find_active_by_title(user_id, extracted.title)
        if existing:
            return self._result()

        appliance_id, error = self._resolve_appliance(extracted, user_id)
        if error:
            return self._result(error=error)

        reminder = self.service.create(
            ReminderCreate(
                title=extracted.title,
                reminder_type="custom",
                due_date=due_date,
                appliance_id=appliance_id,
            ),
            user_id,
        )
        return self._result(created_reminder=reminder)

    def _resolve_appliance(self, extracted: ReminderRequest, user_id: UUID) -> tuple[UUID | None, str | None]:
        # Only attempt a lookup if the user actually referenced an appliance —
        # most reminders (e.g. "renew my insurance") have nothing to match.
        if not any(
            [extracted.appliance_name, extracted.appliance_type, extracted.brand, extracted.model, extracted.room_name]
        ):
            return None, None

        lookup = ApplianceLookup(
            brand=extracted.brand,
            model=extracted.model,
            appliance_type=extracted.appliance_type,
            room=extracted.room_name,
            appliance_name=extracted.appliance_name,
        )
        matches = self.appliance_service.find_matching(user_id=user_id, lookup=lookup)

        if len(matches) == 1:
            return matches[0].id, None

        if len(matches) > 1:
            names = ", ".join(appliance.name for appliance in matches)
            return None, f"Which appliance is this reminder for? I found more than one match: {names}."

        # No match found — don't block the reminder over it, just leave it
        # unlinked to a specific appliance.
        return None, None

    def _resolve_cancel(self, extracted: ReminderRequest, user_id: UUID) -> dict:
        if not extracted.target_description:
            return self._result(error="Which reminder would you like to cancel?")

        candidates = self.service.get_active(user_id)
        matches = self._match_reminders(candidates, extracted.target_description)

        if not matches:
            return self._result(
                error=f"I couldn't find a reminder matching '{extracted.target_description}'."
            )

        if len(matches) > 1:
            names = ", ".join(reminder.title for reminder in matches)
            return self._result(error=f"Which reminder do you mean? I found: {names}.")

        dismissed = self.service.dismiss(matches[0].id, user_id)
        return self._result(dismissed_reminder=dismissed)

    @staticmethod
    def _match_reminders(reminders, target_description: str) -> list:
        target = target_description.casefold()
        target_words = {word for word in target.split() if len(word) >= 3}

        matches = []
        for reminder in reminders:
            title = (reminder.title or "").casefold()
            if not title:
                continue
            if target in title or title in target:
                matches.append(reminder)
                continue
            title_words = title.split()
            if any(tw in word or word in tw for tw in target_words for word in title_words):
                matches.append(reminder)
        return matches

    @staticmethod
    def _parse_date(value: str | None) -> datetime | None:
        if not value:
            return None
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None
