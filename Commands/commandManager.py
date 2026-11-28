from pathlib import Path


class CommandHandler:
    def __init__(self, messages, memory):
        self.messages = messages
        self.memory = memory
        self.savedPath = Path(__file__).parent.parent / "src" / "Memory" / "saved_responses.txt"

    def command(self, command_text):
        command_name = command_text.strip().lower()

        if command_name == "/help":
            print("Commands: /help, /save, /clear, /exit")
            return

        if command_name == "/save":
            if self.messages and self.messages[-1]["role"] == "assistant":
                response = self.messages[-1]["content"]
                self.savedPath.parent.mkdir(parents=True, exist_ok=True)
                with self.savedPath.open("a", encoding="utf-8") as file:
                    file.write("MYSTIQUE RESPONSE:\n")
                    file.write(response)
                    file.write("\n\n")
                print("Mystique: Response saved.")
            else:
                print("Mystique: There is no response to save.")
            return

        if command_name == "/clear":
            self.messages.clear()
            self.memory.clearMemory()
            print("Mystique: Conversation memory cleared.")
            return

        print(f"Unknown command: {command_text}. Type /help to see commands.")
