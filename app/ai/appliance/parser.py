from langchain_core.messages import HumanMessage, SystemMessage

from app.ai.appliance.models import ApplianceLookup
from app.ai.appliance.prompt import APPLIANCE_EXTRACTOR_PROMPT
from app.ai.shared.llm import llm


class ApplianceParser:
    def __init__(self):
        self.llm = llm.with_structured_output(
            ApplianceLookup
        )

    def extract(self, message: str) -> ApplianceLookup:
        return self.llm.invoke(
            [
                SystemMessage(
                    content=APPLIANCE_EXTRACTOR_PROMPT
                ),
                HumanMessage(content=message),
            ]
        )