from langchain_tavily import TavilySearch
from langchain_tavily.tavily_search import TavilySearchAPIWrapper

from app.config.settings import settings


def get_web_search_tool() -> TavilySearch:
    return TavilySearch(
        max_results=5,
        topic="general",
        api_wrapper=TavilySearchAPIWrapper(tavily_api_key=settings.tavily_api_key),
    )
