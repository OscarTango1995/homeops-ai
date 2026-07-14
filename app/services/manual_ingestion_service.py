from uuid import UUID

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.ai.extraction.document import DocumentExtraction, extract_from_image, extract_from_text
from app.ai.vector_store import PineconeVectorRepository
from app.core.pdf import extract_text_from_pdf

# Deliberately plain functions, not a class or an Inngest step -- this logic is
# called synchronously today and can be wrapped in a background/durable executor
# later (Day 9) without touching this module.


def chunk_text(text: str) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    return splitter.split_text(text)


def ingest_and_extract(
    contents: bytes,
    content_type: str,
    user_id: UUID,
    appliance_id: UUID,
    manual_id: UUID,
) -> DocumentExtraction:
    """Parses the upload, indexes it into Pinecone for later RAG (PDFs only --
    images are extracted directly without a text/chunking step), and returns
    structured facts extracted from its content.
    """
    if content_type == "application/pdf":
        text = extract_text_from_pdf(contents)
        if text is None:
            raise ValueError(
                "PDF has no extractable text; upload a photo of the document instead"
            )
        chunks = chunk_text(text)
        PineconeVectorRepository().upsert_chunks(chunks, user_id, appliance_id, manual_id)
        return extract_from_text(text)

    return extract_from_image(contents, content_type)
