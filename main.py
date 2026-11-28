import argparse

import Commands.commandManager as command
import src.router as router
from rich.prompt import Prompt

from src.Memory import memoryManager as memory
from src.config import configure_api_keys, ensure_first_run_setup
from src.Utils import responseFormatter, terminal


def main():
    parser = argparse.ArgumentParser(prog="mystique", description="Multi-provider AI assistant for the terminal")
    parser.add_argument("--configure", action="store_true", help="add or update provider API keys")
    args = parser.parse_args()

    if args.configure:
        configure_api_keys()
        return

    ensure_first_run_setup()
    messages = memory.loadMemory()
    commands = command.CommandHandler(messages, memory)

    while True:
        prompt = Prompt.ask("[bold cyan]You ❯[/bold cyan]")

        if prompt.strip().lower() in {"exit", "/exit"}:
            break

        if prompt.startswith("/"):
            commands.command(prompt)
            continue

        messages.append({"role": "user", "content": prompt})
        try:
            with terminal.thinking():
                response = router.ask(messages)
        except Exception as error:
            response = f"Mystique could not complete the request: {error}"

        messages.append({"role": "assistant", "content": response})
        responseFormatter.showResponse(response)
        memory.saveMemory(messages)


if __name__ == "__main__":
    main()
