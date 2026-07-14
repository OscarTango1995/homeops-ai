from typing import Literal

from pydantic import BaseModel, Field

from app.ai.llm import get_chat_model
from app.ai.observability import flush_langfuse, get_langfuse_handler


class TriageResult(BaseModel):
    urgency: Literal["low", "medium", "high", "emergency"]
    issue_category: str = Field(
        ..., description="Short category label, e.g. 'not cooling', 'leaking water', 'unusual noise'"
    )
    needs_research: bool = Field(
        ...,
        description=(
            "True if diagnosing this requires checking the appliance's manual or "
            "searching for repair guidance; False if it's a common issue answerable "
            "from general knowledge alone"
        ),
    )
    reasoning: str = Field(..., description="One sentence explaining the triage decision")


_SYSTEM_PROMPT = (
    "You triage home appliance problem reports. Given an appliance and a described "
    "symptom, classify urgency and decide whether deeper research (checking the "
    "appliance's manual or searching for repair guidance) is warranted before giving "
    "advice, or whether this is a simple/common issue you can address directly. Set "
    "urgency to 'emergency' only for safety hazards (gas smell, sparking, fire risk, "
    "flooding risk) needing immediate action."
)


def run_triage(appliance_context: str, symptom: str) -> TriageResult:
    prompt = f"Appliance: {appliance_context}\n\nReported symptom: {symptom}"
    structured_model = get_chat_model().with_structured_output(TriageResult)
    result = structured_model.invoke(
        [("system", _SYSTEM_PROMPT), ("human", prompt)],
        config={"callbacks": [get_langfuse_handler()]},
    )
    flush_langfuse()
    return result
