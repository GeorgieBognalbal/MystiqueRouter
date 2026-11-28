from src.config import get_api_key


_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = get_api_key("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not set")
        from groq import Groq

        _client = Groq(api_key=api_key)
    return _client


def ask(messages):
    response = _get_client().chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
    )
    return response.choices[0].message.content


def requestClassifier(prompt):
    response = _get_client().chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify the request as exactly one of: writing, coding, chat, "
                    "analysis, modifying, formatting. Return only that word."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content.strip().lower()
