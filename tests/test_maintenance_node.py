import unittest
from datetime import datetime
from types import SimpleNamespace

from app.ai.maintenance.models import MaintenanceRequest
from app.ai.maintenance.node import MaintenanceNode


class FakeMaintenanceService:
    def __init__(self, by_appliance=None, for_user=None, next_occurrences=None):
        self.by_appliance = by_appliance or {}
        self.for_user = for_user if for_user is not None else []
        self.next_occurrences = next_occurrences or {}
        self.get_all_calls = []
        self.get_all_for_user_calls = []
        self.updated = []

    def get_all(self, appliance_id, user_id):
        self.get_all_calls.append((appliance_id, user_id))
        return self.by_appliance.get(appliance_id, [])

    def get_all_for_user(self, user_id):
        self.get_all_for_user_calls.append(user_id)
        return self.for_user

    def update(self, record_id, update_data, user_id):
        pool = self.for_user or [r for records in self.by_appliance.values() for r in records]
        record = next(r for r in pool if r.id == record_id)
        for field, value in update_data.model_dump(exclude_unset=True).items():
            setattr(record, field, value)
        record.next_occurrence = self.next_occurrences.get(record_id)
        self.updated.append(record)
        return record


def make_node(*, by_appliance=None, for_user=None, next_occurrences=None):
    node = MaintenanceNode(db=None)
    node.service = FakeMaintenanceService(
        by_appliance=by_appliance, for_user=for_user, next_occurrences=next_occurrences
    )
    return node


def record(**overrides):
    defaults = dict(
        id="record-1",
        maintenance_type="Clean filter",
        performed_at=None,
        next_due_date=datetime(2027, 1, 1),
    )
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


class MaintenanceNodeListTestCase(unittest.TestCase):
    def test_fetches_across_all_appliances_when_none_matched(self):
        records = [record(id="m1")]
        node = make_node(for_user=records)

        result = node._resolve(MaintenanceRequest(action="list"), user_id="user-1", appliances=[])

        self.assertEqual(result["maintenance_records"], records)
        self.assertEqual(node.service.get_all_for_user_calls, ["user-1"])
        self.assertEqual(node.service.get_all_calls, [])

    def test_fetches_across_all_appliances_when_ambiguous(self):
        # Two+ appliance matches means route_after_appliance already sent
        # this to the responder before maintenance would run, but the node
        # itself should still fall back to the user-wide query defensively.
        records = [record(id="m1")]
        node = make_node(for_user=records)
        appliances = [SimpleNamespace(id="a1"), SimpleNamespace(id="a2")]

        result = node._resolve(MaintenanceRequest(action="list"), user_id="user-1", appliances=appliances)

        self.assertEqual(result["maintenance_records"], records)
        self.assertEqual(node.service.get_all_calls, [])

    def test_filters_to_single_matched_appliance(self):
        records = [record(id="m1")]
        node = make_node(by_appliance={"a1": records})

        result = node._resolve(
            MaintenanceRequest(action="list"), user_id="user-1", appliances=[SimpleNamespace(id="a1")]
        )

        self.assertEqual(result["maintenance_records"], records)
        self.assertEqual(node.service.get_all_calls, [("a1", "user-1")])
        self.assertEqual(node.service.get_all_for_user_calls, [])

    def test_defaults_to_list_when_action_is_none(self):
        records = [record(id="m1")]
        node = make_node(for_user=records)

        result = node._resolve(MaintenanceRequest(action=None), user_id="user-1", appliances=[])

        self.assertEqual(result["maintenance_records"], records)


