from src.config import get_api_key


_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = get_api_key("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        from google import genai

        _client = genai.Client(api_key=api_key)
    return _client


def ask(messages):
    from google.genai import types

    contents = [
        types.Content(
            role="model" if message["role"] == "assistant" else "user",
            parts=[types.Part(text=message["content"])],
        )
        for message in messages
    ]
    response = _get_client().models.generate_content(
        model="gemini-3.6-flash",
        contents=contents,
    )
    return response.text
