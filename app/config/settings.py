from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    jwt_secret_key: str
    openai_api_key: str
    pinecone_api_key: str
    langfuse_public_key: str
    langfuse_secret_key: str
    tavily_api_key: str

    app_name: str = "HomeOps AI"
    app_version: str = "0.1.0"

    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    openai_model: str = "gpt-5.4-mini"
    pinecone_index_name: str = "homeops-manuals"
    langfuse_base_url: str = "https://us.cloud.langfuse.com"
    inngest_event_key: str | None = None
    inngest_signing_key: str | None = None

    upload_dir: str = "uploads"
    max_image_upload_mb: int = 10
    max_document_upload_mb: int = 20

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()
