from src.config import get_api_key


_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = get_api_key("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not set")
        from openrouter import OpenRouter

        _client = OpenRouter(api_key=api_key)
    return _client


def ask(messages):
    response = _get_client().chat.send(
        model="openrouter/free",
        messages=messages,
    )
    return response.choices[0].message.content
