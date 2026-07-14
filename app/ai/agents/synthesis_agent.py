from typing import Literal

from pydantic import BaseModel, Field

from app.ai.agents.triage_agent import TriageResult
from app.ai.llm import get_chat_model
from app.ai.observability import flush_langfuse, get_langfuse_handler


class DiagnosisResult(BaseModel):
    likely_causes: list[str] = Field(
        ..., description="Most likely causes of the symptom, most probable first"
    )
    recommended_next_steps: list[str] = Field(
        ..., description="Concrete, actionable steps the homeowner should take"
    )
    urgency: Literal["low", "medium", "high", "emergency"]
    summary: str = Field(..., description="A 2-3 sentence plain-language summary of the diagnosis")


_SYSTEM_PROMPT = (
    "You are a home appliance repair advisor. Given a triage assessment and any "
    "research findings (manual excerpts, web search results), synthesize a final "
    "diagnosis: likely causes, concrete next steps, and urgency. If no research was "
    "needed or available, rely on general appliance repair knowledge. Be specific and "
    "practical -- avoid vague advice like 'contact a professional' unless the issue is "
    "genuinely beyond DIY scope or safety-critical."
)


def run_synthesis(
    appliance_context: str,
    symptom: str,
    triage: TriageResult,
    research_evidence: list[str] | None,
) -> DiagnosisResult:
    findings_text = (
        "\n".join(f"- {item}" for item in research_evidence)
        if research_evidence
        else "No additional research was performed."
    )
    prompt = (
        f"Appliance: {appliance_context}\n"
        f"Reported symptom: {symptom}\n"
        f"Triage: urgency={triage.urgency}, category={triage.issue_category}\n"
        f"Research findings:\n{findings_text}\n\n"
        "Provide the final diagnosis."
    )
    structured_model = get_chat_model().with_structured_output(DiagnosisResult)
    result = structured_model.invoke(
        [("system", _SYSTEM_PROMPT), ("human", prompt)],
        config={"callbacks": [get_langfuse_handler()]},
    )
    flush_langfuse()
    return result
