from app.services.manual_knowledge_service import ManualKnowledgeService


class ManualSearchTool:
    def __init__(self, knowledge_service: ManualKnowledgeService | None = None):
        self.knowledge_service = knowledge_service or ManualKnowledgeService()

    def search(self, *, query: str, appliance_id: str | None = None, top_k: int = 4) -> str:
        return self.knowledge_service.retrieve_context(
            query=query,
            appliance_id=appliance_id,
            top_k=top_k,
        )
