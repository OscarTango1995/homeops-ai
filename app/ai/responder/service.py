from langchain_core.messages import HumanMessage, SystemMessage

from app.ai.responder.prompt import RESPONDER_PROMPT
from app.ai.shared.llm import llm
from app.ai.state import HomeOpsState


class ResponderService:
    def __init__(self):
        self.llm = llm

    def _build_context(self, state: HomeOpsState) -> str:
        context = []

        # User message
        if state["messages"]:
            context.append(
                f"User Message:\n{state['messages'][-1].content}"
            )

        # Intent
        if state.get("intent"):
            context.append(
                f"Intent:\n{state['intent']}"
            )

        # Appliances
        appliances = state.get("appliances", [])

        if appliances:
            appliance_text = []

            for appliance in appliances:
                appliance_text.append(
                    f"""
Name: {appliance.name}
Brand: {appliance.brand}
Model: {appliance.model}
Type: {appliance.appliance_type}
Room ID: {appliance.room_id}
""".strip()
                )

            context.append(
                "Matching Appliances:\n\n" +
                "\n\n".join(appliance_text)
            )
        else:
            context.append("Matching Appliances:\nNone")

        return "\n\n".join(context)

    def respond(self, state: HomeOpsState) -> str:
        context = self._build_context(state)

        response = self.llm.invoke(
            [
                SystemMessage(content=RESPONDER_PROMPT),
                HumanMessage(content=context),
            ]
        )

        return response.content