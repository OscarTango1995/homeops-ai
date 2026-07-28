from app.services.research_service import ResearchService


class ResearchTool:
    def __init__(self, service: ResearchService | None = None):
        self.service = service or ResearchService()

    def search(self, *, general_query: str, specific_query: str | None, reddit_query: str) -> str:
        return self.service.gather(
            general_query=general_query,
            specific_query=specific_query,
            reddit_query=reddit_query,
        )