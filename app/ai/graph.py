from sqlalchemy.orm import Session
from langgraph.graph import StateGraph, START, END

from app.ai.state import HomeOpsState
from app.ai.supervisor.node import SupervisorNode
from app.ai.responder.node import responder_node
from app.ai.appliance.node import ApplianceNode
from app.ai.shared.models import Agent


def route_after_supervisor(state: HomeOpsState):
    """
    Decide which node should execute after the supervisor.
    """

    selected_agents = state.get("selected_agents", [])

    if Agent.APPLIANCE in selected_agents:
        return "appliance"

    return END


class HomeOpsGraph:
    def __init__(self, db: Session):
        self.builder = StateGraph(HomeOpsState)

        # Create nodes
        self.supervisor = SupervisorNode()
        self.appliance = ApplianceNode(db)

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

         # Appliance -> Responder
        self.builder.add_edge(
            "appliance",
            "responder",
        )


        self.builder.add_edge(
            "appliance",
            END,
        )

    def compile(self):
        return self.builder.compile()


def create_graph(db: Session):
    """
    Factory function used by the API.
    """

    return HomeOpsGraph(db).compile()