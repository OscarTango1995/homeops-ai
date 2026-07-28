from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.ai.maintenance.models import MaintenanceRequest
from app.ai.maintenance.parser import MaintenanceParser
from app.ai.shared.tracing import observe_step
from app.ai.shared.utils import format_conversation_history, get_last_user_message
from app.ai.state import HomeOpsState
from app.schemas.maintenance_record import MaintenanceRecordUpdate
from app.services.maintenance_record_service import MaintenanceRecordService


class MaintenanceNode:
    """
    Reports on and updates the user's maintenance schedule. Reading
    (listing what's due/overdue/logged) never writes anything. Marking a
    task complete is the one write action this agent performs — it updates
    an already-scheduled MaintenanceRecord's performed_at, it never creates
    a new one (creation only happens via the scheduling form or manual
    ingestion).
    """

    def __init__(self, db: Session):
        self.parser = MaintenanceParser()
        self.service = MaintenanceRecordService(db)

    def __call__(self, state: HomeOpsState) -> dict:
        print("\n========== MAINTENANCE NODE ==========")

        user_message = get_last_user_message(state["messages"])
        history = format_conversation_history(state["messages"])
        user_id: UUID = state["user_id"]
        appliances = state.get("appliances", [])

        observation_context = observe_step(
            "Maintenance",
            as_type="tool",
            metadata={"user_id": str(user_id), "appliance_count": len(appliances)},
            input_data={"message": user_message},
        )

        with observation_context as observation:
            try:
                extracted = self.parser.extract(user_message, history)
                print(f"Extracted: {extracted}")

                result = self._resolve(extracted, user_id, appliances)

                print(f"Error: {result['maintenance_error']}")
                print(f"Records returned: {len(result['maintenance_records'] or [])}")
                print(f"Completed: {bool(result['completed_maintenance_record'])}")
                print(f"Next occurrence scheduled: {bool(result['next_maintenance_occurrence'])}")
                print("=======================================\n")

                if observation is not None:
                    observation.update(
                        output={
                            "error": result["maintenance_error"],
                            "record_count": len(result["maintenance_records"] or []),
                            "completed": bool(result["completed_maintenance_record"]),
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
        maintenance_records=None,
        completed=None,
        next_occurrence=None,
        error: str | None = None,
    ) -> dict:
        return {
            "maintenance_records": maintenance_records,
            "completed_maintenance_record": completed,
            "next_maintenance_occurrence": next_occurrence,
            "maintenance_error": error,
        }

    def _resolve(self, extracted: MaintenanceRequest, user_id: UUID, appliances: list) -> dict:
        if extracted.action == "complete":
            return self._resolve_complete(extracted, user_id, appliances)

        return self._resolve_list(user_id, appliances)

    def _resolve_list(self, user_id: UUID, appliances: list) -> dict:
        if len(appliances) == 1:
            records = self.service.get_all(appliances[0].id, user_id)
        else:
            records = self.service.get_all_for_user(user_id)

        return self._result(maintenance_records=records)

    def _resolve_complete(self, extracted: MaintenanceRequest, user_id: UUID, appliances: list) -> dict:
        if not extracted.target_description:
            return self._result(error="Which maintenance task would you like to mark as completed?")

        if len(appliances) == 1:
            candidates = self.service.get_all(appliances[0].id, user_id)
        else:
            candidates = self.service.get_all_for_user(user_id)

        pending = [record for record in candidates if not record.performed_at]
        matches = self._match_records(pending, extracted.target_description)

        if not matches:
            return self._result(
                error=f"I couldn't find a scheduled maintenance task matching '{extracted.target_description}'."
            )

        if len(matches) > 1:
            names = ", ".join(record.maintenance_type for record in matches)
            return self._result(error=f"Which task do you mean? I found: {names}.")

        completed = self.service.update(
            matches[0].id,
            MaintenanceRecordUpdate(performed_at=datetime.utcnow()),
            user_id,
        )
        next_occurrence = getattr(completed, "next_occurrence", None)
        return self._result(completed=completed, next_occurrence=next_occurrence)

    # Generic verbs/filler words that show up in nearly every maintenance
    # task title (e.g. "Replace water filters", "Change air filter", "Clean
    # refrigerator coils"). Matching on these alone causes false ambiguity —
    # asking "replace/clean/change" would spuriously match almost every task
    # a user has, regardless of what's actually being replaced or cleaned.
    _GENERIC_WORDS = {
        "the", "a", "an", "my", "for", "task", "maintenance", "one", "it", "that", "this",
        "just", "did", "done", "do", "doing", "finished", "complete", "completed",
        "mark", "marked", "replace", "replaced", "replacing", "change", "changed", "changing",
        "clean", "cleaned", "cleaning", "check", "checked", "checking",
        "inspect", "inspected", "inspecting", "service", "serviced", "servicing",
        "schedule", "scheduled", "scheduling",
    }

    @classmethod
    def _match_records(cls, records: list, target_description: str) -> list:
        target = target_description.casefold()
        target_words = {
            word for word in target.split() if len(word) >= 3 and word not in cls._GENERIC_WORDS
        }

        matches = []
        for record in records:
            title = (record.maintenance_type or "").casefold()
            if not title:
                continue
            if target in title or title in target:
                matches.append(record)
                continue

            if not target_words:
                # Nothing specific enough left to match on (e.g. "did the task") —
                # require the literal containment check above instead of guessing.
                continue

            title_words = title.split()
            # Every remaining significant word from the user's phrase must show
            # up in the title (as a substring match either direction) — a
            # single shared generic verb is no longer enough on its own.
            if all(
                any(tw in word or word in tw for word in title_words)
                for tw in target_words
            ):
                matches.append(record)
        return matches
