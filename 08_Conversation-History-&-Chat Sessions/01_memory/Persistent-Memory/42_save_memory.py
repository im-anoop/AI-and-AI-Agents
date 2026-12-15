import json
from pathlib import Path

MEMORY_FILE = Path(__file__).parent / "storage" / "user_memory.json"


def load_memory():

    if not MEMORY_FILE.exists():
        return {}

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_memory(memory):

    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


def update_profile(key, value):

    memory = load_memory()

    memory.setdefault("profile", {})

    memory["profile"][key] = value

    save_memory(memory)

    print(f"Memory updated: {key}")


if __name__ == "__main__":

    update_profile("profession", "AI Developer")

    update_profile("current_learning", "AI Agent Development")