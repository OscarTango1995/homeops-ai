from langchain_core.messages import HumanMessage, SystemMessage

from app.ai.maintenance.models import MaintenanceRequest
from app.ai.maintenance.prompt import MAINTENANCE_EXTRACTOR_PROMPT
from app.ai.shared.llm import llm


class MaintenanceParser:
    def __init__(self):
        self.llm = llm.with_structured_output(MaintenanceRequest)

    def extract(self, message: str, history: str = "") -> MaintenanceRequest:
        content = message
        if history:
            content = f"Conversation history:\n{history}\n\nLatest message:\n{message}"

        return self.llm.invoke(
            [
                SystemMessage(content=MAINTENANCE_EXTRACTOR_PROMPT),
                HumanMessage(content=content),
            ]
        )
