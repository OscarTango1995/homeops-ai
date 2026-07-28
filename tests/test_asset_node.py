import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from app.ai.asset.models import AssetCreationRequest
from app.ai.asset.node import AssetCreationNode
from app.config.settings import settings


class FakeHomeService:
    def __init__(self, homes=None):
        self.homes = homes or []
        self.created = []
        self.updated = []
        self.deleted = []

    def get_all(self, user_id):
        return self.homes

    def create(self, home_data, user_id):
        home = SimpleNamespace(id="home-new", name=home_data.name, address=home_data.address)
        self.created.append(home)
        return home

    def update(self, home_id, update_data, user_id):
        home = next(h for h in self.homes if h.id == home_id)
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(home, field, value)
        self.updated.append(home)
        return home

    def delete(self, home_id, user_id):
        home = next(h for h in self.homes if h.id == home_id)
        self.homes = [h for h in self.homes if h.id != home_id]
        self.deleted.append(home)


class FakeRoomService:
    def __init__(self, rooms=None, by_home=None):
        self.rooms = rooms or []
        self.by_home = by_home or {}
        self.created = []
        self.updated = []
        self.deleted = []

    def get_all(self, home_id, user_id):
        if self.by_home:
            return self.by_home.get(home_id, [])
        return self.rooms

    def create(self, room_data, home_id, user_id):
        room = SimpleNamespace(id="room-new", name=room_data.name)
        self.created.append(room)
        return room

    def update(self, room_id, update_data, user_id):
        all_rooms = self.rooms + [r for rs in self.by_home.values() for r in rs]
        room = next(r for r in all_rooms if r.id == room_id)
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(room, field, value)
        self.updated.append(room)
        return room

    def delete(self, room_id, user_id):
        all_rooms = self.rooms + [r for rs in self.by_home.values() for r in rs]
        room = next(r for r in all_rooms if r.id == room_id)
        self.deleted.append(room)


class FakeApplianceService:
    def __init__(self, matches=None, room_appliances=None):
        self.matches = matches if matches is not None else []
        self.room_appliances = room_appliances if room_appliances is not None else []
        self.created = []
        self.updated = []
        self.deleted = []

    def find_matching(self, user_id, lookup):
        return self.matches

    def get_all(self, room_id, user_id):
        return self.room_appliances

    def create(self, appliance_data, room_id, user_id):
        appliance = SimpleNamespace(
            id="appliance-new",
            name=appliance_data.name,
            brand=appliance_data.brand,
            model=appliance_data.model,
            appliance_type=appliance_data.appliance_type,
            purchase_date=appliance_data.purchase_date,
            warranty_expiration_date=appliance_data.warranty_expiration_date,
            room_id=room_id,
        )
        self.created.append(appliance)
        return appliance

    def update(self, appliance_id, update_data, user_id):
        appliance = next(a for a in self.room_appliances + self.matches if a.id == appliance_id)
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(appliance, field, value)
        self.updated.append(appliance)
        return appliance

    def delete(self, appliance_id, user_id):
        appliance = next(a for a in self.matches if a.id == appliance_id)
        self.deleted.append(appliance)


class FakeManualService:
    def __init__(self):
        self.created = []

    def create(self, manual_data, appliance_id, user_id):
        manual = SimpleNamespace(
            id="manual-new",
            filename=manual_data.filename,
            file_path=manual_data.file_path,
            file_size=manual_data.file_size,
            appliance_id=appliance_id,
        )
        self.created.append(manual)
        return manual


class FakeSearchClient:
    def __init__(self, results=None):
        self.results = results if results is not None else []
        self.queries = []

    def search(self, query, max_results=5):
        self.queries.append(query)
        return {"results": self.results}


class FakeResponse:
    def __init__(self, content: bytes, status_ok: bool = True):
        self.content = content
        self._status_ok = status_ok

    def raise_for_status(self):
        if not self._status_ok:
            raise RuntimeError("bad status")


