import os
import re
from pathlib import Path
from typing import Any

from openai import OpenAI
from pinecone import Pinecone

from app.config.settings import settings

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - optional dependency
    PdfReader = None


class OpenAIEmbeddingClient:
    def __init__(self, client: OpenAI | None = None, model: str | None = None):
        self.client = client
        self.model = model or os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")

    def _get_client(self) -> OpenAI | None:
        if self.client is None:
            api_key = settings.openai_api_key
            if not api_key:
                return None
            self.client = OpenAI(api_key=api_key)
        return self.client

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        client = self._get_client()
        if client is None:
            return [[0.0] for _ in texts]
        response = client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in response.data]


class PineconeVectorStore:
    def __init__(self, api_key: str | None = None, index_name: str | None = None):
        self.api_key = api_key or settings.pinecone_api_key
        self.index_name = index_name or settings.pinecone_index_name
        self._index: Any = None

    def _get_index(self) -> Any:
        if not self._index:
            if not self.api_key or not self.index_name:
                return None
            pc = Pinecone(api_key=self.api_key)
            self._index = pc.Index(self.index_name)
        return self._index

    def upsert(self, vectors: list[dict[str, Any]]) -> None:
        if not self.api_key or not self.index_name:
            return
        index = self._get_index()
        if not index:
            return
        try:
            records = []
            for vec in vectors:
                metadata = vec.get("metadata", {})
                record = {"_id": vec["id"], "text": metadata.get("text", "")}
                for key, value in metadata.items():
                    if key != "text":
                        record[key] = value
                records.append(record)
            index.upsert_records(records=records, namespace="docs")
            print(f"Upserted {len(records)} records to Pinecone")
        except Exception as exc:
            print(f"Pinecone upsert failed: {exc}")
            raise

    def delete_by_manual(self, manual_id: str) -> None:
        if not self.api_key or not self.index_name:
            return
        index = self._get_index()
        if not index:
            return
        try:
            index.delete(filter={"manual_id": manual_id}, namespace="docs")
            print(f"Deleted vectors for manual {manual_id} from Pinecone")
        except Exception as exc:
            print(f"Pinecone delete failed for manual {manual_id}: {exc}")
            raise

    def query(self, *, text: str, top_k: int = 4, filter: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        if not self.api_key or not self.index_name:
            return []
        index = self._get_index()
        if not index:
            return []
        try:
            search_query: dict[str, Any] = {"top_k": top_k, "inputs": {"text": text}}
            if filter:
                search_query["filter"] = filter
            results = index.search(
                namespace="docs",
                query=search_query,
            )
            matches = []
            for hit in results.get("result", {}).get("hits", []):
                matches.append({
                    "id": hit.id,
                    "metadata": hit.fields,
                    "score": hit.score,
                })
            return matches
        except Exception as exc:
            print(f"Pinecone query failed: {exc}")
            return []


class ManualKnowledgeService:
    def __init__(self, vector_store: PineconeVectorStore | None = None, embedding_client: OpenAIEmbeddingClient | None = None, chunk_size: int = 800, chunk_overlap: int = 120):
        self.vector_store = vector_store or PineconeVectorStore()
        self.embedding_client = embedding_client or OpenAIEmbeddingClient()
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _resolve_file_path(self, file_path: str) -> str | None:
        if not file_path:
            return None

        candidates: list[Path] = []
        raw_path = Path(file_path)
        upload_dir = Path(settings.upload_dir)
        if not upload_dir.is_absolute():
            upload_dir = Path(__file__).resolve().parents[2] / upload_dir

        if raw_path.is_absolute():
            candidates.append(raw_path)
        else:
            candidates.append(raw_path)
            candidates.append(Path.cwd() / raw_path)
            candidates.append(Path(__file__).resolve().parents[2] / raw_path)
            candidates.append(upload_dir / raw_path)
            candidates.append(upload_dir / raw_path.name)

        if raw_path.is_absolute() and raw_path.parts and raw_path.parts[0] == "/":
            candidates.append(Path(__file__).resolve().parents[2] / raw_path.relative_to("/"))
            if len(raw_path.parts) > 1 and raw_path.parts[1] == "uploads":
                candidates.append(upload_dir / raw_path.name)
            else:
                candidates.append(upload_dir / raw_path.relative_to("/"))

        for candidate in candidates:
            if candidate.exists():
                return str(candidate)

        return None

    def extract_text(self, file_path: str) -> str:
        """Public accessor for the manual's raw extracted text, used by
        maintenance-schedule extraction as well as ingestion itself."""
        return self._extract_text(file_path)

    def _extract_text(self, file_path: str) -> str:
        resolved_path = self._resolve_file_path(file_path)
        if not resolved_path:
            return ""

        if resolved_path.lower().endswith(".pdf"):
            if PdfReader is None:
                print(f"Manual ingestion error: pypdf is not installed, cannot extract PDF text from {resolved_path}")
                return ""
            reader = PdfReader(resolved_path)
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n\n".join(pages)

        with open(resolved_path, "r", encoding="utf-8") as handle:
            return handle.read()

    def _split_text(self, text: str) -> list[str]:
        if not text:
            return []

        paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
        if not paragraphs:
            return []

        chunks: list[str] = []
        for paragraph in paragraphs:
            if len(paragraph) <= self.chunk_size:
                chunks.append(paragraph)
                continue

            sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", paragraph) if part.strip()]
            current = ""
            for sentence in sentences:
                candidate = f"{current} {sentence}".strip()
                if len(candidate) <= self.chunk_size:
                    current = candidate
                else:
                    if current:
                        chunks.append(current)
                    current = sentence

            if current:
                chunks.append(current)

        return chunks

    def ingest_manual(self, *, manual_id: str, appliance_id: str, file_path: str) -> int:
        resolved_path = self._resolve_file_path(file_path)
        if not resolved_path:
            print(f"Manual ingestion skipped: file not found at {file_path}")
            return 0

        text = self._extract_text(file_path)
        if not text:
            print(f"Manual ingestion warning: no text extracted from {resolved_path}")
            return 0

        chunks = self._split_text(text)
        if not chunks:
            print(f"Manual ingestion warning: extracted text could not be split into chunks for {resolved_path}")
            return 0

        print(f"Ingesting manual {manual_id} from {resolved_path} ({len(chunks)} chunks)")
        embeddings = self.embedding_client.embed(chunks)
        vectors = []
        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict=False)):
            vectors.append(
                {
                    "id": f"{manual_id}-{index}",
                    "values": embedding,
                    "metadata": {
                        "manual_id": manual_id,
                        "appliance_id": appliance_id,
                        "text": chunk,
                        "chunk_index": index,
                    },
                }
            )

        if vectors:
            self.vector_store.upsert(vectors)
            print(f"Upserted {len(vectors)} vectors for manual {manual_id}")

        return len(chunks)

    def delete_manual(self, *, manual_id: str, file_path: str) -> None:
        self.vector_store.delete_by_manual(manual_id)

        resolved_path = self._resolve_file_path(file_path)
        if not resolved_path:
            print(f"Manual deletion skipped: file not found at {file_path}")
            return

        try:
            Path(resolved_path).unlink()
            print(f"Deleted manual file {resolved_path}")
        except OSError as exc:
            print(f"Failed to delete manual file {resolved_path}: {exc}")

    def retrieve_context(self, *, query: str, appliance_id: str | None = None, top_k: int = 4) -> str:
        if not query:
            return ""

        filter_payload = {"appliance_id": appliance_id} if appliance_id else None
        matches = self.vector_store.query(text=query, top_k=top_k, filter=filter_payload)

        contexts = [match.get("metadata", {}).get("text", "") for match in matches if match.get("metadata")]
        return "\n\n".join(contexts)
