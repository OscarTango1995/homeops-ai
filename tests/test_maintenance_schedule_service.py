import unittest

from app.services.maintenance_schedule_service import MaintenanceScheduleService


class FakeSearchClient:
    def __init__(self):
        self.calls = []

    def search(self, query, *, max_results=4, include_domains=None):
        self.calls.append({"query": query, "max_results": max_results, "include_domains": include_domains})
        if include_domains == ["reddit.com"]:
            return {"answer": None, "results": [{"content": "I replace mine every 3 months, works great."}]}
        return {"answer": "Official guidance summary.", "results": [{"content": "Clean coils every 6 months."}]}


class MaintenanceScheduleServiceSearchTestCase(unittest.TestCase):
    def test_search_general_maintenance_queries_both_general_and_reddit(self):
        search_client = FakeSearchClient()
        service = MaintenanceScheduleService(db=None, search_client=search_client)
        appliance = type("Appliance", (), {"appliance_type": "Refrigerator", "name": "Fridge"})()

        text = service._search_general_maintenance(appliance)

        self.assertEqual(len(search_client.calls), 2)
        self.assertIsNone(search_client.calls[0]["include_domains"])
        self.assertEqual(search_client.calls[1]["include_domains"], ["reddit.com"])
        self.assertIn("Official guidance summary.", text)
        self.assertIn("Clean coils every 6 months.", text)
        self.assertIn("I replace mine every 3 months, works great.", text)

    def test_search_general_maintenance_returns_empty_without_appliance_type_or_name(self):
        search_client = FakeSearchClient()
        service = MaintenanceScheduleService(db=None, search_client=search_client)
        appliance = type("Appliance", (), {"appliance_type": None, "name": None})()

        text = service._search_general_maintenance(appliance)

        self.assertEqual(text, "")
        self.assertEqual(search_client.calls, [])


if __name__ == "__main__":
    unittest.main()
