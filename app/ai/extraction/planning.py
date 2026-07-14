from datetime import date

from pydantic import BaseModel, Field

from app.ai.llm import get_chat_model
from app.ai.observability import flush_langfuse, get_langfuse_handler


class MaintenanceTaskSuggestion(BaseModel):
    maintenance_type: str = Field(
        ..., description="Short name of the task, e.g. 'Filter replacement'"
    )
    description: str = Field(
        ..., description="What this task involves and why it matters for this appliance"
    )
    interval_days: int = Field(
        ..., description="Recommended interval between occurrences, in days"
    )
    next_due_date: str = Field(
        ..., description="ISO 8601 date (YYYY-MM-DD) for when this task is next due"
    )


class MaintenancePlan(BaseModel):
    tasks: list[MaintenanceTaskSuggestion]


_SYSTEM_PROMPT = (
    "You are a home appliance maintenance expert. Given details about a specific "
    "appliance, generate a realistic, practical maintenance schedule: the recurring "
    "tasks a homeowner should perform, how often, and when the next one is due. "
    "Base intervals on manufacturer-typical guidance for this type of appliance. "
    "Return 3 to 6 tasks, ordered by next_due_date."
)


def generate_maintenance_plan(
    name: str,
    brand: str | None,
    model: str | None,
    installation_date: str | None,
    notes: str | None,
) -> MaintenancePlan:
    prompt = (
        f"Appliance: {name}\n"
        f"Brand: {brand or 'unknown'}\n"
        f"Model: {model or 'unknown'}\n"
        f"Installation date: {installation_date or 'unknown'}\n"
        f"Notes: {notes or 'none'}\n"
        f"Today's date: {date.today().isoformat()}\n\n"
        "Generate the maintenance plan."
    )
    structured_model = get_chat_model().with_structured_output(MaintenancePlan)
    result = structured_model.invoke(
        [("system", _SYSTEM_PROMPT), ("human", prompt)],
        config={"callbacks": [get_langfuse_handler()]},
    )
    flush_langfuse()
    return result
