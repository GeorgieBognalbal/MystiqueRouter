import src.Providers.openai_client as openai
import src.Providers.gemini_client as gemini
import src.Providers.groq_client as groq
import src.Providers.openrouter_client as openrouter

from src.Memory import Formatter as formatter


PROVIDERS = {
    "chat": [("Groq", groq.ask), ("OpenAI", openai.ask), ("OpenRouter", openrouter.ask)],
    "coding": [("OpenRouter", openrouter.ask), ("Gemini", gemini.ask), ("Groq", groq.ask)],
    "analysis": [("Gemini", gemini.ask), ("OpenRouter", openrouter.ask), ("OpenAI", openai.ask)],
    "writing": [("Gemini", gemini.ask), ("Groq", groq.ask), ("OpenAI", openai.ask)],
    "modifying": [("OpenRouter", openrouter.ask), ("Gemini", gemini.ask), ("OpenAI", openai.ask)],
    "formatting": [("Groq", groq.ask), ("Gemini", gemini.ask), ("OpenAI", openai.ask)],
}


def ask(messages):
    if not messages:
        return "No messages available."

    latest_prompt = messages[-1].get("content", "")
    try:
        category = groq.requestClassifier(latest_prompt).strip().lower()
    except Exception as error:
        print(f"Request classification failed; using chat routing: {error}")
        category = "chat"

    if category not in PROVIDERS:
        print(f"Unknown category: {category}; using chat routing.")
        category = "chat"

    formatted_messages = formatter.formatMessages(messages)
    failures = []

    for name, provider in PROVIDERS[category]:
        try:
            print(f" | {name} ❯ {category}")
            response = provider(formatted_messages)
            if response:
                return response
            failures.append(f"{name} returned an empty response")
        except Exception as error:
            failures.append(f"{name}: {error}")
            print(f"{name} failed: {error}. Trying the next provider...")

    return "No AI providers are available. " + "; ".join(failures)
