from sqlalchemy.orm import Session
from langgraph.graph import StateGraph, START, END

from app.ai.state import HomeOpsState
from app.ai.supervisor.node import SupervisorNode
from app.ai.responder.node import responder_node
from app.ai.appliance.node import ApplianceNode
from app.ai.asset.node import AssetCreationNode
from app.ai.maintenance.node import MaintenanceNode
from app.ai.manual.node import manual_node
from app.ai.reminder.node import ReminderNode
from app.ai.research.node import research_node
from app.ai.shared.types import Agent


def route_after_supervisor(state: HomeOpsState):
    """
    Decide which node should execute after the supervisor.
    """

    selected_agents = state.get("selected_agents", [])

    if Agent.ASSET in selected_agents:
        return "asset"
    if Agent.REMINDER in selected_agents:
        return "reminder"
    if Agent.APPLIANCE in selected_agents:
        return "appliance"
    if Agent.MAINTENANCE in selected_agents:
        return "maintenance"
    if Agent.MANUAL in selected_agents:
        return "manual"
    if Agent.RESEARCH in selected_agents:
        return "research"

    return "responder"


def route_after_appliance(state: HomeOpsState):
    selected_agents = state.get("selected_agents", [])

    # More than one appliance could be what the user means (e.g. an "AC" in
    # each of two homes). Ask which one before running manual search or
    # diagnostic research on a guess — using the wrong appliance's brand/model
    # would produce a confidently wrong answer instead of a clarifying question.
    if len(state.get("appliances", [])) > 1:
        return "responder"

    if Agent.MAINTENANCE in selected_agents:
        return "maintenance"
    if Agent.MANUAL in selected_agents:
        return "manual"
    if Agent.RESEARCH in selected_agents:
        return "research"

    return "responder"


def route_after_maintenance(state: HomeOpsState):
    selected_agents = state.get("selected_agents", [])

    if Agent.MANUAL in selected_agents:
        return "manual"
    if Agent.RESEARCH in selected_agents:
        return "research"

    return "responder"


def route_after_manual(state: HomeOpsState):
    """
    Research only runs as a fallback: the manual actually ran and came up
    empty, so there's nothing else to answer the question from.
    """

    selected_agents = state.get("selected_agents", [])

    if Agent.RESEARCH in selected_agents and not state.get("manual_context"):
        return "research"

    return "responder"


class HomeOpsGraph:
    def __init__(self, db: Session):
        self.builder = StateGraph(HomeOpsState)

        # Create nodes
        self.supervisor = SupervisorNode()
        self.appliance = ApplianceNode(db)
        self.asset = AssetCreationNode(db)
        self.reminder = ReminderNode(db)
        self.maintenance = MaintenanceNode(db)
        self.manual = manual_node
        self.research = research_node

        # Register nodes
        self.builder.add_node(
            "supervisor",
            self.supervisor,
        )

        self.builder.add_node(
            "appliance",
            self.appliance,
        )

        self.builder.add_node(
            "asset",
            self.asset,
        )

        self.builder.add_node(
            "reminder",
            self.reminder,
        )

        self.builder.add_node(
            "maintenance",
            self.maintenance,
        )

        self.builder.add_node(
            "manual",
            self.manual,
        )

        self.builder.add_node(
            "research",
            self.research,
        )

        self.builder.add_node(
            "responder",
            responder_node,
        )

        # Graph structure
        self.builder.add_edge(
            START,
            "supervisor",
        )

        self.builder.add_conditional_edges(
            "supervisor",
            route_after_supervisor,
        )

        self.builder.add_conditional_edges(
            "appliance",
            route_after_appliance,
        )

        self.builder.add_conditional_edges(
            "maintenance",
            route_after_maintenance,
        )

        self.builder.add_conditional_edges(
            "manual",
            route_after_manual,
        )

        self.builder.add_edge(
            "research",
            "responder",
        )

        self.builder.add_edge(
            "asset",
            "responder",
        )

        self.builder.add_edge(
            "reminder",
            "responder",
        )

        self.builder.add_edge(
            "responder",
            END,
        )

    def compile(self):
        return self.builder.compile()


def create_graph(db: Session):
    """
    Factory function used by the API.
    """

    return HomeOpsGraph(db).compile()