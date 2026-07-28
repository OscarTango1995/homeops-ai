from pydantic import BaseModel, Field


class ResearchPlan(BaseModel):
    """
    The user's problem, resolved from conversation context. Appliance facts
    (brand/model/type) are never authored here — they come from the real
    appliance record and are spliced into queries separately in code, so the
    model has no opportunity to invent them.
    """

    problem_phrase: str = Field(
        description="A concise, self-contained description of the user's problem or question, with pronouns and implicit references from the conversation resolved. Describe only the symptom/question — do not include any appliance brand or model number, even if you happen to know one."
    )