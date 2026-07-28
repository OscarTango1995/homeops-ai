from langchain_core.messages import HumanMessage, SystemMessage

from app.ai.research.models import ResearchPlan
from app.ai.research.prompt import RESEARCH_QUERY_PROMPT
from app.ai.shared.llm import llm


class ResearchQueryPlanner:
    def __init__(self):
        self.llm = llm.with_structured_output(ResearchPlan)

    def plan(self, message: str, history: str = "") -> ResearchPlan:
        parts = []
        if history:
            parts.append(f"Conversation history:\n{history}")
        parts.append(f"Latest message:\n{message}")

        return self.llm.invoke(
            [
                SystemMessage(content=RESEARCH_QUERY_PROMPT),
                HumanMessage(content="\n\n".join(parts)),
            ]
        )