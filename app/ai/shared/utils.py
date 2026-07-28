from collections.abc import Sequence

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage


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


def format_conversation_history(messages: Sequence[AnyMessage], max_turns: int = 10) -> str:
    """
    Formats prior conversation turns (everything before the latest message) as
    plain text, so nodes can resolve references like "it" or "that" back to
    something mentioned earlier in the conversation.
    """

    prior_messages = messages[:-1][-(max_turns * 2):]

    lines = []
    for message in prior_messages:
        if isinstance(message, AIMessage):
            speaker = "Assistant"
        elif isinstance(message, HumanMessage):
            speaker = "User"
        else:
            continue
        lines.append(f"{speaker}: {message.content}")

    return "\n".join(lines)