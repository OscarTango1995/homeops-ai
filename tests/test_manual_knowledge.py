import os
import tempfile
import unittest
from pathlib import Path

from app.config.settings import settings
from app.services.manual_knowledge_service import ManualKnowledgeService


class FakeVectorStore:
    def __init__(self):
        self.upserts = []
        self.queries = []
        self.deletes = []

    def upsert(self, vectors):
        self.upserts.append(vectors)

    def delete_by_manual(self, manual_id):
        self.deletes.append(manual_id)

    def query(self, *, vector, top_k, filter=None):
        self.queries.append({"vector": vector, "top_k": top_k, "filter": filter})
        return [
            {"id": "chunk-1", "metadata": {"text": "Reset the appliance by holding the power button."}, "score": 0.9}
        ]


class FakeEmbeddingClient:
    def embed(self, texts):
        return [[float(len(text))] for text in texts]


class ManualKnowledgeServiceTestCase(unittest.TestCase):
    def test_ingest_and_retrieve_manual_content(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "manual.txt"
            path.write_text("Reset the appliance by holding the power button.\n\nClean the filter monthly.", encoding="utf-8")

            vector_store = FakeVectorStore()
            embedding_client = FakeEmbeddingClient()
            service = ManualKnowledgeService(
                vector_store=vector_store,
                embedding_client=embedding_client,
            )

            count = service.ingest_manual(
                manual_id="manual-123",
                appliance_id="appliance-123",
                file_path=str(path),
            )

            self.assertEqual(count, 2)
            self.assertEqual(len(vector_store.upserts), 1)

            context = service.retrieve_context(
                query="How do I reset it?",
                appliance_id="appliance-123",
                top_k=3,
            )

            self.assertIn("Reset the appliance", context)

    def test_ingest_manual_resolves_upload_directory_paths(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            upload_dir = Path(tmpdir) / "uploads"
            upload_dir.mkdir(parents=True, exist_ok=True)
            path = upload_dir / "manual.txt"
            path.write_text("Reset the appliance by holding the power button.", encoding="utf-8")

            original_upload_dir = settings.upload_dir
            settings.upload_dir = str(upload_dir)
            try:
                vector_store = FakeVectorStore()
                embedding_client = FakeEmbeddingClient()
                service = ManualKnowledgeService(
                    vector_store=vector_store,
                    embedding_client=embedding_client,
                )

                count = service.ingest_manual(
                    manual_id="manual-456",
                    appliance_id="appliance-456",
                    file_path="/uploads/manual.txt",
                )

                self.assertEqual(count, 1)
            finally:
                settings.upload_dir = original_upload_dir

    def test_delete_manual_removes_vectors_and_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "manual.txt"
            path.write_text("Reset the appliance by holding the power button.", encoding="utf-8")

            vector_store = FakeVectorStore()
            service = ManualKnowledgeService(
                vector_store=vector_store,
                embedding_client=FakeEmbeddingClient(),
            )

            service.delete_manual(manual_id="manual-123", file_path=str(path))

            self.assertEqual(vector_store.deletes, ["manual-123"])
            self.assertFalse(path.exists())

    def test_delete_manual_skips_missing_file(self):
        vector_store = FakeVectorStore()
        service = ManualKnowledgeService(
            vector_store=vector_store,
            embedding_client=FakeEmbeddingClient(),
        )

        service.delete_manual(manual_id="manual-456", file_path="/does/not/exist.txt")

        self.assertEqual(vector_store.deletes, ["manual-456"])


if __name__ == "__main__":
    unittest.main()
