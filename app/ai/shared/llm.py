from langchain_openai import ChatOpenAI

from app.config.settings import settings

llm = ChatOpenAI(
    model=settings.openai_model,
    api_key=settings.openai_api_key,
    temperature=0,
)