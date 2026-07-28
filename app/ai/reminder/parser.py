from datetime import date

from langchain_core.messages import HumanMessage, SystemMessage

from app.ai.reminder.models import ReminderRequest
from app.ai.reminder.prompt import REMINDER_EXTRACTOR_PROMPT
from app.ai.shared.llm import llm


class ReminderParser:
    def __init__(self):
        self.llm = llm.with_structured_output(ReminderRequest)

    def extract(self, message: str, history: str = "", *, today: date | None = None) -> ReminderRequest:
        resolved_today = today or date.today()

        content = f"Today's date:\n{resolved_today.isoformat()}\n\n"
        if history:
            content += f"Conversation history:\n{history}\n\n"
        content += f"Latest message:\n{message}"

        return self.llm.invoke(
            [
                SystemMessage(content=REMINDER_EXTRACTOR_PROMPT),
                HumanMessage(content=content),
            ]
        )
