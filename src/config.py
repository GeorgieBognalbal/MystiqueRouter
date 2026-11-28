import json
import os
import tempfile
import warnings
from getpass import getpass
from pathlib import Path

from dotenv import find_dotenv, load_dotenv


PROVIDERS = {
    "GROQ_API_KEY": "Groq",
    "OPENAI_API_KEY": "OpenAI",
    "GEMINI_API_KEY": "Gemini",
    "OPENROUTER_API_KEY": "OpenRouter",
}


def _load_environment():
    project_env = Path(__file__).resolve().parent.parent / ".env"
    if project_env.is_file():
        load_dotenv(project_env)
        return
    discovered_env = find_dotenv(usecwd=True)
    if discovered_env:
        load_dotenv(discovered_env)


def _config_path():
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
        return base / "Mystique" / "config.json"

    base = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    return base / "mystique" / "config.json"


def _load_settings():
    path = _config_path()
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as file:
            settings = json.load(file)
        return settings if isinstance(settings, dict) else {}
    except (OSError, json.JSONDecodeError) as error:
        warnings.warn(f"Could not read Mystique settings: {error}", RuntimeWarning)
        return {}


def _save_settings(settings):
    path = _config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            temp_path = Path(file.name)
            json.dump(settings, file, indent=2)
        if os.name != "nt":
            temp_path.chmod(0o600)
        os.replace(temp_path, path)
        if os.name != "nt":
            path.chmod(0o600)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def get_api_key(name):
    _load_environment()
    api_keys = _load_settings().get("api_keys", {})
    if isinstance(api_keys, dict):
        stored_key = api_keys.get(name)
        if stored_key:
            return stored_key
    return os.getenv(name)


def configure_api_keys():
    _load_environment()
    settings = _load_settings()
    api_keys = settings.setdefault("api_keys", {})
    if not isinstance(api_keys, dict):
        api_keys = {}
        settings["api_keys"] = api_keys

    print("Enter keys for the providers you want to use. Input is hidden.")
    print("Leave a field blank to keep its current setting or skip that provider.")
    for name, provider in PROVIDERS.items():
        configured = bool(os.getenv(name) or api_keys.get(name))
        suffix = "configured" if configured else "not set"
        value = getpass(f"{provider} API key ({suffix}): ").strip()
        if value:
            api_keys[name] = value

    settings["setup_completed"] = True
    _save_settings(settings)
    print(f"Settings saved to {_config_path()}")


def ensure_first_run_setup():
    _load_environment()
    settings = _load_settings()
    configured = any(os.getenv(name) for name in PROVIDERS)
    api_keys = settings.get("api_keys", {})
    configured = configured or (
        isinstance(api_keys, dict) and any(api_keys.get(name) for name in PROVIDERS)
    )
    if not configured and not settings.get("setup_completed"):
        print("No provider API keys are configured yet.")
        configure_api_keys()
