from contextlib import nullcontext
from typing import Any

from langfuse import propagate_attributes

from app.ai.shared.langfuse import langfuse


def observe_step(name: str, *, as_type: str = "span", metadata: dict[str, Any] | None = None, input_data: dict[str, Any] | None = None):
    """Create a Langfuse observation context for a step if tracing is enabled."""
    if langfuse is None:
        return nullcontext(None)

    return langfuse.start_as_current_observation(
        name=name,
        as_type=as_type,
        metadata=metadata or {},
        input=input_data or {},
    )


def observe_session(*, session_id: str, user_id: str):
    """Group every observation created within this context under one Langfuse session (thread)."""
    if langfuse is None:
        return nullcontext(None)

    return propagate_attributes(session_id=session_id, user_id=user_id)
