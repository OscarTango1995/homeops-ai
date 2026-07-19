from langchain_core.messages import HumanMessage, SystemMessage

from app.ai.shared.llm import llm
from app.ai.supervisor.model import SupervisorDecision
from app.ai.supervisor.prompt import SUPERVISOR_PROMPT


class SupervisorService:

    def __init__(self):
        self.llm = llm.with_structured_output(
            SupervisorDecision
        )

    def plan(self, user_message: str) -> SupervisorDecision:

        response = self.llm.invoke(
            [
                SystemMessage(content=SUPERVISOR_PROMPT),
                HumanMessage(content=user_message),
            ]
        )

        return response