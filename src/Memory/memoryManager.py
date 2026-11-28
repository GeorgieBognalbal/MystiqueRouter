import json
import os
import shutil
import tempfile
import warnings
from datetime import datetime
from pathlib import Path


memoryPath = Path(__file__).parent / "temp.json"
MAX_SAVED_MESSAGES = 100


def _preserve_corrupt_memory():
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = memoryPath.with_name(f"{memoryPath.stem}.corrupt-{timestamp}{memoryPath.suffix}")
    try:
        shutil.copy2(memoryPath, backup_path)
    except OSError as error:
        warnings.warn(f"Could not back up damaged conversation memory: {error}", RuntimeWarning)


def _valid_messages(messages):
    return isinstance(messages, list) and all(
        isinstance(message, dict)
        and message.get("role") in {"user", "assistant"}
        and isinstance(message.get("content"), str)
        for message in messages
    )


def loadMemory():
    if not memoryPath.exists():
        return []

    try:
        with memoryPath.open("r", encoding="utf-8") as file:
            messages = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        if memoryPath.exists():
            _preserve_corrupt_memory()
        warnings.warn(f"Could not read conversation memory: {error}", RuntimeWarning)
        return []

    if not _valid_messages(messages):
        _preserve_corrupt_memory()
        warnings.warn("Conversation memory has an invalid format; starting a new conversation.", RuntimeWarning)
        return []

    return messages[-MAX_SAVED_MESSAGES:]


def saveMemory(messages):
    if not _valid_messages(messages):
        raise ValueError("Messages must be a list of user/assistant role and content objects.")

    memoryPath.parent.mkdir(parents=True, exist_ok=True)
    saved_messages = messages[-MAX_SAVED_MESSAGES:]
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=memoryPath.parent, delete=False
        ) as file:
            temp_path = Path(file.name)
            json.dump(saved_messages, file, indent=2, ensure_ascii=False)
        os.replace(temp_path, memoryPath)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def clearMemory():
    saveMemory([])
