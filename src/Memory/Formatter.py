MAX_CONTEXT_MESSAGES = 20


def formatMessages(messages, max_messages=MAX_CONTEXT_MESSAGES):
    """Return recent chat turns in the role/content shape provider APIs expect."""
    formatted = []

    for message in messages[-max_messages:]:
        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content")
        if role in {"user", "assistant"} and isinstance(content, str):
            formatted.append({"role": role, "content": content})

    return formatted
