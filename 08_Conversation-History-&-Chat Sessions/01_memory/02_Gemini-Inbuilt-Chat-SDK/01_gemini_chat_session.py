
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors


# ============================================================
# STEP 1: Initialize Gemini client
# ============================================================

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"


# ============================================================
# STEP 2: Define chat configuration
# ============================================================

config = types.GenerateContentConfig(
    system_instruction="""
    You are a senior software development instructor.

    Maintain conversation context.

    Answer follow-up questions using previous messages.
    """,
    temperature=1.0,
    max_output_tokens=2048
)


# ============================================================
# STEP 3: Create a reusable chat session
# ============================================================

# The chat object maintains conversation history
# during the lifetime of this Python application.

chat = client.chats.create(
    model=MODEL,
    config=config
)


# ============================================================
# STEP 4: Start conversation loop
# ============================================================

print("=== Gemini Chat Assistant ===")

print("Commands: history, clear, exit")

try:

    while True:

        prompt = input("\nYou: ").strip()

        if prompt.lower() == "exit":

            break

        if not prompt:

            continue


        # ====================================================
        # STEP 5: Display existing conversation history
        # ====================================================

        if prompt.lower() == "history":

            history = chat.get_history(curated=True)

            print("\n--- Conversation History ---")

            for index, message in enumerate(
                history,
                start=1
            ):

                print(
                    f"\nMessage {index}: {message.role}"
                )

                for part in message.parts or []:

                    if part.text:

                        print(part.text)

            continue


        # ====================================================
        # STEP 6: Reset the chat session
        # ====================================================

        if prompt.lower() == "clear":

            # Create a fresh chat object.
            # Previous history is no longer used.

            chat = client.chats.create(
                model=MODEL,
                config=config
            )

            print("New conversation started.")

            continue


        # ====================================================
        # STEP 7: Send message to existing chat session
        # ====================================================

        try:

            response = chat.send_message(prompt)

            print(
                "\nAI:",
                response.text or "No visible response."
            )


            # ================================================
            # STEP 8: Display conversation statistics
            # ================================================

            history = chat.get_history(curated=True)

            print(
                "\nStored Messages:",
                len(history)
            )

            if response.usage_metadata:

                print(
                    "Input Tokens:",
                    response.usage_metadata.prompt_token_count
                )

                print(
                    "Output Tokens:",
                    response.usage_metadata.candidates_token_count
                )

        except errors.APIError as error:

            print("API Error:", error.code)


except KeyboardInterrupt:

    print("\nConversation interrupted.")


finally:

    client.close()

    print("\nApplication closed.")
