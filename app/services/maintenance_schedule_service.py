from datetime import datetime, timedelta
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.shared.llm import llm
from app.models.appliance import Appliance
from app.models.maintenance_record import MaintenanceRecord
from app.services.research_service import TavilySearchClient

MAX_MANUAL_TEXT_CHARS = 12000

RESEARCH_FALLBACK_NOTE = "General guidance from web/community sources — not tailored to your exact model."

MAINTENANCE_EXTRACTOR_PROMPT = """
You are analyzing text describing an appliance's maintenance needs — its
manual, general web research, or informal community discussions (e.g.
Reddit threads) about that type of appliance — to find its RECURRING
maintenance schedule.

Extract only tasks the text explicitly describes as happening on a
repeating interval, e.g. "replace the filter every 3 months", "schedule
professional service annually", "clean the condenser coils every 6 months",
or a Reddit comment like "I replace mine every 3 months and it works great".

Do NOT include:
- One-time installation or setup steps
- Troubleshooting or safety instructions
- Tasks with no clearly stated interval or frequency
- Anecdotes, complaints, or opinions with no actual interval mentioned

For each task, convert the stated interval into a whole number of days (e.g.
"every 3 months" -> 90, "annually" / "once a year" -> 365, "every 2 weeks" ->
14, "monthly" -> 30). If a task doesn't have a clear interval, leave it out
entirely — never guess one.

The text may come from several different sources describing the same
appliance type (e.g. multiple web search results), so the same underlying
task can appear more than once with slightly different wording or intervals
(e.g. "clean condenser coils every 6 months" and "clean refrigerator coils
twice a year" are the same task). Merge these into ONE task instead of
listing near-duplicates — pick the most commonly cited interval, or the most
specific one if sources disagree.

Return only structured data.
"""


class MaintenanceTaskExtraction(BaseModel):
    maintenance_type: str = Field(
        ..., description="Short name of the recurring maintenance task, e.g. 'Replace air filter'"
    )
    interval_days: int = Field(
        ..., description="How often this task repeats, in days, converted from the manual's stated interval"
    )
    description: str | None = Field(
        default=None, description="Brief detail about the task, if the manual gives one"
    )


class MaintenanceScheduleExtraction(BaseModel):
    tasks: list[MaintenanceTaskExtraction] = Field(default_factory=list)


class MaintenanceScheduleExtractor:
    def __init__(self):
        self.llm = llm.with_structured_output(MaintenanceScheduleExtraction)

    def extract(self, manual_text: str) -> MaintenanceScheduleExtraction:
        truncated = manual_text[:MAX_MANUAL_TEXT_CHARS]
        return self.llm.invoke(
            [
                SystemMessage(content=MAINTENANCE_EXTRACTOR_PROMPT),
                HumanMessage(content=f"Manual text:\n{truncated}"),
            ]
        )


class MaintenanceScheduleService:
    """
    Reads a freshly-ingested manual's text, extracts any recurring
    maintenance schedule it describes, and silently creates the first
    upcoming MaintenanceRecord for each task found (skipping tasks that
    already have a record, so re-ingestion doesn't duplicate them).

    If the manual doesn't describe a schedule at all (e.g. it's thin on
    maintenance detail, or extraction turns up nothing), falls back to a web
    search — both a general query and a Reddit-specific one — for
    maintenance guidance for that appliance TYPE only, deliberately excluding
    brand/model, since this is generic guidance, not something claimed to be
    specific to the user's exact unit.
    """

    def __init__(
        self,
        db: Session,
        extractor: MaintenanceScheduleExtractor | None = None,
        search_client: TavilySearchClient | None = None,
    ):
        self.db = db
        self.extractor = extractor or MaintenanceScheduleExtractor()
        self.search_client = search_client or TavilySearchClient()

    def extract_and_create(self, *, appliance_id: str, manual_text: str) -> int:
        appliance = self.db.query(Appliance).filter(Appliance.id == appliance_id).first()
        if appliance is None:
            return 0

        extraction = self.extractor.extract(manual_text) if manual_text.strip() else MaintenanceScheduleExtraction()

        used_research_fallback = False
        if not extraction.tasks:
            research_text = self._search_general_maintenance(appliance)
            if research_text:
                extraction = self.extractor.extract(research_text)
                used_research_fallback = True

        if not extraction.tasks:
            return 0

        baseline = appliance.installation_date or appliance.purchase_date or datetime.utcnow()

        existing_types = {
            (record.maintenance_type or "").casefold()
            for record in self.db.query(MaintenanceRecord)
            .filter(MaintenanceRecord.appliance_id == appliance.id)
            .all()
        }

        created = 0
        for task in extraction.tasks:
            if not task.maintenance_type or task.interval_days <= 0:
                continue
            if task.maintenance_type.casefold() in existing_types:
                continue

            description = task.description
            if used_research_fallback:
                description = f"{description} {RESEARCH_FALLBACK_NOTE}".strip() if description else RESEARCH_FALLBACK_NOTE

            self.db.add(
                MaintenanceRecord(
                    appliance_id=appliance.id,
                    maintenance_type=task.maintenance_type,
                    description=description,
                    next_due_date=baseline + timedelta(days=task.interval_days),
                    interval_days=task.interval_days,
                )
            )
            existing_types.add(task.maintenance_type.casefold())
            created += 1

        if created:
            self.db.commit()

        return created

    def _search_general_maintenance(self, appliance: Appliance) -> str:
        appliance_type = appliance.appliance_type or appliance.name
        if not appliance_type:
            return ""

        general_query = f"general recommended maintenance schedule for a {appliance_type}"
        reddit_query = f"{appliance_type} maintenance schedule how often"

        sections = [
            self._format_search_results(general_query),
            self._format_search_results(reddit_query, include_domains=["reddit.com"]),
        ]

        return "\n\n".join(section for section in sections if section)

    def _format_search_results(self, query: str, include_domains: list[str] | None = None) -> str:
        result: dict[str, Any] = self.search_client.search(
            query, max_results=5, include_domains=include_domains
        )

        parts = []
        answer = result.get("answer")
        if answer:
            parts.append(answer)
        for item in result.get("results", []):
            content = (item.get("content") or "").strip()
            if content:
                parts.append(content)

        return "\n\n".join(parts)
