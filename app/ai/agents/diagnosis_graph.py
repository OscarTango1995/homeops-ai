from typing import TypedDict
from uuid import UUID

from langgraph.graph import END, START, StateGraph

from app.ai.agents.research_agent import ResearchFindings, run_research
from app.ai.agents.synthesis_agent import DiagnosisResult, run_synthesis
from app.ai.agents.triage_agent import TriageResult, run_triage


class DiagnosisState(TypedDict):
    appliance_context: str
    symptom: str
    user_id: UUID
    appliance_id: UUID
    triage: TriageResult | None
    research: ResearchFindings | None
    diagnosis: DiagnosisResult | None


def _triage_node(state: DiagnosisState) -> dict:
    return {"triage": run_triage(state["appliance_context"], state["symptom"])}


def _research_node(state: DiagnosisState) -> dict:
    research = run_research(
        state["appliance_context"], state["symptom"], state["user_id"], state["appliance_id"]
    )
    return {"research": research}


def _synthesis_node(state: DiagnosisState) -> dict:
    research = state.get("research")
    diagnosis = run_synthesis(
        state["appliance_context"],
        state["symptom"],
        state["triage"],
        research.evidence if research else None,
    )
    return {"diagnosis": diagnosis}


def _route_after_triage(state: DiagnosisState) -> str:
    return "research" if state["triage"].needs_research else "synthesis"


def build_diagnosis_graph():
    graph = StateGraph(DiagnosisState)
    graph.add_node("triage", _triage_node)
    graph.add_node("research", _research_node)
    graph.add_node("synthesis", _synthesis_node)

    graph.add_edge(START, "triage")
    graph.add_conditional_edges(
        "triage", _route_after_triage, {"research": "research", "synthesis": "synthesis"}
    )
    graph.add_edge("research", "synthesis")
    graph.add_edge("synthesis", END)

    return graph.compile()


def run_diagnosis(
    appliance_context: str, symptom: str, user_id: UUID, appliance_id: UUID
) -> DiagnosisResult:
    graph = build_diagnosis_graph()
    result = graph.invoke(
        {
            "appliance_context": appliance_context,
            "symptom": symptom,
            "user_id": user_id,
            "appliance_id": appliance_id,
            "triage": None,
            "research": None,
            "diagnosis": None,
        }
    )
    return result["diagnosis"]
