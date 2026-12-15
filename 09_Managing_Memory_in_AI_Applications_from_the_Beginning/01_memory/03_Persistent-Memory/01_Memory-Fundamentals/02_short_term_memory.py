
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"

# Create a chat session
chat = client.chats.create(
    model=MODEL
)

print("\nAI Chat Started! Type 'exit' to stop.\n")

while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":
        print("Chat ended.")
        break

    # Send message within the same session
    response = chat.send_message(user_input)

    print("AI:", response.text)

# Inspect conversation history
print("\n--- Conversation History ---")

for message in chat.get_history():
    print(f"\nRole: {message.role}")

    for part in message.parts:
        if part.text:
            print("Content:", part.text)
