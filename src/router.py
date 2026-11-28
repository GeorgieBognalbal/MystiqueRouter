from time import monotonic

import src.Providers.openai_client as openai
import src.Providers.gemini_client as gemini
import src.Providers.groq_client as groq
import src.Providers.openrouter_client as openrouter

from src.Memory import Formatter as formatter


PROVIDER_COOLDOWN_SECONDS = 5 * 60
_unavailable_until = {}


PROVIDERS = {
    "chat": [("Groq", groq.ask), ("OpenAI", openai.ask), ("OpenRouter", openrouter.ask)],
    "coding": [("OpenRouter", openrouter.ask), ("Gemini", gemini.ask), ("Groq", groq.ask)],
    "analysis": [("Gemini", gemini.ask), ("OpenRouter", openrouter.ask), ("OpenAI", openai.ask)],
    "writing": [("Gemini", gemini.ask), ("Groq", groq.ask), ("OpenAI", openai.ask)],
    "modifying": [("OpenRouter", openrouter.ask), ("Gemini", gemini.ask), ("OpenAI", openai.ask)],
    "formatting": [("Groq", groq.ask), ("Gemini", gemini.ask), ("OpenAI", openai.ask)],
}


def _cooldown_remaining(provider_name):
    retry_at = _unavailable_until.get(provider_name)
    if retry_at is None:
        return 0

    remaining = retry_at - monotonic()
    if remaining <= 0:
        _unavailable_until.pop(provider_name, None)
        return 0
    return max(1, round(remaining))


def _mark_unavailable(provider_name):
    _unavailable_until[provider_name] = monotonic() + PROVIDER_COOLDOWN_SECONDS


def ask(messages):
    if not messages:
        return "No messages available."

    failures = []
    latest_prompt = messages[-1].get("content", "")

    classifier_cooldown = _cooldown_remaining("Groq")
    if classifier_cooldown:
        category = "chat"
    else:
        try:
            category = groq.requestClassifier(latest_prompt).strip().lower()
        except Exception as error:
            _mark_unavailable("Groq")
            failures.append(f"Groq classifier: {error}")
            category = "chat"

    if category not in PROVIDERS:
        category = "chat"

    formatted_messages = formatter.formatMessages(messages)

    for name, provider in PROVIDERS[category]:
        cooldown = _cooldown_remaining(name)
        if cooldown:
            continue

        try:
            response = provider(formatted_messages)
            if response:
                _unavailable_until.pop(name, None)
                return response
            error = "provider returned an empty response"
            _mark_unavailable(name)
            failures.append(f"{name}: {error}")
        except Exception as error:
            _mark_unavailable(name)
            failures.append(f"{name}: {error}")

    if failures:
        return "No AI providers are available right now. " + "; ".join(failures)
    return "All AI providers are temporarily unavailable. Mystique will retry automatically."
