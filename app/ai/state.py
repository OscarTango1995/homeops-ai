from typing import Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from app.ai.appliance.models import ApplianceLookup
from app.models.appliance import Appliance
from app.ai.shared.types import Agent, Intent
from uuid import UUID

class HomeOpsState(TypedDict):
    """
    Shared state passed between every LangGraph node.
    """

    # Conversation history
    messages: Annotated[list[AnyMessage], add_messages]

    # Logged-in user
    user_id: UUID

    # Supervisor
    intent: Intent
    selected_agents: list[Agent]

    # Appliance Agent
    lookup: ApplianceLookup | None
    appliances: list[Appliance]

    # Final response
    response: str | None