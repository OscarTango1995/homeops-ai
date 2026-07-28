from typing import Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from app.ai.appliance.models import ApplianceLookup
from app.models.appliance import Appliance
from app.models.home import Home
from app.models.maintenance_record import MaintenanceRecord
from app.models.manual import Manual
from app.models.reminder import Reminder
from app.models.room import Room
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

    # Maintenance Agent (lookup + marking a scheduled task complete)
    maintenance_records: list[MaintenanceRecord] | None
    completed_maintenance_record: MaintenanceRecord | None
    next_maintenance_occurrence: MaintenanceRecord | None
    maintenance_error: str | None

    # Manual Agent
    manual_context: str | None

    # Research Agent
    research_context: str | None

    # Asset Agent (conversational create/list/update/delete + attach-manual flow)
    attachment: dict | None
    created_home: Home | None
    created_room: Room | None
    created_appliance: Appliance | None
    updated_appliance: Appliance | None
    created_manual: Manual | None
    manual_source: str | None
    asset_creation_error: str | None
    home_list: list[Home] | None
    room_list: list[Room] | None
    updated_home: Home | None
    updated_room: Room | None
    deleted_home: Home | None
    deleted_room: Room | None
    deleted_appliance: Appliance | None

    # Reminder Agent (conversational create/list/cancel of reminders)
    created_reminder: Reminder | None
    dismissed_reminder: Reminder | None
    reminder_list: list[Reminder] | None
    reminder_error: str | None

    # Final response
    response: str | None