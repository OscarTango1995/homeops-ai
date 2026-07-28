import unittest
from datetime import datetime
from types import SimpleNamespace

from app.ai.reminder.models import ReminderRequest
from app.ai.reminder.node import ReminderNode


class FakeReminderService:
    def __init__(self, active=None):
        self.active = list(active) if active is not None else []
        self.created = []
        self.dismissed = []

    def find_active_by_title(self, user_id, title):
        return [r for r in self.active if title.casefold() in (r.title or "").casefold()]

    def create(self, reminder_data, user_id):
        reminder = SimpleNamespace(
            id=f"reminder-{len(self.created)}",
            title=reminder_data.title,
            reminder_type=reminder_data.reminder_type,
            due_date=reminder_data.due_date,
            appliance_id=reminder_data.appliance_id,
            status="pending",
        )
        self.created.append(reminder)
        self.active.append(reminder)
        return reminder

    def get_active(self, user_id):
        return self.active

    def dismiss(self, reminder_id, user_id):
        reminder = next(r for r in self.active if r.id == reminder_id)
        reminder.status = "dismissed"
        self.active.remove(reminder)
        self.dismissed.append(reminder)
        return reminder


class FakeApplianceService:
    def __init__(self, matches=None):
        self.matches = list(matches) if matches is not None else []
        self.lookups = []

    def find_matching(self, user_id, lookup):
        self.lookups.append(lookup)
        return self.matches


def make_node(*, active=None, appliances=None):
    node = ReminderNode(db=None)
    node.service = FakeReminderService(active=active)
    node.appliance_service = FakeApplianceService(matches=appliances)
    return node


class ReminderNodeCreateTestCase(unittest.TestCase):
    def test_creates_reminder_when_title_and_date_present(self):
        node = make_node()
        extracted = ReminderRequest(intent="create", title="Change AC filters", due_date="2027-01-20")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["reminder_error"])
        self.assertIsNotNone(result["created_reminder"])
        self.assertEqual(result["created_reminder"].title, "Change AC filters")
        self.assertEqual(result["created_reminder"].due_date, datetime(2027, 1, 20))

    def test_asks_for_missing_title(self):
        node = make_node()
        extracted = ReminderRequest(intent="create", title=None, due_date="2027-01-20")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["created_reminder"])
        self.assertIn("what would you like to be reminded about", result["reminder_error"].lower())

    def test_asks_for_missing_date(self):
        node = make_node()
        extracted = ReminderRequest(intent="create", title="Change AC filters", due_date=None)

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["created_reminder"])
        self.assertIn("when", result["reminder_error"].lower())

    def test_asks_to_clarify_unparseable_date(self):
        node = make_node()
        extracted = ReminderRequest(intent="create", title="Change AC filters", due_date="sometime soon")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["created_reminder"])
        self.assertIn("couldn't quite parse", result["reminder_error"].lower())

    def test_does_not_create_duplicate_on_repeated_turn(self):
        # Conversation history is re-parsed every turn, so a reminder created
        # two turns ago can resurface in extraction again. It must not be
        # re-created (or re-confirmed) each time.
        existing = SimpleNamespace(id="reminder-existing", title="Change AC filters", status="pending")
        node = make_node(active=[existing])
        extracted = ReminderRequest(intent="create", title="Change AC filters", due_date="2027-01-20")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["created_reminder"])
        self.assertIsNone(result["reminder_error"])
        self.assertEqual(len(node.service.created), 0)

    def test_does_not_look_up_appliance_when_none_mentioned(self):
        node = make_node()
        extracted = ReminderRequest(intent="create", title="Renew home insurance", due_date="2027-01-20")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["created_reminder"].appliance_id)
        self.assertEqual(node.appliance_service.lookups, [])

    def test_links_reminder_to_unambiguously_matched_appliance(self):
        appliance_id = "bff9c2f1-d3c9-4a2a-aefb-0252a5fb2cf0"
        microwave = SimpleNamespace(id=appliance_id, name="Microwave")
        node = make_node(appliances=[microwave])
        extracted = ReminderRequest(
            intent="create", title="Clean the microwave", due_date="2027-01-20", appliance_type="Microwave"
        )

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["reminder_error"])
        self.assertEqual(str(result["created_reminder"].appliance_id), appliance_id)

    def test_asks_for_clarification_when_multiple_appliances_match(self):
        matches = [
            SimpleNamespace(id="appliance-1", name="Kitchen Microwave"),
            SimpleNamespace(id="appliance-2", name="Garage Microwave"),
        ]
        node = make_node(appliances=matches)
        extracted = ReminderRequest(
            intent="create", title="Clean the microwave", due_date="2027-01-20", appliance_type="Microwave"
        )

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["created_reminder"])
        self.assertIsNotNone(result["reminder_error"])
        self.assertEqual(len(node.service.created), 0)

    def test_creates_reminder_unlinked_when_no_appliance_matches(self):
        node = make_node(appliances=[])
        extracted = ReminderRequest(
            intent="create", title="Clean the microwave", due_date="2027-01-20", appliance_type="Microwave"
        )

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["reminder_error"])
        self.assertIsNone(result["created_reminder"].appliance_id)


class ReminderNodeListTestCase(unittest.TestCase):
    def test_returns_active_reminders(self):
        reminders = [
            SimpleNamespace(id="r1", title="Change AC filters", due_date=datetime(2027, 1, 20), status="pending")
        ]
        node = make_node(active=reminders)
        extracted = ReminderRequest(intent="list")

        result = node._resolve(extracted, user_id="user-1")

        self.assertEqual(result["reminder_list"], reminders)
        self.assertIsNone(result["reminder_error"])

    def test_returns_empty_list_when_none_exist(self):
        node = make_node(active=[])
        extracted = ReminderRequest(intent="list")

        result = node._resolve(extracted, user_id="user-1")

        self.assertEqual(result["reminder_list"], [])


class ReminderNodeCancelTestCase(unittest.TestCase):
    def test_cancels_single_match(self):
        reminder = SimpleNamespace(id="r1", title="Change AC filters", status="pending")
        node = make_node(active=[reminder])
        extracted = ReminderRequest(intent="cancel", target_description="the AC filter one")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNotNone(result["dismissed_reminder"])
        self.assertEqual(result["dismissed_reminder"].id, "r1")
        self.assertEqual(result["dismissed_reminder"].status, "dismissed")

    def test_asks_for_clarification_when_ambiguous(self):
        # Regression guard mirroring the ambiguous-appliance-match fix: never
        # silently guess which reminder to cancel when more than one matches.
        reminders = [
            SimpleNamespace(id="r1", title="Change AC filters", status="pending"),
            SimpleNamespace(id="r2", title="Change furnace filters", status="pending"),
        ]
        node = make_node(active=reminders)
        extracted = ReminderRequest(intent="cancel", target_description="filter")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["dismissed_reminder"])
        self.assertIsNotNone(result["reminder_error"])

    def test_reports_no_match_found(self):
        node = make_node(active=[])
        extracted = ReminderRequest(intent="cancel", target_description="insurance")

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["dismissed_reminder"])
        self.assertIn("couldn't find", result["reminder_error"].lower())

    def test_asks_which_reminder_when_target_missing(self):
        node = make_node(active=[SimpleNamespace(id="r1", title="Change AC filters", status="pending")])
        extracted = ReminderRequest(intent="cancel", target_description=None)

        result = node._resolve(extracted, user_id="user-1")

        self.assertIsNone(result["dismissed_reminder"])
        self.assertIsNotNone(result["reminder_error"])


if __name__ == "__main__":
    unittest.main()
