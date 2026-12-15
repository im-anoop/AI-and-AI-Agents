import json
from pathlib import Path

from google import genai

# --------------------------------------------------
# Configuration
# --------------------------------------------------

client = genai.Client()

MODEL_NAME = "gemini-3.5-flash-lite"

MEMORY_FILE = Path(__file__).parent / "storage" / "user_memory.json"


# --------------------------------------------------
# Load Persistent Memory
# --------------------------------------------------

def load_memory():

    if not MEMORY_FILE.exists():
        return {}

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# Save Persistent Memory
# --------------------------------------------------

def save_memory(memory):

    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


# --------------------------------------------------
# Generate Gemini Response
# --------------------------------------------------

def chat_with_memory(user_message):

    # Retrieve persistent memory
    memory = load_memory()

    # Convert memory into readable text
    memory_context = json.dumps(memory, indent=2)

    # Build system instructions
    system_instruction = f"""
    You are a helpful AI assistant.

    Below is the stored information about the user.

    USER MEMORY:
    {memory_context}

    Use this information when it is relevant to the
    user's question.

    Do not invent personal information.
    If information is unavailable, say so.
    """

    # Send request to Gemini
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=user_message,
        config={
            "system_instruction": system_instruction
        }
    )

    return response.text


# --------------------------------------------------
# Main Application
# --------------------------------------------------

if __name__ == "__main__":

    print("AI Memory Chatbot Started!")
    print("Type 'exit' to stop.")

    while True:

        user_message = input("\nYou: ")

        if user_message.lower() == "exit":
            break

        response = chat_with_memory(user_message)

        print("\nAI:", response)