def make_node(
    *,
    homes=None,
    rooms=None,
    rooms_by_home=None,
    matches=None,
    room_appliances=None,
    search_results=None,
    http_get=None,
):
    node = AssetCreationNode(db=None)
    node.home_service = FakeHomeService(homes)
    node.room_service = FakeRoomService(rooms, by_home=rooms_by_home)
    node.appliance_service = FakeApplianceService(matches, room_appliances)
    node.manual_service = FakeManualService()
    node.dispatch_manual_ingestion = lambda *args: None
    node.search_client = FakeSearchClient(search_results)
    if http_get is not None:
        node._http_get = http_get
    return node


def existing_appliance(**overrides):
    defaults = dict(
        id="appliance-1",
        name="Dishwasher",
        brand=None,
        model=None,
        appliance_type="Dishwasher",
        purchase_date=None,
        warranty_expiration_date=None,
    )
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def request(**overrides) -> AssetCreationRequest:
    """A request missing everything by default; tests opt in to fields."""
    defaults = dict(
        home_name=None,
        home_address=None,
        room_name=None,
        appliance_name=None,
        appliance_type=None,
        brand=None,
        model=None,
        warranty_start_date=None,
        warranty_end_date=None,
    )
    defaults.update(overrides)
    return AssetCreationRequest(**defaults)


def complete_request(**overrides) -> AssetCreationRequest:
    """A request with the full required checklist filled in; tests override as needed."""
    defaults = dict(
        appliance_name="Dishwasher",
        appliance_type="Dishwasher",
        brand="Bosch",
        warranty_start_date="2024-01-01",
        warranty_end_date="2026-01-01",
    )
    defaults.update(overrides)
    return request(**defaults)


