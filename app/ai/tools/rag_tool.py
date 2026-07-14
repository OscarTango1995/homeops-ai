from uuid import UUID

from langchain_core.tools import BaseTool, tool

from app.ai.vector_store import PineconeVectorRepository


def make_rag_tool(user_id: UUID, appliance_id: UUID) -> BaseTool:
    @tool
    def retrieve_manual_context(query: str) -> str:
        """Search this appliance's uploaded manual/receipt content for information
        relevant to the query. Use this to check what the manual says before
        falling back to general knowledge or a web search."""
        repo = PineconeVectorRepository()
        chunks = repo.query(query, user_id=user_id, appliance_id=appliance_id, top_k=3)
        if not chunks:
            return "No relevant information found in the appliance's uploaded documents."
        return "\n\n---\n\n".join(chunks)

    return retrieve_manual_context
