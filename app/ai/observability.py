from langfuse import Langfuse
from langfuse.langchain import CallbackHandler

from app.config.settings import settings

# Constructed once at import time. This app's Settings never touches os.environ
# (pydantic-settings reads .env into the Settings object only), so Langfuse's own
# env auto-detection (LANGFUSE_PUBLIC_KEY / LANGFUSE_HOST) would find nothing --
# credentials must be passed explicitly.
_client = Langfuse(
    public_key=settings.langfuse_public_key,
    secret_key=settings.langfuse_secret_key,
    base_url=settings.langfuse_base_url,
)


def get_langfuse_handler() -> CallbackHandler:
    return CallbackHandler(public_key=settings.langfuse_public_key)


def flush_langfuse() -> None:
    _client.flush()