class MaintenanceNodeCompleteTestCase(unittest.TestCase):
    def test_marks_single_match_complete(self):
        pending = record(id="m1", maintenance_type="Clean filter")
        node = make_node(by_appliance={"a1": [pending]})
        extracted = MaintenanceRequest(action="complete", target_description="filter cleaning")

        result = node._resolve(extracted, user_id="user-1", appliances=[SimpleNamespace(id="a1")])

        self.assertIsNotNone(result["completed_maintenance_record"])
        self.assertEqual(result["completed_maintenance_record"].id, "m1")
        self.assertIsNotNone(result["completed_maintenance_record"].performed_at)
        self.assertIsNone(result["maintenance_error"])

    def test_surfaces_next_occurrence_when_service_schedules_one(self):
        # Recurring tasks (interval known from the manual) get their next
        # occurrence auto-scheduled by the service; the node must relay that
        # back so the responder can mention the new due date.
        pending = record(id="m1", maintenance_type="Clean filter")
        next_occurrence = record(id="m2", maintenance_type="Clean filter", next_due_date=datetime(2027, 4, 1))
        node = make_node(by_appliance={"a1": [pending]}, next_occurrences={"m1": next_occurrence})
        extracted = MaintenanceRequest(action="complete", target_description="filter cleaning")

        result = node._resolve(extracted, user_id="user-1", appliances=[SimpleNamespace(id="a1")])

        self.assertEqual(result["next_maintenance_occurrence"], next_occurrence)

    def test_no_next_occurrence_for_a_non_recurring_task(self):
        pending = record(id="m1", maintenance_type="Clean filter")
        node = make_node(by_appliance={"a1": [pending]})
        extracted = MaintenanceRequest(action="complete", target_description="filter cleaning")

        result = node._resolve(extracted, user_id="user-1", appliances=[SimpleNamespace(id="a1")])

        self.assertIsNone(result["next_maintenance_occurrence"])

    def test_ignores_already_completed_records(self):
        already_done = record(id="m1", maintenance_type="Clean filter", performed_at=datetime(2026, 1, 1))
        node = make_node(by_appliance={"a1": [already_done]})
        extracted = MaintenanceRequest(action="complete", target_description="filter cleaning")

        result = node._resolve(extracted, user_id="user-1", appliances=[SimpleNamespace(id="a1")])

        self.assertIsNone(result["completed_maintenance_record"])
        self.assertIn("couldn't find", result["maintenance_error"].lower())

    def test_asks_for_clarification_when_ambiguous(self):
        pending = [
            record(id="m1", maintenance_type="Clean AC filter"),
            record(id="m2", maintenance_type="Clean furnace filter"),
        ]
        node = make_node(for_user=pending)
        extracted = MaintenanceRequest(action="complete", target_description="filter")

        result = node._resolve(extracted, user_id="user-1", appliances=[])

        self.assertIsNone(result["completed_maintenance_record"])
        self.assertIsNotNone(result["maintenance_error"])

    def test_reports_no_match_found(self):
        node = make_node(for_user=[])
        extracted = MaintenanceRequest(action="complete", target_description="insurance renewal")

        result = node._resolve(extracted, user_id="user-1", appliances=[])

        self.assertIsNone(result["completed_maintenance_record"])
        self.assertIn("couldn't find", result["maintenance_error"].lower())

    def test_asks_which_task_when_target_missing(self):
        node = make_node(for_user=[record(id="m1")])
        extracted = MaintenanceRequest(action="complete", target_description=None)

        result = node._resolve(extracted, user_id="user-1", appliances=[])

        self.assertIsNone(result["completed_maintenance_record"])
        self.assertIsNotNone(result["maintenance_error"])

    def test_generic_verbs_do_not_cause_false_ambiguity(self):
        # Regression test: a real user had 7 pending tasks, most starting with
        # "Replace"/"Change"/"Clean". Saying "I replaced the air filter" used
        # to match every task sharing just the verb ("Replace water filters",
        # "Change water filter", etc.), making it impossible to ever resolve
        # which one was meant no matter how the request was reworded.
        pending = [
            record(id="m1", maintenance_type="Clean refrigerator coils"),
            record(id="m2", maintenance_type="Check door seals"),
            record(id="m3", maintenance_type="Replace water filters"),
            record(id="m4", maintenance_type="Clean interior of refrigerator"),
            record(id="m5", maintenance_type="Replace baking soda deodorizer box"),
            record(id="m6", maintenance_type="Change water filter"),
            record(id="m7", maintenance_type="Change air filter"),
        ]
        node = make_node(for_user=pending)
        extracted = MaintenanceRequest(action="complete", target_description="the air filter")

        result = node._resolve(extracted, user_id="user-1", appliances=[])

        self.assertIsNotNone(result["completed_maintenance_record"])
        self.assertEqual(result["completed_maintenance_record"].id, "m7")
        self.assertIsNone(result["maintenance_error"])


if __name__ == "__main__":
    unittest.main()
