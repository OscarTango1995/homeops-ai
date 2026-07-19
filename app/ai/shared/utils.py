from collections.abc import Sequence

from langchain_core.messages import AnyMessage


def get_last_user_message(messages: Sequence[AnyMessage]) -> str:
    """
    Returns the latest user message as plain text.
    """

    if not messages:
        raise ValueError("No messages found.")

    message = messages[-1]

    if not isinstance(message.content, str):
        raise ValueError("Only text messages are currently supported.")

    return message.content