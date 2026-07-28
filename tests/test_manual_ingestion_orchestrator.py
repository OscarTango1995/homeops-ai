import unittest
from unittest.mock import MagicMock, patch

from app.services.manual_ingestion_orchestrator import ingest_manual_with_maintenance


class IngestManualWithMaintenanceTestCase(unittest.TestCase):
    def _patch_all(self):
        return (
            patch("app.services.manual_ingestion_orchestrator.ManualKnowledgeService"),
            patch("app.services.manual_ingestion_orchestrator.MaintenanceScheduleService"),
            patch("app.services.manual_ingestion_orchestrator.SessionLocal"),
        )

    def test_ingests_and_extracts_maintenance_schedule(self):
        knowledge_patch, schedule_patch, session_patch = self._patch_all()
        with knowledge_patch as mock_knowledge_cls, schedule_patch as mock_schedule_cls, session_patch as mock_session_cls:
            mock_knowledge = mock_knowledge_cls.return_value
            mock_knowledge.ingest_manual.return_value = 4
            mock_knowledge.extract_text.return_value = "Replace filter every 3 months."
            mock_schedule_cls.return_value.extract_and_create.return_value = 1

            result = ingest_manual_with_maintenance(
                manual_id="manual-1", appliance_id="appliance-1", file_path="/tmp/manual.pdf"
            )

        mock_knowledge.ingest_manual.assert_called_once_with(
            manual_id="manual-1", appliance_id="appliance-1", file_path="/tmp/manual.pdf"
        )
        mock_schedule_cls.return_value.extract_and_create.assert_called_once_with(
            appliance_id="appliance-1", manual_text="Replace filter every 3 months."
        )
        mock_session_cls.return_value.close.assert_called_once()
        self.assertEqual(result, {"chunks": 4, "maintenance_created": 1})

    def test_still_asks_schedule_service_when_no_text(self):
        # Empty manual text isn't a reason to skip the step entirely — the
        # schedule service itself decides whether to fall back to research,
        # so the orchestrator must still hand it the (empty) text.
        knowledge_patch, schedule_patch, session_patch = self._patch_all()
        with knowledge_patch as mock_knowledge_cls, schedule_patch as mock_schedule_cls, session_patch:
            mock_knowledge_cls.return_value.ingest_manual.return_value = 2
            mock_knowledge_cls.return_value.extract_text.return_value = ""
            mock_schedule_cls.return_value.extract_and_create.return_value = 3

            result = ingest_manual_with_maintenance(
                manual_id="manual-1", appliance_id="appliance-1", file_path="/tmp/manual.pdf"
            )

        mock_schedule_cls.return_value.extract_and_create.assert_called_once_with(
            appliance_id="appliance-1", manual_text=""
        )
        self.assertEqual(result, {"chunks": 2, "maintenance_created": 3})

    def test_maintenance_extraction_failure_does_not_break_ingestion(self):
        # Chunking/embedding is the primary job; the manual must still end up
        # searchable even if the bonus maintenance-schedule step blows up.
        knowledge_patch, schedule_patch, session_patch = self._patch_all()
        with knowledge_patch as mock_knowledge_cls, schedule_patch as mock_schedule_cls, session_patch as mock_session_cls:
            mock_knowledge_cls.return_value.ingest_manual.return_value = 5
            mock_knowledge_cls.return_value.extract_text.return_value = "Some manual text."
            mock_schedule_cls.return_value.extract_and_create.side_effect = RuntimeError("LLM exploded")

            result = ingest_manual_with_maintenance(
                manual_id="manual-1", appliance_id="appliance-1", file_path="/tmp/manual.pdf"
            )

        self.assertEqual(result, {"chunks": 5, "maintenance_created": 0})
        mock_session_cls.return_value.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
