import unittest
from types import SimpleNamespace

from app.ai.graph import (
    route_after_appliance,
    route_after_maintenance,
    route_after_supervisor,
)
from app.ai.shared.types import Agent


class RouteAfterSupervisorTestCase(unittest.TestCase):
    def test_routes_to_reminder_agent(self):
        state = {"selected_agents": [Agent.REMINDER]}

        self.assertEqual(route_after_supervisor(state), "reminder")

    def test_asset_takes_priority_over_reminder(self):
        state = {"selected_agents": [Agent.ASSET, Agent.REMINDER]}

        self.assertEqual(route_after_supervisor(state), "asset")

    def test_reminder_takes_priority_over_appliance(self):
        state = {"selected_agents": [Agent.REMINDER, Agent.APPLIANCE]}

        self.assertEqual(route_after_supervisor(state), "reminder")

    def test_routes_to_maintenance_agent_when_no_appliance_mentioned(self):
        # e.g. "do I have any maintenance scheduled?" with no specific
        # appliance named — appliance agent wasn't selected at all.
        state = {"selected_agents": [Agent.MAINTENANCE]}

        self.assertEqual(route_after_supervisor(state), "maintenance")

    def test_appliance_takes_priority_over_maintenance(self):
        # When both are selected (e.g. "does my AC have maintenance
        # scheduled?"), appliance must run first so it can populate/filter
        # by the matched appliance(s) before maintenance runs.
        state = {"selected_agents": [Agent.APPLIANCE, Agent.MAINTENANCE]}

        self.assertEqual(route_after_supervisor(state), "appliance")


class RouteAfterApplianceTestCase(unittest.TestCase):
    def test_goes_straight_to_responder_when_appliance_match_is_ambiguous(self):
        # Regression test: with multiple homes, a generic mention like "the AC"
        # can match more than one owned appliance. Diagnosing or researching
        # against a silently-guessed appliance would be actively wrong, so
        # ambiguity must short-circuit straight to the responder to ask which
        # one is meant, even though manual/research were also selected.
        state = {
            "selected_agents": [Agent.MANUAL, Agent.RESEARCH],
            "appliances": [SimpleNamespace(id="a1"), SimpleNamespace(id="a2")],
        }

        self.assertEqual(route_after_appliance(state), "responder")

    def test_routes_to_manual_when_exactly_one_match(self):
        state = {
            "selected_agents": [Agent.MANUAL],
            "appliances": [SimpleNamespace(id="a1")],
        }

        self.assertEqual(route_after_appliance(state), "manual")

    def test_routes_to_maintenance_when_exactly_one_match(self):
        state = {
            "selected_agents": [Agent.MAINTENANCE, Agent.MANUAL],
            "appliances": [SimpleNamespace(id="a1")],
        }

        self.assertEqual(route_after_appliance(state), "maintenance")

    def test_routes_to_research_when_exactly_one_match_and_no_manual(self):
        state = {
            "selected_agents": [Agent.RESEARCH],
            "appliances": [SimpleNamespace(id="a1")],
        }

        self.assertEqual(route_after_appliance(state), "research")

    def test_falls_through_to_research_when_no_match_at_all(self):
        # Zero matches isn't ambiguous — there's nothing to pick between, so
        # research remains a valid fallback for a general question.
        state = {
            "selected_agents": [Agent.RESEARCH],
            "appliances": [],
        }

        self.assertEqual(route_after_appliance(state), "research")

    def test_routes_to_responder_when_neither_manual_nor_research_selected(self):
        state = {
            "selected_agents": [],
            "appliances": [SimpleNamespace(id="a1")],
        }

        self.assertEqual(route_after_appliance(state), "responder")


class RouteAfterMaintenanceTestCase(unittest.TestCase):
    def test_routes_to_manual_when_selected(self):
        state = {"selected_agents": [Agent.MANUAL]}

        self.assertEqual(route_after_maintenance(state), "manual")

    def test_routes_to_research_when_selected_and_no_manual(self):
        state = {"selected_agents": [Agent.RESEARCH]}

        self.assertEqual(route_after_maintenance(state), "research")

    def test_routes_to_responder_when_neither_selected(self):
        state = {"selected_agents": []}

        self.assertEqual(route_after_maintenance(state), "responder")


if __name__ == "__main__":
    unittest.main()
