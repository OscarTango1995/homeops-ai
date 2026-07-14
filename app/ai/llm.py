from langchain_openai import ChatOpenAI

from app.config.settings import settings


def get_chat_model(**kwargs) -> ChatOpenAI:
    return ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key, **kwargs)
