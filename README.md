# Mystique Router

Mystique is a terminal chat app that classifies requests, chooses an AI provider, and tries alternate providers when one fails.

## Install for terminal use

Mystique uses `pipx` to install the `mystique` command in an isolated environment. Install [pipx](https://pipx.pypa.io/) once, then open a terminal in the project folder and run:

```bash
pipx install .
```

After installation, run `mystique` from any folder. To install an updated copy, run `pipx install --force .` from the updated project folder.

## API keys

If Mystique cannot find any configured provider keys, it asks for keys on first launch with hidden input. Enter keys for the providers you want and leave the others blank. If at least one key is already available from settings, environment variables, or `.env`, the first-run prompt is skipped. Run this command to add or change keys at any time:

```bash
mystique --configure
```

In the configuration prompts, entering a key adds or replaces it. Leaving the prompt blank keeps the existing key, if any. To remove one saved key, delete its entry from the `api_keys` object in the settings file. Delete the whole settings file to reset all saved keys; Mystique will ask for setup again if no environment keys are available.

Keys are saved in a per-user settings file outside the project folder:

- Windows: `%APPDATA%\Mystique\config.json`
- macOS/Linux: `~/.config/mystique/config.json`, unless `XDG_CONFIG_HOME` is set

The settings file stores keys as plain text, not encrypted. On macOS and Linux its permissions are restricted to the current user; on Windows, it relies on your Windows account permissions. Keep it private and do not share or sync it. Saved settings take priority over environment variables. A project `.env` file is also supported and is useful for development installs.

Supported environment variable names:

```text
GROQ_API_KEY
OPENAI_API_KEY
GEMINI_API_KEY
OPENROUTER_API_KEY
```

You can configure any subset. Groq classifies each request when it is available; if classification fails or Groq is not configured, Mystique uses the default chat route. Providers without keys are skipped as Mystique tries fallbacks.

## Use

```bash
mystique
```

Commands inside the app:

- `/help` lists commands
- `/save` appends the last assistant response to `src/Memory/saved_responses.txt`
- `/clear` erases the saved conversation history
- `/exit` quits

Mystique stores up to 100 conversation messages as plain text in `src/Memory/temp.json`. `/clear` removes that history; if the file is damaged, Mystique keeps a timestamped backup. With a pipx install, these files are inside pipx's installed package environment, so copy anything you want to keep before reinstalling or updating Mystique. Avoid saving sensitive information in conversation history or saved responses.

## Providers and routing

Mystique routes requests into chat, coding, analysis, writing, modifying, or formatting categories. It uses Groq for classification when available, then tries the configured providers for that category in order. If classification fails, it uses the chat route. A provider that fails is skipped for five minutes before Mystique retries it; this cooldown lasts only while the app is running and resets when Mystique restarts. Provider API keys are required only for providers you want to use.

## Development

Install dependencies with `pip install -r requirements.txt`. The install metadata and `mystique` command are defined in `pyproject.toml`.
