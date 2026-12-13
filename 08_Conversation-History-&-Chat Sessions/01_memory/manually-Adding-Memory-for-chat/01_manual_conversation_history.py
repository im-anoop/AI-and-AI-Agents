
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors


# ============================================================
# STEP 1: Initialize Gemini API
# ============================================================

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"


# ============================================================
# STEP 2: Define system instructions
# ============================================================

SYSTEM_INSTRUCTION = """
You are a senior software development instructor.

Use previous conversation messages when answering
follow-up questions.

Provide accurate and practical technical explanations.
"""


# ============================================================
# STEP 3: Initialize conversation history
# ============================================================

# This list stores both user and model messages.
conversation_history: list[types.Content] = []


# ============================================================
# STEP 4: Define generation configuration
# ============================================================

config = types.GenerateContentConfig(
    system_instruction=SYSTEM_INSTRUCTION,
    temperature=1.0,
    max_output_tokens=2048
)


# ============================================================
# STEP 5: Start continuous conversation
# ============================================================

print("=== AI Assistant with Conversation History ===")

print("Commands: history, clear, exit")

try:

    while True:

        prompt = input("\nYou: ").strip()


        # ====================================================
        # STEP 6: Handle application commands
        # ====================================================

        if prompt.lower() == "exit":

            break

        if prompt.lower() == "clear":

            conversation_history.clear()

            print("Conversation history cleared.")

            continue

        if prompt.lower() == "history":

            print("\n--- Conversation History ---")

            for message in conversation_history:

                print("Role:", message.role)

                for part in message.parts or []:

                    if part.text:

                        print("Text:", part.text)

            continue

        if not prompt:

            print("Prompt cannot be empty.")

            continue


        # ====================================================
        # STEP 7: Construct the new user message
        # ====================================================

        user_message = types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=prompt)
            ]
        )


        # ====================================================
        # STEP 8: Prepare request history
        # ====================================================

        # Create a temporary list containing the existing
        # conversation and the new user message.
        #
        # Do not permanently modify the history yet.
        # The API request could fail.

        request_history = [
            *conversation_history,
            user_message
        ]


        # ====================================================
        # STEP 9: Send the complete conversation to Gemini
        # ====================================================

        try:

            response = client.models.generate_content(
                model=MODEL,
                contents=request_history,
                config=config
            )


            # ================================================
            # STEP 10: Validate the generated response
            # ================================================

            if not response.candidates:

                print("No response candidate received.")

                continue

            candidate = response.candidates[0]

            if (
                not response.text
                or candidate.content is None
                or candidate.finish_reason
                != types.FinishReason.STOP
            ):

                print("Incomplete or invalid AI response.")

                continue


            # ================================================
            # STEP 11: Commit the successful conversation turn
            # ================================================

            # Store both messages only after successful
            # generation and response validation.

            conversation_history.extend([
                user_message,
                candidate.content
            ])


            # ================================================
            # STEP 12: Display the generated response
            # ================================================

            print("\nAI:", response.text)

            print(
                "\nStored Messages:",
                len(conversation_history)
            )

            # Display token usage when available.
            if response.usage_metadata:

                print(
                    "Input Tokens:",
                    response.usage_metadata.prompt_token_count
                )


        # ====================================================
        # STEP 13: Handle failed API requests
        # ====================================================

        except errors.APIError as error:

            print("API Error:", error.code)

            print("Conversation history remains unchanged.")


except KeyboardInterrupt:

    print("\nConversation interrupted.")


finally:

    client.close()

    print("\nApplication closed.")
