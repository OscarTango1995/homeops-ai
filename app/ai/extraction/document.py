import base64

from pydantic import BaseModel, Field

from app.ai.llm import get_chat_model
from app.ai.observability import flush_langfuse, get_langfuse_handler


class DocumentExtraction(BaseModel):
    document_type: str = Field(
        ..., description="e.g. 'manual', 'receipt', 'warranty card'"
    )
    brand: str | None = Field(None, description="Appliance brand mentioned in the document")
    model_number: str | None = Field(
        None, description="Model number mentioned in the document"
    )
    purchase_date: str | None = Field(
        None, description="ISO 8601 date (YYYY-MM-DD) of purchase, if mentioned"
    )
    warranty_expiration_date: str | None = Field(
        None,
        description=(
            "ISO 8601 date (YYYY-MM-DD) the warranty expires, if stated directly or "
            "computable from a purchase date plus a stated warranty length"
        ),
    )
    summary: str = Field(..., description="A 1-3 sentence summary of what this document contains")


_SYSTEM_PROMPT = (
    "You extract structured facts from home appliance documents (manuals, receipts, "
    "warranty cards). Use only information present in the text/image. If a field is "
    "not present, return null rather than guessing."
)


def extract_from_text(text: str) -> DocumentExtraction:
    structured_model = get_chat_model().with_structured_output(DocumentExtraction)
    result = structured_model.invoke(
        [("system", _SYSTEM_PROMPT), ("human", text[:15000])],
        config={"callbacks": [get_langfuse_handler()]},
    )
    flush_langfuse()
    return result


def extract_from_image(image_bytes: bytes, mime_type: str) -> DocumentExtraction:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    structured_model = get_chat_model().with_structured_output(DocumentExtraction)
    result = structured_model.invoke(
        [
            ("system", _SYSTEM_PROMPT),
            (
                "human",
                [
                    {"type": "text", "text": "Extract facts from this document image."},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{b64}", "detail": "auto"},
                    },
                ],
            ),
        ],
        config={"callbacks": [get_langfuse_handler()]},
    )
    flush_langfuse()
    return result
