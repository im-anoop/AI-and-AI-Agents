
# ============================================================
# CHAPTER 10.2
# LESSON 3: CONNECTING MANUAL HISTORY WITH GEMINI
# ============================================================

import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ------------------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# ------------------------------------------------------------

# Load environment variables from the .env file.
# Our Gemini API key is stored inside this file.

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# Create the Gemini client.
# The client allows our Python application to communicate
# with Google's Gemini API.

client = genai.Client(api_key=api_key)


# Use the same model as our previous lessons.

MODEL = "gemini-3.5-flash-lite"


# ------------------------------------------------------------
# 2. INITIALIZE MANUAL CONVERSATION HISTORY
# ------------------------------------------------------------

# This is our application's own conversation history.
#
# We are NOT using:
# client.chats.create()
# chat.send_message()
#
# Python is responsible for storing and managing messages.

conversation_history = []


# ------------------------------------------------------------
# 3. CONVERT PYTHON HISTORY INTO GEMINI FORMAT
# ------------------------------------------------------------

def convert_history_to_gemini_format(history):

    # This empty list will contain Gemini-compatible messages.
    gemini_history = []

    # Process every message stored in our Python history.
    for message in history:

        # Our application uses "assistant".
        # Gemini expects "model" for model-generated messages.
        if message["role"] == "assistant":
            gemini_role = "model"

        else:
            gemini_role = "user"

        # Create a Gemini Content object.
        #
        # role identifies the speaker.
        # parts contains the actual message content.
        gemini_message = types.Content(
            role=gemini_role,
            parts=[
                types.Part.from_text(
                    text=message["content"]
                )
            ]
        )

        # Add the converted message to the Gemini history list.
        gemini_history.append(gemini_message)

    # Return the complete converted conversation.
    return gemini_history


# ------------------------------------------------------------
# 4. START THE CHATBOT
# ------------------------------------------------------------

print("\n========== GEMINI MANUAL HISTORY CHATBOT ==========")
print("Type 'exit' to stop the conversation.")


while True:

    # --------------------------------------------------------
    # STEP A: ACCEPT USER INPUT
    # --------------------------------------------------------

    user_input = input("\nYou: ").strip()

    if user_input.lower() == "exit":
        print("\nChat ended.")
        break

    if not user_input:
        print("Please enter a message.")
        continue


    # --------------------------------------------------------
    # STEP B: ADD USER MESSAGE TO PYTHON HISTORY
    # --------------------------------------------------------

    # Create our internal message dictionary.

    user_message = {
        "role": "user",
        "content": user_input
    }

    # Store the new message in our application's history.

    conversation_history.append(user_message)


    # --------------------------------------------------------
    # STEP C: CONVERT HISTORY TO GEMINI FORMAT
    # --------------------------------------------------------

    # Gemini cannot directly use our application's
    # custom "assistant"/"content" dictionary structure.
    #
    # Therefore, we convert all stored messages into
    # Gemini's types.Content format.

    gemini_history = convert_history_to_gemini_format(
        conversation_history
    )


    # --------------------------------------------------------
    # STEP D: SEND COMPLETE HISTORY TO GEMINI
    # --------------------------------------------------------

    try:

        # generate_content() receives the complete conversation.
        #
        # On the first request, it receives one user message.
        # On the second request, it receives the earlier messages
        # plus the new user message and so on.
        #
        # Unlike the Gemini Chat SDK, this API call does not
        # automatically maintain our application's history.

        response = client.models.generate_content(
            model=MODEL,
            contents=gemini_history
        )

        # Extract the generated text from Gemini's response.

        assistant_response = response.text

        if not assistant_response:
            print("Gemini returned an empty response.")
            conversation_history.pop()
            continue


        # ----------------------------------------------------
        # STEP E: ADD GEMINI RESPONSE TO PYTHON HISTORY
        # ----------------------------------------------------

        # Convert the actual Gemini response into our
        # application's internal dictionary format.

        assistant_message = {
            "role": "assistant",
            "content": assistant_response
        }

        # Store the assistant response.
        # The next request will include this message too.

        conversation_history.append(assistant_message)


        # ----------------------------------------------------
        # STEP F: DISPLAY ASSISTANT RESPONSE
        # ----------------------------------------------------

        print("\nGemini:", assistant_response)


        # ----------------------------------------------------
        # STEP G: DISPLAY CONVERSATION HISTORY
        # ----------------------------------------------------

        print("\n---------- HISTORY DEBUG ----------")

        print("Total messages:", len(conversation_history))

        for message in conversation_history:

            print(
                f'{message["role"]}: '
                f'{message["content"]}'
            )


    except Exception as error:

        # If the Gemini request fails, remove the user message
        # that was just added. This prevents an incomplete turn
        # from remaining in our history.

        conversation_history.pop()

        print("\nGemini API error:", error)


# ------------------------------------------------------------
# 5. FINAL CONVERSATION SUMMARY
# ------------------------------------------------------------

print("\n========== FINAL CONVERSATION SUMMARY ==========")

print("Total messages:", len(conversation_history))

for message in conversation_history:

    print(
        f'{message["role"]}: '
        f'{message["content"]}'
    )
