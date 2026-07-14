import base64

from pydantic import BaseModel, Field

from app.ai.llm import get_chat_model
from app.ai.observability import flush_langfuse, get_langfuse_handler


class ApplianceIdentification(BaseModel):
    name: str = Field(
        ..., description="Short human-readable name for the appliance, e.g. 'Refrigerator'"
    )
    brand: str | None = Field(
        None, description="Manufacturer brand visible on the appliance/label, if identifiable"
    )
    model: str | None = Field(
        None, description="Model number visible on the appliance/label, if identifiable"
    )
    serial_number: str | None = Field(
        None, description="Serial number visible on the appliance/label, if identifiable"
    )


_SYSTEM_PROMPT = (
    "You identify home appliances from photos. Look at the appliance itself and any "
    "visible labels (nameplates, stickers) for brand, model, and serial number. If a "
    "field is not clearly visible or legible, return null for it rather than guessing."
)


def identify_appliance_from_image(image_bytes: bytes, mime_type: str) -> ApplianceIdentification:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    structured_model = get_chat_model().with_structured_output(ApplianceIdentification)
    result = structured_model.invoke(
        [
            ("system", _SYSTEM_PROMPT),
            (
                "human",
                [
                    {"type": "text", "text": "Identify this appliance."},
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
