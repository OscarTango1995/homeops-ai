from uuid import UUID

from langchain.agents import create_agent
from pydantic import BaseModel, Field

from app.ai.llm import get_chat_model
from app.ai.observability import flush_langfuse, get_langfuse_handler
from app.ai.tools.rag_tool import make_rag_tool
from app.ai.tools.web_search_tool import get_web_search_tool


class ResearchFindings(BaseModel):
    evidence: list[str] = Field(
        ..., description="Key facts/excerpts gathered from research relevant to diagnosing the symptom"
    )
    sources: list[str] = Field(
        ..., description="Where each piece of evidence came from, e.g. 'appliance manual' or a URL"
    )


_SYSTEM_PROMPT = (
    "You research home appliance problems. You have two tools: one searches the "
    "appliance's own uploaded manual/receipt content, the other searches the web. "
    "Use the manual tool first when relevant info might be in the manual (e.g. "
    "troubleshooting steps, specs, error codes). Use web search for general repair "
    "guidance not specific to this appliance's own documents, or if the manual tool "
    "returns nothing useful. Gather concrete, relevant evidence -- don't pad with "
    "generic statements."
)


def run_research(
    appliance_context: str, symptom: str, user_id: UUID, appliance_id: UUID
) -> ResearchFindings:
    tools = [make_rag_tool(user_id, appliance_id), get_web_search_tool()]
    agent = create_agent(
        model=get_chat_model(),
        tools=tools,
        system_prompt=_SYSTEM_PROMPT,
        response_format=ResearchFindings,
    )
    result = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": f"Appliance: {appliance_context}\n\nSymptom: {symptom}"}
            ]
        },
        config={"callbacks": [get_langfuse_handler()]},
    )
    flush_langfuse()
    return result["structured_response"]
