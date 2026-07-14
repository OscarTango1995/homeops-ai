from uuid import UUID

from langchain_core.documents import Document
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone, ServerlessSpec

from app.ai.embeddings import get_embeddings
from app.config.settings import settings

_pc = Pinecone(api_key=settings.pinecone_api_key)


def _ensure_index() -> None:
    if not _pc.has_index(settings.pinecone_index_name):
        _pc.create_index(
            name=settings.pinecone_index_name,
            dimension=1536,  # matches text-embedding-3-small
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
            deletion_protection="disabled",
        )


class PineconeVectorRepository:
    def __init__(self):
        _ensure_index()
        self._store = PineconeVectorStore(
            index=_pc.Index(settings.pinecone_index_name), embedding=get_embeddings()
        )

    def upsert_chunks(
        self, chunks: list[str], user_id: UUID, appliance_id: UUID, manual_id: UUID
    ) -> None:
        documents = [
            Document(
                page_content=chunk,
                metadata={
                    "user_id": str(user_id),
                    "appliance_id": str(appliance_id),
                    "manual_id": str(manual_id),
                },
            )
            for chunk in chunks
        ]
        ids = [f"{manual_id}-{i}" for i in range(len(chunks))]
        self._store.add_documents(documents, ids=ids)

    def query(
        self,
        query_text: str,
        user_id: UUID,
        appliance_id: UUID | None = None,
        top_k: int = 5,
    ) -> list[str]:
        filter_dict: dict[str, str] = {"user_id": str(user_id)}
        if appliance_id is not None:
            filter_dict["appliance_id"] = str(appliance_id)
        results = self._store.similarity_search(query_text, k=top_k, filter=filter_dict)
        return [doc.page_content for doc in results]
