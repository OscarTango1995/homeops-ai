import asyncio
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

import httpx
from sqlalchemy.orm import Session

from app.ai.appliance.models import ApplianceLookup
from app.ai.asset.models import AssetCreationRequest
from app.ai.asset.parser import AssetParser
from app.ai.shared.tracing import observe_step
from app.ai.shared.utils import format_conversation_history, get_last_user_message
from app.ai.state import HomeOpsState
from app.schemas.appliance import ApplianceCreate, ApplianceUpdate
from app.schemas.home import HomeCreate, HomeUpdate
from app.schemas.manual import ManualCreate
from app.schemas.room import RoomCreate, RoomUpdate
from app.services.appliance_service import ApplianceService
from app.services.home_service import HomeService
from app.services.inngest_service import InngestService
from app.services.manual_service import ManualService
from app.services.research_service import TavilySearchClient
from app.services.room_service import RoomService
from app.services.upload_utils import resolve_upload_dir, safe_upload_name


class AssetCreationNode:
    def __init__(self, db: Session):
        self.parser = AssetParser()
        self.home_service = HomeService(db)
        self.room_service = RoomService(db)
        self.appliance_service = ApplianceService(db)
        self.manual_service = ManualService(db)
        self.search_client = TavilySearchClient()
        self._http_get = httpx.get

    def __call__(self, state: HomeOpsState) -> dict:
        print("\n========== ASSET NODE ==========")

        user_message = get_last_user_message(state["messages"])
        history = format_conversation_history(state["messages"])
        user_id: UUID = state["user_id"]
        attachment = state.get("attachment")

        observation_context = observe_step(
            "Asset",
            as_type="tool",
            metadata={"user_id": str(user_id), "has_attachment": bool(attachment)},
            input_data={"message": user_message},
        )

        with observation_context as observation:
            try:
                extracted = self.parser.extract(user_message, history)
                print(f"Extracted: {extracted}")

                result = self._resolve(extracted, user_id, attachment)

                print(f"Operation: {extracted.operation}")
                print(f"Error: {result['asset_creation_error']}")
                print(f"Created home: {bool(result['created_home'])}")
                print(f"Created room: {bool(result['created_room'])}")
                print(f"Created appliance: {bool(result['created_appliance'])}")
                print(f"Updated appliance: {bool(result['updated_appliance'])}")
                print(f"Created manual: {bool(result['created_manual'])} (source: {result['manual_source']})")
                print(f"Home list: {len(result['home_list'] or [])}")
                print(f"Room list: {len(result['room_list'] or [])}")
                print(f"Updated home: {bool(result['updated_home'])}")
                print(f"Updated room: {bool(result['updated_room'])}")
                print(f"Deleted home: {bool(result['deleted_home'])}")
                print(f"Deleted room: {bool(result['deleted_room'])}")
                print(f"Deleted appliance: {bool(result['deleted_appliance'])}")
                print("================================\n")

                if observation is not None:
                    observation.update(
                        output={
                            "operation": extracted.operation,
                            "error": result["asset_creation_error"],
                            "created_home": bool(result["created_home"]),
                            "created_room": bool(result["created_room"]),
                            "created_appliance": bool(result["created_appliance"]),
                            "updated_appliance": bool(result["updated_appliance"]),
                            "created_manual": bool(result["created_manual"]),
                            "manual_source": result["manual_source"],
                            "home_list_count": len(result["home_list"] or []),
                            "room_list_count": len(result["room_list"] or []),
                            "updated_home": bool(result["updated_home"]),
                            "updated_room": bool(result["updated_room"]),
                            "deleted_home": bool(result["deleted_home"]),
                            "deleted_room": bool(result["deleted_room"]),
                            "deleted_appliance": bool(result["deleted_appliance"]),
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
        created_home=None,
        created_room=None,
        created_appliance=None,
        updated_appliance=None,
        created_manual=None,
        manual_source: str | None = None,
        error: str | None = None,
        home_list=None,
        room_list=None,
        appliances=None,
        updated_home=None,
        updated_room=None,
        deleted_home=None,
        deleted_room=None,
        deleted_appliance=None,
    ) -> dict:
        return {
            "created_home": created_home,
            "created_room": created_room,
            "created_appliance": created_appliance,
            "updated_appliance": updated_appliance,
            "created_manual": created_manual,
            "manual_source": manual_source if created_manual else None,
            "asset_creation_error": error,
            "home_list": home_list,
            "room_list": room_list,
            "appliances": appliances,
            "updated_home": updated_home,
            "updated_room": updated_room,
            "deleted_home": deleted_home,
            "deleted_room": deleted_room,
            "deleted_appliance": deleted_appliance,
        }

    def _resolve(self, extracted: AssetCreationRequest, user_id: UUID, attachment: dict | None) -> dict:
        if extracted.operation == "list":
            return self._resolve_list(extracted, user_id)

        if extracted.operation == "delete":
            return self._resolve_delete(extracted, user_id)

        if extracted.operation == "update":
            return self._resolve_update(extracted, user_id)

        # operation == "create" (default) — everything below is the existing
        # creation / manual-attach flow, unchanged.

        # A manual was attached: first check whether it belongs to an appliance
        # the user already owns before assuming a brand-new one is being added.
        if attachment is not None:
            lookup = ApplianceLookup(
                brand=extracted.brand,
                model=extracted.model,
                appliance_type=extracted.appliance_type,
                room=extracted.room_name,
                appliance_name=extracted.appliance_name,
            )
            matches = self.appliance_service.find_matching(user_id=user_id, lookup=lookup)

            if len(matches) == 1:
                manual = self._create_manual(matches[0].id, user_id, attachment)
                return self._result(created_manual=manual, manual_source="upload")

            if len(matches) > 1:
                names = ", ".join(appliance.name for appliance in matches)
                return self._result(
                    error=f"I found more than one appliance this could be for: {names}. Which one is this manual for?"
                )

            # No existing appliance matched — fall through and create a new one.

        if extracted.find_manual_online:
            return self._handle_find_manual_online(extracted, user_id)

        # A room or home was explicitly requested on its own — do not fall
        # through into the appliance checklist for these, they're standalone
        # actions with their own required fields.
        if extracted.creation_target == "room":
            return self._resolve_room_creation(extracted, user_id)

        if extracted.creation_target == "home":
            return self._resolve_new_home(extracted, user_id)

        # Do not touch the database until the required checklist is in: type,
        # name, and manufacturer. Warranty dates are optional — if the user
        # never mentions them, the appliance is created without warranty
        # info rather than blocking on it.
        missing = self._missing_appliance_fields(extracted)
        if missing:
            return self._result(error=self._missing_fields_message(missing))

        warranty_start = self._parse_date(extracted.warranty_start_date)
        warranty_end = self._parse_date(extracted.warranty_end_date)
        # Only an error if the user actually stated a date we then failed to
        # parse — never mentioning one at all is fine and left as None.
        if (extracted.warranty_start_date and warranty_start is None) or (
            extracted.warranty_end_date and warranty_end is None
        ):
            return self._result(
                error="I couldn't quite parse the warranty dates — could you give them as specific dates, e.g. 2024-01-15?"
            )

        home, created_home, error = self._resolve_home(extracted, user_id)
        if error:
            return self._result(error=error)

        room, created_room, error = self._resolve_room(extracted.room_name, home.id, user_id)
        if error:
            return self._result(error=error)

        # Conversation history is re-parsed on every turn, so a mention from
        # an earlier message (already created) can resurface here. Reuse and
        # top up the existing appliance instead of creating a duplicate.
        existing = self._find_existing_appliance(room.id, user_id, extracted)
        if existing is not None:
            appliance, changed = self._fill_in_appliance_details(existing, extracted, warranty_start, warranty_end, user_id)
            manual = self._create_manual(appliance.id, user_id, attachment) if attachment is not None else None
            # Nothing new to report (no field changed, no manual attached): stay
            # quiet instead of re-narrating the same confirmation every turn.
            return self._result(
                created_home=created_home,
                created_room=created_room,
                updated_appliance=appliance if (changed or manual is not None) else None,
                created_manual=manual,
                manual_source="upload",
            )

        appliance = self.appliance_service.create(
            ApplianceCreate(
                name=extracted.appliance_name,
                brand=extracted.brand,
                model=extracted.model,
                appliance_type=extracted.appliance_type,
                purchase_date=warranty_start,
                warranty_expiration_date=warranty_end,
            ),
            room.id,
            user_id,
        )

        manual = self._create_manual(appliance.id, user_id, attachment) if attachment is not None else None

        return self._result(
            created_home=created_home,
            created_room=created_room,
            created_appliance=appliance,
            created_manual=manual,
            manual_source="upload",
        )

    def _missing_appliance_fields(self, extracted: AssetCreationRequest) -> list[str]:
        missing = []
        if not extracted.appliance_type:
            missing.append("the appliance type")
        if not extracted.appliance_name:
            missing.append("a name for the appliance")
        if not extracted.brand:
            missing.append("the manufacturer")
        return missing

    def _missing_fields_message(self, missing: list[str]) -> str:
        if len(missing) == 1:
            return f"To add this appliance, I still need {missing[0]}."
        return "To add this appliance, I still need a few details: " + ", ".join(missing) + "."

    @staticmethod
    def _parse_date(value: str | None) -> datetime | None:
        if not value:
            return None
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None

    def _find_existing_appliance(self, room_id: UUID, user_id: UUID, extracted: AssetCreationRequest):
        room_appliances = self.appliance_service.get_all(room_id, user_id)
        for appliance in room_appliances:
            if (
                extracted.appliance_name
                and appliance.name
                and appliance.name.casefold() == extracted.appliance_name.casefold()
            ):
                return appliance
            if (
                extracted.appliance_type
                and appliance.appliance_type
                and appliance.appliance_type.casefold() == extracted.appliance_type.casefold()
            ):
                return appliance
        return None

    def _fill_in_appliance_details(
        self,
        appliance,
        extracted: AssetCreationRequest,
        warranty_start: datetime,
        warranty_end: datetime,
        user_id: UUID,
    ):
        updates = {}
        if extracted.brand and not appliance.brand:
            updates["brand"] = extracted.brand
        if extracted.model and not appliance.model:
            updates["model"] = extracted.model
        if warranty_start and not appliance.purchase_date:
            updates["purchase_date"] = warranty_start
        if warranty_end and not appliance.warranty_expiration_date:
            updates["warranty_expiration_date"] = warranty_end
        if not updates:
            return appliance, False
        return self.appliance_service.update(appliance.id, ApplianceUpdate(**updates), user_id), True

    def _resolve_home(self, extracted: AssetCreationRequest, user_id: UUID):
        homes = self.home_service.get_all(user_id)
        home_name = extracted.home_name

        if home_name:
            match = next((home for home in homes if home.name.casefold() == home_name.casefold()), None)
            if match is not None:
                return match, None, None
            if not extracted.home_address:
                return None, None, f"I can create a new home called '{home_name}' — what's its address?"
            created = self.home_service.create(HomeCreate(name=home_name, address=extracted.home_address), user_id)
            return created, created, None

        if len(homes) == 1:
            return homes[0], None, None

        if not homes:
            if not extracted.home_address:
                return None, None, "You don't have a home set up yet — what should I call it, and what's its address?"
            created = self.home_service.create(HomeCreate(name="My Home", address=extracted.home_address), user_id)
            return created, created, None

        names = ", ".join(home.name for home in homes)
        return None, None, f"Which home is this for? You have: {names}."

    def _resolve_room(self, room_name: str | None, home_id: UUID, user_id: UUID):
        rooms = self.room_service.get_all(home_id, user_id)

        if room_name:
            match = next((room for room in rooms if room.name.casefold() == room_name.casefold()), None)
            if match is not None:
                return match, None, None
            created = self.room_service.create(RoomCreate(name=room_name), home_id, user_id)
            return created, created, None

        if len(rooms) == 1:
            return rooms[0], None, None

        if not rooms:
            return None, None, "Which room is this appliance in?"

        names = ", ".join(room.name for room in rooms)
        return None, None, f"Which room is this for? You have: {names}."

    def _resolve_room_creation(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        # Standalone "add a room" request: figure out which home it belongs
        # to (listing/confirming when there's more than one, same as the
        # appliance flow), then create the room itself — no appliance involved.
        home, created_home, error = self._resolve_home(extracted, user_id)
        if error:
            return self._result(error=error)

        if not extracted.room_name:
            return self._result(
                created_home=created_home,
                error=f"What would you like to name the new room at {home.name}?",
            )

        rooms = self.room_service.get_all(home.id, user_id)
        match = next((room for room in rooms if room.name.casefold() == extracted.room_name.casefold()), None)
        if match is not None:
            return self._result(
                created_home=created_home,
                error=f"You already have a room called '{match.name}' at {home.name}.",
            )

        created_room = self.room_service.create(RoomCreate(name=extracted.room_name), home.id, user_id)
        return self._result(created_home=created_home, created_room=created_room)

    def _resolve_new_home(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if not extracted.home_name and not extracted.home_address:
            return self._result(error="What would you like to call the new home, and what's its address?")
        if not extracted.home_name:
            return self._result(error="What would you like to call the new home?")
        if not extracted.home_address:
            return self._result(error=f"What's the address for '{extracted.home_name}'?")

        homes = self.home_service.get_all(user_id)
        match = next((home for home in homes if home.name.casefold() == extracted.home_name.casefold()), None)
        if match is not None:
            return self._result(error=f"You already have a home called '{match.name}'.")

        created_home = self.home_service.create(HomeCreate(name=extracted.home_name, address=extracted.home_address), user_id)
        return self._result(created_home=created_home)

    # ------------------------------------------------------------------
    # List
    # ------------------------------------------------------------------

    def _resolve_list(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if extracted.creation_target == "home":
            return self._resolve_list_homes(user_id)
        if extracted.creation_target == "room":
            return self._resolve_list_rooms(extracted, user_id)
        return self._resolve_list_appliances(extracted, user_id)

    def _resolve_list_homes(self, user_id: UUID) -> dict:
        return self._result(home_list=self.home_service.get_all(user_id))

    def _resolve_list_rooms(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        homes = self.home_service.get_all(user_id)

        if extracted.home_name:
            home = next((h for h in homes if h.name.casefold() == extracted.home_name.casefold()), None)
            if home is None:
                return self._result(error=f"I couldn't find a home called '{extracted.home_name}'.")
            homes = [home]

        rooms = [room for home in homes for room in self.room_service.get_all(home.id, user_id)]
        return self._result(room_list=rooms)

    def _resolve_list_appliances(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        lookup = ApplianceLookup(
            brand=extracted.brand,
            model=extracted.model,
            appliance_type=extracted.appliance_type,
            room=extracted.room_name,
            appliance_name=extracted.appliance_name,
        )
        return self._result(appliances=self.appliance_service.find_matching(user_id=user_id, lookup=lookup))

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    def _resolve_update(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if extracted.creation_target == "home":
            return self._resolve_update_home(extracted, user_id)
        if extracted.creation_target == "room":
            return self._resolve_update_room(extracted, user_id)
        return self._resolve_update_appliance(extracted, user_id)

    def _resolve_update_home(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if not extracted.home_name:
            return self._result(error="Which home would you like to update?")

        homes = self.home_service.get_all(user_id)
        match = next((h for h in homes if h.name.casefold() == extracted.home_name.casefold()), None)
        if match is None:
            return self._result(error=f"I couldn't find a home called '{extracted.home_name}'.")

        if not extracted.new_name and not extracted.new_address:
            return self._result(error=f"What would you like to change about '{match.name}' — its name, or its address?")

        updates = {}
        if extracted.new_name:
            updates["name"] = extracted.new_name
        if extracted.new_address:
            updates["address"] = extracted.new_address

        updated = self.home_service.update(match.id, HomeUpdate(**updates), user_id)
        return self._result(updated_home=updated)

    def _find_rooms_by_name(self, room_name: str, home_name: str | None, user_id: UUID):
        """Returns (matches, error) where matches is a list of (home, room) pairs."""
        homes = self.home_service.get_all(user_id)

        if home_name:
            home = next((h for h in homes if h.name.casefold() == home_name.casefold()), None)
            if home is None:
                return None, f"I couldn't find a home called '{home_name}'."
            homes = [home]

        matches = []
        for home in homes:
            for room in self.room_service.get_all(home.id, user_id):
                if room.name.casefold() == room_name.casefold():
                    matches.append((home, room))

        return matches, None

    def _resolve_update_room(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if not extracted.room_name:
            return self._result(error="Which room would you like to update?")
        if not extracted.new_name:
            return self._result(error="What would you like to rename it to?")

        matches, error = self._find_rooms_by_name(extracted.room_name, extracted.home_name, user_id)
        if error:
            return self._result(error=error)
        if not matches:
            return self._result(error=f"I couldn't find a room called '{extracted.room_name}'.")
        if len(matches) > 1:
            names = ", ".join(f"{room.name} at {home.name}" for home, room in matches)
            return self._result(error=f"Which one do you mean? I found: {names}.")

        _, room = matches[0]
        updated = self.room_service.update(room.id, RoomUpdate(name=extracted.new_name), user_id)
        return self._result(updated_room=updated)

    def _resolve_update_appliance(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if not any([extracted.appliance_name, extracted.appliance_type, extracted.room_name]):
            return self._result(error="Which appliance would you like to update?")

        # Brand/model are deliberately excluded from the identifying lookup
        # here — for an update they hold the NEW value to set, not a filter
        # for which appliance is meant.
        lookup = ApplianceLookup(
            appliance_type=extracted.appliance_type,
            room=extracted.room_name,
            appliance_name=extracted.appliance_name,
        )
        matches = self.appliance_service.find_matching(user_id=user_id, lookup=lookup)

        if not matches:
            return self._result(error="I couldn't find an appliance matching that.")
        if len(matches) > 1:
            names = ", ".join(appliance.name for appliance in matches)
            return self._result(error=f"Which appliance do you mean? I found: {names}.")

        appliance = matches[0]

        warranty_start = self._parse_date(extracted.warranty_start_date)
        warranty_end = self._parse_date(extracted.warranty_end_date)
        if (extracted.warranty_start_date and warranty_start is None) or (
            extracted.warranty_end_date and warranty_end is None
        ):
            return self._result(
                error="I couldn't quite parse the warranty dates — could you give them as specific dates, e.g. 2024-01-15?"
            )

        updates = {}
        if extracted.new_name:
            updates["name"] = extracted.new_name
        if extracted.brand:
            updates["brand"] = extracted.brand
        if extracted.model:
            updates["model"] = extracted.model
        if warranty_start:
            updates["purchase_date"] = warranty_start
        if warranty_end:
            updates["warranty_expiration_date"] = warranty_end

        if not updates:
            return self._result(error=f"What would you like to change about the {appliance.name}?")

        updated = self.appliance_service.update(appliance.id, ApplianceUpdate(**updates), user_id)
        return self._result(updated_appliance=updated)

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------

    def _resolve_delete(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if extracted.creation_target == "home":
            return self._resolve_delete_home(extracted, user_id)
        if extracted.creation_target == "room":
            return self._resolve_delete_room(extracted, user_id)
        return self._resolve_delete_appliance(extracted, user_id)

    def _resolve_delete_home(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        homes = self.home_service.get_all(user_id)
        if not homes:
            return self._result(error="You don't have any homes to delete.")

        if extracted.home_name:
            match = next((h for h in homes if h.name.casefold() == extracted.home_name.casefold()), None)
            if match is None:
                return self._result(error=f"I couldn't find a home called '{extracted.home_name}'.")
        elif len(homes) == 1:
            match = homes[0]
        else:
            names = ", ".join(home.name for home in homes)
            return self._result(error=f"Which home would you like to delete? You have: {names}.")

        # Snapshot the display fields before deleting — the ORM instance is
        # expired on commit, so reading attributes off it afterward would
        # trigger a doomed refresh query against a now-deleted row.
        snapshot = SimpleNamespace(id=match.id, name=match.name, address=match.address)
        self.home_service.delete(match.id, user_id)
        return self._result(deleted_home=snapshot)

    def _resolve_delete_room(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        if not extracted.room_name:
            return self._result(error="Which room would you like to delete?")

        matches, error = self._find_rooms_by_name(extracted.room_name, extracted.home_name, user_id)
        if error:
            return self._result(error=error)
        if not matches:
            return self._result(error=f"I couldn't find a room called '{extracted.room_name}'.")
        if len(matches) > 1:
            names = ", ".join(f"{room.name} at {home.name}" for home, room in matches)
            return self._result(error=f"Which one do you mean? I found: {names}.")

        _, room = matches[0]
        snapshot = SimpleNamespace(id=room.id, name=room.name)
        self.room_service.delete(room.id, user_id)
        return self._result(deleted_room=snapshot)

    def _resolve_delete_appliance(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        lookup = ApplianceLookup(
            brand=extracted.brand,
            model=extracted.model,
            appliance_type=extracted.appliance_type,
            room=extracted.room_name,
            appliance_name=extracted.appliance_name,
        )
        matches = self.appliance_service.find_matching(user_id=user_id, lookup=lookup)

        if not matches:
            return self._result(error="I couldn't find an appliance matching that.")
        if len(matches) > 1:
            names = ", ".join(appliance.name for appliance in matches)
            return self._result(error=f"Which appliance would you like to delete? I found: {names}.")

        appliance = matches[0]
        snapshot = SimpleNamespace(id=appliance.id, name=appliance.name)
        self.appliance_service.delete(appliance.id, user_id)
        return self._result(deleted_appliance=snapshot)

    def _handle_find_manual_online(self, extracted: AssetCreationRequest, user_id: UUID) -> dict:
        lookup = ApplianceLookup(
            brand=extracted.brand,
            model=extracted.model,
            appliance_type=extracted.appliance_type,
            room=extracted.room_name,
            appliance_name=extracted.appliance_name,
        )
        matches = self.appliance_service.find_matching(user_id=user_id, lookup=lookup)

        if len(matches) > 1:
            names = ", ".join(appliance.name for appliance in matches)
            return self._result(error=f"Which appliance's manual should I search for? {names}")

        if not matches:
            return self._result(error="Which appliance would you like me to find the manual for?")

        return self._fetch_and_ingest_manual(matches[0], user_id)

    def _fetch_and_ingest_manual(self, appliance, user_id: UUID) -> dict:
        url = self._find_manual_url(appliance)
        if not url:
            return self._result(
                error=(
                    f"I couldn't find a manual online for the {appliance.name}. "
                    "Feel free to upload one yourself if you come across it."
                )
            )

        downloaded = self._download_pdf(url)
        if downloaded is None:
            return self._result(
                error=(
                    f"I found a possible manual for the {appliance.name} but couldn't download it. "
                    "You're welcome to upload one yourself."
                )
            )

        manual = self._create_manual(appliance.id, user_id, downloaded)
        return self._result(created_manual=manual, manual_source="web")

    def _find_manual_url(self, appliance) -> str | None:
        query_parts = [
            part for part in [appliance.brand, appliance.model, appliance.appliance_type or appliance.name, "manual pdf"]
            if part
        ]
        query = " ".join(query_parts)

        result = self.search_client.search(query, max_results=5)
        for item in result.get("results", []):
            url = item.get("url", "")
            if url.lower().endswith(".pdf"):
                return url
        return None

    def _download_pdf(self, url: str) -> dict | None:
        try:
            response = self._http_get(url, timeout=15.0, follow_redirects=True)
            response.raise_for_status()
        except Exception as exc:
            print(f"Manual download failed for {url}: {exc}")
            return None

        content = response.content
        if not content.startswith(b"%PDF"):
            print(f"Downloaded content from {url} is not a valid PDF")
            return None

        upload_dir = resolve_upload_dir()
        upload_dir.mkdir(parents=True, exist_ok=True)

        filename = Path(url.split("?")[0]).name or "manual.pdf"
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        safe_name = safe_upload_name(filename)
        destination = upload_dir / safe_name
        destination.write_bytes(content)

        return {
            "filename": filename,
            "file_path": str(destination.resolve()),
            "file_size": len(content),
        }

    def _create_manual(self, appliance_id: UUID, user_id: UUID, attachment: dict):
        manual = self.manual_service.create(
            ManualCreate(
                filename=attachment["filename"],
                file_path=attachment["file_path"],
                file_size=attachment["file_size"],
            ),
            appliance_id,
            user_id,
        )
        self.dispatch_manual_ingestion(
            str(manual.id),
            str(appliance_id),
            manual.file_path,
            manual.filename,
            manual.file_size,
        )
        return manual

    def dispatch_manual_ingestion(
        self,
        manual_id: str,
        appliance_id: str,
        file_path: str,
        filename: str,
        file_size: int,
    ) -> None:
        asyncio.run(
            InngestService().dispatch_manual_ingestion(
                manual_id, appliance_id, file_path, filename, file_size
            )
        )
