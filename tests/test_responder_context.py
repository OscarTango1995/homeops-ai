import unittest
from types import SimpleNamespace

from langchain_core.messages import HumanMessage

from app.ai.responder.service import ResponderService


class ResponderContextTestCase(unittest.TestCase):
    def test_matching_appliances_includes_room_and_home_names(self):
        home_a = SimpleNamespace(name="Main House")
        room_a = SimpleNamespace(name="Kitchen", home=home_a)
        home_b = SimpleNamespace(name="Lake House")
        room_b = SimpleNamespace(name="Bedroom", home=home_b)

        appliances = [
            SimpleNamespace(name="AC", brand="LG", model=None, appliance_type="Air Conditioner", room=room_a),
            SimpleNamespace(name="AC", brand="LG", model=None, appliance_type="Air Conditioner", room=room_b),
        ]

        state = {
            "messages": [HumanMessage(content="the ac is not cooling")],
            "appliances": appliances,
        }

        context = ResponderService()._build_context(state)

        self.assertIn("Room: Kitchen", context)
        self.assertIn("Home: Main House", context)
        self.assertIn("Room: Bedroom", context)
        self.assertIn("Home: Lake House", context)

    def test_newly_created_appliance_omits_warranty_lines_when_not_given(self):
        created_appliance = SimpleNamespace(
            name="Dishwasher",
            brand="Bosch",
            model=None,
            appliance_type="Dishwasher",
            purchase_date=None,
            warranty_expiration_date=None,
        )

        state = {
            "messages": [HumanMessage(content="add a dishwasher")],
            "created_appliance": created_appliance,
        }

        context = ResponderService()._build_context(state)

        self.assertIn("Newly Created Appliance", context)
        self.assertNotIn("Warranty Start", context)
        self.assertNotIn("Warranty End", context)

    def test_newly_created_appliance_includes_warranty_lines_when_given(self):
        created_appliance = SimpleNamespace(
            name="Dishwasher",
            brand="Bosch",
            model=None,
            appliance_type="Dishwasher",
            purchase_date="2024-01-01",
            warranty_expiration_date="2026-01-01",
        )

        state = {
            "messages": [HumanMessage(content="add a dishwasher")],
            "created_appliance": created_appliance,
        }

        context = ResponderService()._build_context(state)

        self.assertIn("Warranty Start: 2024-01-01", context)
        self.assertIn("Warranty End: 2026-01-01", context)

    def test_home_list_renders_every_home(self):
        homes = [
            SimpleNamespace(name="Main House", address="1 Main St"),
            SimpleNamespace(name="Lake House", address="2 Lake Rd"),
            SimpleNamespace(name="Ski Cabin", address="3 Peak Rd"),
        ]
        state = {"messages": [HumanMessage(content="what homes do I have")], "home_list": homes}

        context = ResponderService()._build_context(state)

        self.assertIn("Main House", context)
        self.assertIn("Lake House", context)
        self.assertIn("Ski Cabin", context)

    def test_empty_home_list_renders_none(self):
        state = {"messages": [HumanMessage(content="what homes do I have")], "home_list": []}

        context = ResponderService()._build_context(state)

        self.assertIn("Homes:\nNone", context)

    def test_room_list_mentions_home_name(self):
        home = SimpleNamespace(name="Lake House")
        rooms = [SimpleNamespace(name="Garage", home=home)]
        state = {"messages": [HumanMessage(content="what rooms are in my lake house")], "room_list": rooms}

        context = ResponderService()._build_context(state)

        self.assertIn("Garage at Lake House", context)

    def test_deleted_home_context_block(self):
        deleted_home = SimpleNamespace(name="Lake House")
        state = {"messages": [HumanMessage(content="delete my lake house")], "deleted_home": deleted_home}

        context = ResponderService()._build_context(state)

        self.assertIn("Deleted Home", context)
        self.assertIn("Lake House", context)

    def test_updated_home_context_block(self):
        updated_home = SimpleNamespace(name="Beach House", address="2 Lake Rd")
        state = {"messages": [HumanMessage(content="rename my lake house")], "updated_home": updated_home}

        context = ResponderService()._build_context(state)

        self.assertIn("Updated Home", context)
        self.assertIn("Beach House", context)


if __name__ == "__main__":
    unittest.main()