class AssetCreationNodeTestCase(unittest.TestCase):
    def test_creates_appliance_once_full_checklist_is_present(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        node = make_node(homes=[home], rooms=[room])

        result = node._resolve(complete_request(), user_id="user-1", attachment=None)

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["created_appliance"].name, "Dishwasher")
        self.assertEqual(result["created_appliance"].brand, "Bosch")
        self.assertEqual(result["created_appliance"].purchase_date, datetime(2024, 1, 1))
        self.assertEqual(result["created_appliance"].warranty_expiration_date, datetime(2026, 1, 1))
        self.assertEqual(result["created_appliance"].room_id, "room-1")
        self.assertIsNone(result["created_home"])
        self.assertIsNone(result["created_room"])
        self.assertIsNone(result["created_manual"])

    def test_creates_appliance_with_no_warranty_info_at_all(self):
        # Warranty is optional: type, name, and manufacturer are enough.
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        node = make_node(homes=[home], rooms=[room])

        result = node._resolve(
            complete_request(warranty_start_date=None, warranty_end_date=None),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["created_appliance"].name, "Dishwasher")
        self.assertIsNone(result["created_appliance"].purchase_date)
        self.assertIsNone(result["created_appliance"].warranty_expiration_date)

    def test_asks_which_home_when_multiple_homes_and_none_named(self):
        homes = [
            SimpleNamespace(id="home-1", name="Main House", address="1 Main St"),
            SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd"),
        ]
        node = make_node(homes=homes)

        result = node._resolve(complete_request(), user_id="user-1", attachment=None)

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("Main House", result["asset_creation_error"])
        self.assertIn("Lake House", result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])

    def test_asks_for_missing_checklist_fields_one_at_a_time(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        node = make_node(homes=[home], rooms=[room])

        result = node._resolve(request(), user_id="user-1", attachment=None)

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])
        self.assertIn("appliance type", result["asset_creation_error"])
        self.assertIn("name", result["asset_creation_error"])
        self.assertIn("manufacturer", result["asset_creation_error"])
        # Warranty is optional and no longer part of the required checklist.
        self.assertNotIn("warranty", result["asset_creation_error"])

    def test_asks_only_for_the_still_missing_fields(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        node = make_node(homes=[home], rooms=[room])

        result = node._resolve(
            request(appliance_type="Dishwasher", appliance_name="Dishwasher"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertNotIn("appliance type", result["asset_creation_error"])
        self.assertNotIn("a name", result["asset_creation_error"])
        self.assertIn("manufacturer", result["asset_creation_error"])
        self.assertNotIn("warranty", result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])

    def test_asks_to_clarify_unparseable_warranty_dates(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        node = make_node(homes=[home], rooms=[room])

        result = node._resolve(
            complete_request(warranty_start_date="not-a-date"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])

    def test_creates_new_home_when_name_and_address_given(self):
        node = make_node(homes=[])

        result = node._resolve(
            complete_request(home_name="Lake House", home_address="2 Lake Rd", room_name="Kitchen"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["created_home"].name, "Lake House")
        self.assertEqual(node.home_service.created[0].address, "2 Lake Rd")
        self.assertEqual(result["created_room"].name, "Kitchen")

    def test_asks_for_address_when_new_home_named_without_address(self):
        node = make_node(homes=[])

        result = node._resolve(complete_request(home_name="Lake House"), user_id="user-1", attachment=None)

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("address", result["asset_creation_error"].lower())

    def test_attachment_links_to_single_existing_match(self):
        existing = SimpleNamespace(id="appliance-1", name="Kitchen Fridge")
        node = make_node(matches=[existing])

        result = node._resolve(
            request(appliance_type="Fridge"),
            user_id="user-1",
            attachment={"filename": "manual.pdf", "file_path": "/tmp/manual.pdf", "file_size": 10},
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])
        self.assertEqual(result["created_manual"].appliance_id, "appliance-1")
        self.assertEqual(node.manual_service.created[0].filename, "manual.pdf")

    def test_attachment_asks_to_disambiguate_multiple_matches(self):
        matches = [
            SimpleNamespace(id="appliance-1", name="Kitchen Fridge"),
            SimpleNamespace(id="appliance-2", name="Garage Fridge"),
        ]
        node = make_node(matches=matches)

        result = node._resolve(
            request(appliance_type="Fridge"),
            user_id="user-1",
            attachment={"filename": "manual.pdf", "file_path": "/tmp/manual.pdf", "file_size": 10},
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("Kitchen Fridge", result["asset_creation_error"])
        self.assertIn("Garage Fridge", result["asset_creation_error"])
        self.assertIsNone(result["created_manual"])

    def test_attachment_still_requires_full_checklist_for_a_brand_new_appliance(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        node = make_node(homes=[home], rooms=[room], matches=[])

        result = node._resolve(
            request(appliance_type="Dishwasher"),
            user_id="user-1",
            attachment={"filename": "manual.pdf", "file_path": "/tmp/manual.pdf", "file_size": 10},
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])
        self.assertIsNone(result["created_manual"])

    def test_attachment_creates_new_appliance_when_no_match_and_checklist_complete(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        node = make_node(homes=[home], rooms=[room], matches=[])

        result = node._resolve(
            complete_request(),
            user_id="user-1",
            attachment={"filename": "manual.pdf", "file_path": "/tmp/manual.pdf", "file_size": 10},
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["created_appliance"].name, "Dishwasher")
        self.assertEqual(result["created_manual"].appliance_id, "appliance-new")

    def test_does_not_duplicate_appliance_mentioned_again_in_a_later_turn(self):
        # Regression test: the extractor re-parses full conversation history every
        # turn, so a follow-up message can still carry the original appliance
        # details from an earlier turn. That must not create a second appliance
        # of the same type in the same room.
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        existing = existing_appliance()
        node = make_node(homes=[home], rooms=[room], room_appliances=[existing])

        result = node._resolve(complete_request(model="XYZ100"), user_id="user-1", attachment=None)

        self.assertIsNone(result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])
        self.assertEqual(node.appliance_service.created, [])
        self.assertEqual(result["updated_appliance"].id, "appliance-1")
        self.assertEqual(result["updated_appliance"].brand, "Bosch")
        self.assertEqual(result["updated_appliance"].model, "XYZ100")
        self.assertEqual(result["updated_appliance"].purchase_date, datetime(2024, 1, 1))
        self.assertEqual(result["updated_appliance"].warranty_expiration_date, datetime(2026, 1, 1))

    def test_reusing_existing_appliance_does_not_overwrite_existing_details(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        existing = existing_appliance(brand="Bosch")
        node = make_node(homes=[home], rooms=[room], room_appliances=[existing])

        result = node._resolve(complete_request(brand="Samsung"), user_id="user-1", attachment=None)

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(existing.brand, "Bosch")  # not clobbered by the re-mention

    def test_stays_quiet_when_re_mentioned_appliance_has_nothing_new(self):
        # Regression test: a plain follow-up like "thanks!" that re-parses to the
        # same appliance with no new details must not re-trigger a "here's what
        # I saved" confirmation on every subsequent turn.
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Kitchen")
        existing = existing_appliance(
            brand="Bosch",
            purchase_date=datetime(2024, 1, 1),
            warranty_expiration_date=datetime(2026, 1, 1),
        )
        node = make_node(homes=[home], rooms=[room], room_appliances=[existing])

        result = node._resolve(complete_request(), user_id="user-1", attachment=None)

        self.assertIsNone(result["asset_creation_error"])
        self.assertIsNone(result["created_appliance"])
        self.assertIsNone(result["updated_appliance"])
        self.assertEqual(node.appliance_service.updated, [])

    def test_manual_uploaded_by_user_is_tagged_with_upload_source(self):
        existing = SimpleNamespace(id="appliance-1", name="Kitchen Fridge")
        node = make_node(matches=[existing])

        result = node._resolve(
            request(appliance_type="Fridge"),
            user_id="user-1",
            attachment={"filename": "manual.pdf", "file_path": "/tmp/manual.pdf", "file_size": 10},
        )

        self.assertEqual(result["manual_source"], "upload")

    def test_find_manual_online_asks_which_appliance_when_none_match(self):
        node = make_node(matches=[])

        result = node._resolve(
            request(appliance_type="Fridge", find_manual_online=True),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["created_manual"])

    def test_find_manual_online_asks_to_disambiguate_multiple_matches(self):
        matches = [
            SimpleNamespace(id="appliance-1", name="Kitchen Fridge"),
            SimpleNamespace(id="appliance-2", name="Garage Fridge"),
        ]
        node = make_node(matches=matches)

        result = node._resolve(
            request(appliance_type="Fridge", find_manual_online=True),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("Kitchen Fridge", result["asset_creation_error"])
        self.assertIn("Garage Fridge", result["asset_creation_error"])

    def test_find_manual_online_reports_when_no_pdf_found(self):
        existing = SimpleNamespace(id="appliance-1", name="Kitchen Fridge", brand="Bosch", model=None, appliance_type="Fridge")
        node = make_node(matches=[existing], search_results=[{"url": "https://example.com/not-a-manual", "title": "Blog post"}])

        result = node._resolve(
            request(appliance_type="Fridge", find_manual_online=True),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("Kitchen Fridge", result["asset_creation_error"])
        self.assertIsNone(result["created_manual"])

    def test_find_manual_online_reports_when_download_is_not_a_valid_pdf(self):
        existing = SimpleNamespace(id="appliance-1", name="Kitchen Fridge", brand="Bosch", model=None, appliance_type="Fridge")
        node = make_node(
            matches=[existing],
            search_results=[{"url": "https://example.com/manual.pdf", "title": "Manual"}],
            http_get=lambda url, **kwargs: FakeResponse(b"<html>not a pdf</html>"),
        )

        result = node._resolve(
            request(appliance_type="Fridge", find_manual_online=True),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["created_manual"])

    def test_find_manual_online_downloads_and_ingests_a_real_looking_pdf(self):
        existing = SimpleNamespace(id="appliance-1", name="Kitchen Fridge", brand="Bosch", model="XYZ", appliance_type="Fridge")
        pdf_bytes = b"%PDF-1.4\n%fake pdf content"
        node = make_node(
            matches=[existing],
            search_results=[
                {"url": "https://example.com/not-a-manual", "title": "Blog"},
                {"url": "https://example.com/bosch-xyz-manual.pdf", "title": "Manual"},
            ],
            http_get=lambda url, **kwargs: FakeResponse(pdf_bytes),
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            original_upload_dir = settings.upload_dir
            settings.upload_dir = tmpdir
            try:
                result = node._resolve(
                    request(appliance_type="Fridge", find_manual_online=True),
                    user_id="user-1",
                    attachment=None,
                )
            finally:
                settings.upload_dir = original_upload_dir

            self.assertIsNone(result["asset_creation_error"])
            self.assertEqual(result["manual_source"], "web")
            self.assertEqual(result["created_manual"].appliance_id, "appliance-1")
            self.assertIn("Bosch", " ".join(node.search_client.queries))
            saved_files = list(Path(tmpdir).iterdir())
            self.assertEqual(len(saved_files), 1)
            self.assertTrue(saved_files[0].read_bytes().startswith(b"%PDF"))

    def test_add_room_request_does_not_ask_for_appliance_fields(self):
        # Regression test: "add a room" must not fall through into the
        # appliance checklist just because creation_target wasn't "appliance".
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        node = make_node(homes=[home], rooms=[])

        result = node._resolve(
            request(creation_target="room", room_name="Garage"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["created_room"].name, "Garage")
        self.assertIsNone(result["created_appliance"])
        self.assertEqual(node.appliance_service.created, [])

    def test_add_room_lists_homes_and_asks_to_confirm_when_ambiguous(self):
        homes = [
            SimpleNamespace(id="home-1", name="Main House", address="1 Main St"),
            SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd"),
        ]
        node = make_node(homes=homes)

        result = node._resolve(
            request(creation_target="room", room_name="Garage"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("Main House", result["asset_creation_error"])
        self.assertIn("Lake House", result["asset_creation_error"])
        self.assertIsNone(result["created_room"])

    def test_add_room_asks_for_a_name_when_missing(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        node = make_node(homes=[home], rooms=[])

        result = node._resolve(request(creation_target="room"), user_id="user-1", attachment=None)

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("name", result["asset_creation_error"].lower())
        self.assertIsNone(result["created_room"])

    def test_add_room_rejects_duplicate_name(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        existing_room = SimpleNamespace(id="room-1", name="Garage")
        node = make_node(homes=[home], rooms=[existing_room])

        result = node._resolve(
            request(creation_target="room", room_name="Garage"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("already have", result["asset_creation_error"])
        self.assertEqual(node.room_service.created, [])

    def test_add_home_creates_when_name_and_address_given(self):
        node = make_node(homes=[])

        result = node._resolve(
            request(creation_target="home", home_name="Lake House", home_address="2 Lake Rd"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["created_home"].name, "Lake House")
        self.assertIsNone(result["created_room"])
        self.assertIsNone(result["created_appliance"])

    def test_add_home_asks_for_missing_name_and_address(self):
        node = make_node(homes=[])

        result = node._resolve(request(creation_target="home"), user_id="user-1", attachment=None)

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["created_home"])

    def test_add_home_rejects_duplicate_name(self):
        existing_home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        node = make_node(homes=[existing_home])

        result = node._resolve(
            request(creation_target="home", home_name="Main House", home_address="99 New Rd"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("already have", result["asset_creation_error"])
        self.assertEqual(node.home_service.created, [])


class AssetListTestCase(unittest.TestCase):
    def test_lists_all_homes(self):
        # Regression test: listing must return every home, not just the one
        # implied by some other narrower query (e.g. appliance lookups).
        homes = [
            SimpleNamespace(id="home-1", name="Main House", address="1 Main St"),
            SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd"),
            SimpleNamespace(id="home-3", name="Ski Cabin", address="3 Peak Rd"),
        ]
        node = make_node(homes=homes)

        result = node._resolve(
            request(operation="list", creation_target="home"), user_id="user-1", attachment=None
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(len(result["home_list"]), 3)

    def test_lists_rooms_across_all_homes_when_none_named(self):
        home1 = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        home2 = SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd")
        room1 = SimpleNamespace(id="room-1", name="Kitchen")
        room2 = SimpleNamespace(id="room-2", name="Garage")
        node = make_node(homes=[home1, home2], rooms_by_home={"home-1": [room1], "home-2": [room2]})

        result = node._resolve(
            request(operation="list", creation_target="room"), user_id="user-1", attachment=None
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual({r.name for r in result["room_list"]}, {"Kitchen", "Garage"})

    def test_lists_rooms_scoped_to_named_home(self):
        home1 = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        home2 = SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd")
        room1 = SimpleNamespace(id="room-1", name="Kitchen")
        room2 = SimpleNamespace(id="room-2", name="Garage")
        node = make_node(homes=[home1, home2], rooms_by_home={"home-1": [room1], "home-2": [room2]})

        result = node._resolve(
            request(operation="list", creation_target="room", home_name="Lake House"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual([r.name for r in result["room_list"]], ["Garage"])

    def test_lists_appliances_via_lookup(self):
        matches = [SimpleNamespace(id="appliance-1", name="Kitchen Fridge")]
        node = make_node(matches=matches)

        result = node._resolve(
            request(operation="list", creation_target="appliance", appliance_type="Fridge"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["appliances"], matches)


class AssetUpdateTestCase(unittest.TestCase):
    def test_updates_home_name_and_address(self):
        home = SimpleNamespace(id="home-1", name="Lake House", address="2 Lake Rd")
        node = make_node(homes=[home])

        result = node._resolve(
            request(operation="update", creation_target="home", home_name="Lake House", new_name="Beach House"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["updated_home"].name, "Beach House")

    def test_update_home_asks_which_home_when_name_missing(self):
        node = make_node(homes=[SimpleNamespace(id="home-1", name="Lake House", address="2 Lake Rd")])

        result = node._resolve(
            request(operation="update", creation_target="home", new_name="Beach House"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["updated_home"])

    def test_renames_room(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Garage")
        node = make_node(homes=[home], rooms_by_home={"home-1": [room]})

        result = node._resolve(
            request(operation="update", creation_target="room", room_name="Garage", new_name="Workshop"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["updated_room"].name, "Workshop")

    def test_update_room_ambiguous_across_homes_asks_to_clarify(self):
        home1 = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        home2 = SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd")
        room1 = SimpleNamespace(id="room-1", name="Garage")
        room2 = SimpleNamespace(id="room-2", name="Garage")
        node = make_node(homes=[home1, home2], rooms_by_home={"home-1": [room1], "home-2": [room2]})

        result = node._resolve(
            request(operation="update", creation_target="room", room_name="Garage", new_name="Workshop"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["updated_room"])

    def test_updates_appliance_brand_using_type_as_identifier_not_brand(self):
        # The appliance being renamed/changed shouldn't need its OLD brand as
        # an identifying filter, since 'brand' holds the NEW value here.
        appliance = SimpleNamespace(id="appliance-1", name="Dishwasher", brand="LG", model=None)
        node = make_node(matches=[appliance])

        result = node._resolve(
            request(operation="update", creation_target="appliance", appliance_type="Dishwasher", brand="Samsung"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["updated_appliance"].brand, "Samsung")

    def test_update_appliance_asks_which_when_ambiguous(self):
        matches = [
            SimpleNamespace(id="appliance-1", name="Kitchen Fridge", brand="LG", model=None),
            SimpleNamespace(id="appliance-2", name="Garage Fridge", brand="LG", model=None),
        ]
        node = make_node(matches=matches)

        result = node._resolve(
            request(operation="update", creation_target="appliance", appliance_type="Fridge", brand="Samsung"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIn("Kitchen Fridge", result["asset_creation_error"])
        self.assertIn("Garage Fridge", result["asset_creation_error"])
        self.assertIsNone(result["updated_appliance"])


class AssetDeleteTestCase(unittest.TestCase):
    def test_deletes_home_when_named(self):
        home = SimpleNamespace(id="home-1", name="Lake House", address="2 Lake Rd")
        node = make_node(homes=[home])

        result = node._resolve(
            request(operation="delete", creation_target="home", home_name="Lake House"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["deleted_home"].name, "Lake House")
        self.assertEqual(len(node.home_service.deleted), 1)

    def test_delete_home_asks_which_when_ambiguous(self):
        homes = [
            SimpleNamespace(id="home-1", name="Main House", address="1 Main St"),
            SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd"),
        ]
        node = make_node(homes=homes)

        result = node._resolve(
            request(operation="delete", creation_target="home"), user_id="user-1", attachment=None
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["deleted_home"])
        self.assertEqual(node.home_service.deleted, [])

    def test_deletes_room(self):
        home = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        room = SimpleNamespace(id="room-1", name="Garage")
        node = make_node(homes=[home], rooms_by_home={"home-1": [room]})

        result = node._resolve(
            request(operation="delete", creation_target="room", room_name="Garage"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["deleted_room"].name, "Garage")

    def test_delete_room_ambiguous_across_homes_asks_to_clarify(self):
        home1 = SimpleNamespace(id="home-1", name="Main House", address="1 Main St")
        home2 = SimpleNamespace(id="home-2", name="Lake House", address="2 Lake Rd")
        room1 = SimpleNamespace(id="room-1", name="Garage")
        room2 = SimpleNamespace(id="room-2", name="Garage")
        node = make_node(homes=[home1, home2], rooms_by_home={"home-1": [room1], "home-2": [room2]})

        result = node._resolve(
            request(operation="delete", creation_target="room", room_name="Garage"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["deleted_room"])

    def test_deletes_appliance(self):
        appliance = SimpleNamespace(id="appliance-1", name="Old Dishwasher")
        node = make_node(matches=[appliance])

        result = node._resolve(
            request(operation="delete", creation_target="appliance", appliance_name="Old Dishwasher"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNone(result["asset_creation_error"])
        self.assertEqual(result["deleted_appliance"].name, "Old Dishwasher")
        self.assertEqual(len(node.appliance_service.deleted), 1)

    def test_delete_appliance_asks_which_when_ambiguous(self):
        matches = [
            SimpleNamespace(id="appliance-1", name="Kitchen Fridge"),
            SimpleNamespace(id="appliance-2", name="Garage Fridge"),
        ]
        node = make_node(matches=matches)

        result = node._resolve(
            request(operation="delete", creation_target="appliance", appliance_type="Fridge"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["deleted_appliance"])
        self.assertEqual(node.appliance_service.deleted, [])

    def test_delete_appliance_reports_no_match(self):
        node = make_node(matches=[])

        result = node._resolve(
            request(operation="delete", creation_target="appliance", appliance_name="Ghost Fridge"),
            user_id="user-1",
            attachment=None,
        )

        self.assertIsNotNone(result["asset_creation_error"])
        self.assertIsNone(result["deleted_appliance"])


if __name__ == "__main__":
    unittest.main()
