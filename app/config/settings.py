from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    jwt_secret_key: str

    openai_api_key: str

    openai_model: str = "gpt-5.4-mini"
    upload_dir: str = "uploads"
    pinecone_api_key: str = ""
    pinecone_index_name: str = ""
    tavily_api_key: str = ""

    inngest_event_key: str = ""
    inngest_signing_key: str = ""
    inngest_event_api_base_url: str = "https://inn.gs/"
    inngest_api_base_url: str | None = None
    inngest_env: str | None = None
    inngest_dev: bool = False

    resend_api_key: str = ""
    resend_from_email: str = "reminders@homeops.ai"

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = Field(
        default="https://cloud.langfuse.com",
        validation_alias=AliasChoices("langfuse_host", "LANGFUSE_HOST", "LANGFUSE_BASE_URL"),
    )

    app_name: str = "HomeOps AI"
    app_version: str = "0.1.0"

    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()
