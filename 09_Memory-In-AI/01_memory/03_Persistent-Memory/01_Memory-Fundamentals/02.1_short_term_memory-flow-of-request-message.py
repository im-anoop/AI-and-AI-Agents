
import os
from google import genai
from dotenv import load_dotenv

# --------------------------------------------------
# STEP 1: Load environment variables
# --------------------------------------------------

# Loads variables from the .env file into the
# current Python environment.
load_dotenv()

# Retrieve the Gemini API key securely.
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing!")

# --------------------------------------------------
# STEP 2: Initialize Gemini client
# --------------------------------------------------

# Creates the Gemini API client.
# All Gemini API interactions will happen through this client.
client = genai.Client(api_key=api_key)

# Specify the model we are using.
MODEL = "gemini-3.5-flash-lite"

# --------------------------------------------------
# STEP 3: Create a chat session
# --------------------------------------------------

# Creates a new chat session.
#
# IMPORTANT:
# We create this object only ONCE, outside the loop.
# The same chat object will maintain conversation history
# throughout this program's execution.

chat = client.chats.create(
    model=MODEL
)

print("\n===================================")
print(" Gemini Short-Term Memory Chatbot")
print(" Type 'exit' to stop")
print("===================================\n")


# --------------------------------------------------
# STEP 4: Interactive conversation loop
# --------------------------------------------------

while True:

    # Receive input from the user.
    user_input = input("You: ").strip()

    # Stop the conversation when the user enters exit.
    if user_input.lower() == "exit":
        print("\nChat session ended.")
        break

    if not user_input:
        continue

    # --------------------------------------------------
    # STEP 5: Send message to Gemini
    # --------------------------------------------------

    # send_message() sends the current message through
    # the existing chat session.
    #
    # The Gemini SDK maintains previous conversation
    # messages in this chat object's history.
    #
    # We do NOT need to manually resend previous messages.

    response = chat.send_message(user_input)

    # Display Gemini's response.
    print(f"\nGemini: {response.text}\n")

    # --------------------------------------------------
    # STEP 6: Inspect conversation history
    # --------------------------------------------------

    # get_history() retrieves the conversation history
    # maintained by the current chat session.

    history = chat.get_history()

    print("---------- DEBUG: CHAT HISTORY ----------")

    for index, message in enumerate(history, start=1):

        print(f"\nMessage #{index}")
        print(f"Role: {message.role}")

        # A message can contain multiple parts.
        for part in message.parts:

            if part.text:
                print(f"Content: {part.text}")

    print("\n-----------------------------------------")
