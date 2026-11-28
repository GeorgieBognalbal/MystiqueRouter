from src.config import get_api_key


_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = get_api_key("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")
        from openai import OpenAI

        _client = OpenAI(api_key=api_key)
    return _client


def ask(messages):
    response = _get_client().responses.create(
        model="gpt-5.5",
        instructions="Think clearly and respond only with the best answer.",
        input=messages,
    )
    return response.output_text
