import asyncio
import unittest
from unittest.mock import patch

from app.services.inngest_functions import delete_manual_from_event, ingest_manual_from_event


class IngestManualFromEventTestCase(unittest.TestCase):
    def test_ingests_via_orchestrator_with_event_payload(self):
        with patch("app.services.inngest_functions.ingest_manual_with_maintenance") as mock_orchestrator:
            mock_orchestrator.return_value = {"chunks": 3, "maintenance_created": 2}

            result = asyncio.run(
                ingest_manual_from_event(
                    {
                        "manual_id": "manual-1",
                        "appliance_id": "appliance-1",
                        "file_path": "/tmp/manual.pdf",
                    }
                )
            )

        mock_orchestrator.assert_called_once_with(
            manual_id="manual-1",
            appliance_id="appliance-1",
            file_path="/tmp/manual.pdf",
        )
        self.assertEqual(result, {"manual_id": "manual-1", "chunks": 3, "maintenance_created": 2})


class DeleteManualFromEventTestCase(unittest.TestCase):
    def test_deletes_via_manual_knowledge_service_with_event_payload(self):
        with patch("app.services.inngest_functions.ManualKnowledgeService") as mock_service_cls:
            result = asyncio.run(
                delete_manual_from_event(
                    {
                        "manual_id": "manual-1",
                        "file_path": "/tmp/manual.pdf",
                    }
                )
            )

        mock_service_cls.return_value.delete_manual.assert_called_once_with(
            manual_id="manual-1",
            file_path="/tmp/manual.pdf",
        )
        self.assertEqual(result, {"manual_id": "manual-1", "deleted": True})


if __name__ == "__main__":
    unittest.main()
