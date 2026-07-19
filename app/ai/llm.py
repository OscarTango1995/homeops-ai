from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from app.config.settings import settings

llm = ChatOpenAI(
    api_key=settings.openai_api_key,
    model=settings.openai_model,
    temperature=0,
)