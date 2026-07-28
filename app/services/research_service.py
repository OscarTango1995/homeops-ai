from typing import Any

from tavily import TavilyClient

from app.config.settings import settings


class TavilySearchClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.tavily_api_key
        self._client: TavilyClient | None = None

    def _get_client(self) -> TavilyClient | None:
        if not self.api_key:
            return None
        if self._client is None:
            self._client = TavilyClient(api_key=self.api_key)
        return self._client

    def search(self, query: str, *, max_results: int = 4, include_domains: list[str] | None = None) -> dict[str, Any]:
        client = self._get_client()
        if not client:
            return {}
        try:
            return client.search(
                query=query,
                max_results=max_results,
                include_domains=include_domains,
                include_answer=True,
                search_depth="advanced",
            )
        except Exception as exc:
            print(f"Tavily search failed: {exc}")
            return {}


class ResearchService:
    def __init__(self, client: TavilySearchClient | None = None):
        self.client = client or TavilySearchClient()

    def _format_section(self, title: str, result: dict[str, Any]) -> str:
        results = result.get("results", [])
        answer = result.get("answer")
        if not answer and not results:
            return ""

        lines = [f"{title}:"]
        if answer:
            lines.append(f"Summary: {answer}")
        for item in results:
            snippet = (item.get("content") or "").strip()
            lines.append(f"- {item.get('title', 'Untitled')}: {snippet} ({item.get('url', '')})")

        return "\n".join(lines)

    def gather(self, *, general_query: str, specific_query: str | None, reddit_query: str) -> str:
        sections = []

        if specific_query:
            sections.append(
                self._format_section(
                    f'Specific Search ("{specific_query}")',
                    self.client.search(specific_query),
                )
            )

        sections.append(
            self._format_section(
                f'General Search ("{general_query}")',
                self.client.search(general_query),
            )
        )

        sections.append(
            self._format_section(
                f'Reddit Discussions ("{reddit_query}")',
                self.client.search(reddit_query, include_domains=["reddit.com"]),
            )
        )

        return "\n\n".join(section for section in sections if section)