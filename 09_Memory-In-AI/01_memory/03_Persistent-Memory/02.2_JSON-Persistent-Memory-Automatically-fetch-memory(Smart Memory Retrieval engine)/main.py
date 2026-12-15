
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from memory_manager import get_memory, update_memory


# --------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# --------------------------------------------------

# Load environment variables from the .env file.
load_dotenv()

# Read the Gemini API key.
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# Initialize the Gemini client.
client = genai.Client(api_key=api_key)

# Use the model selected for this learning project.
MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. LOAD PERSISTENT MEMORY
# --------------------------------------------------

# Read previously stored information from JSON.
memory = get_memory()

# Convert the memory dictionary into readable JSON.
memory_context = json.dumps(memory, indent=2, ensure_ascii=False)

# Give Gemini the existing memory as context.
system_instruction = f"""
You are a helpful personal AI assistant.

Use the following saved user memory when answering questions.

SAVED USER MEMORY:
{memory_context}

Instructions:
- Use saved information when it is relevant.
- Do not invent personal information.
- If information is unavailable, ask the user.
"""


# --------------------------------------------------
# 3. CREATE GEMINI CHAT SESSION
# --------------------------------------------------

# This chat session maintains short-term conversation history.
chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        system_instruction=system_instruction
    )
)


# --------------------------------------------------
# 4. AUTOMATIC MEMORY EXTRACTION
# --------------------------------------------------

def extract_memory(user_message):
    """
    Ask Gemini to identify useful, explicitly shared information
    from the user's latest message.

    This is a separate API call from the chatbot conversation.
    """

    extraction_prompt = f"""
    You are a memory extraction system.

    Analyze ONLY the user's latest message.

    Extract information only when the user explicitly shares
    something useful and reasonably long-term.

    Categories:

    1. profile:
       Personal profile information such as name or profession.

    2. preferences:
       Stable preferences such as preferred programming language
       or preferred communication style.

    3. facts:
       Useful ongoing activities, projects, or learning goals.

    Rules:
    - Never guess or infer information.
    - Do not extract information from questions.
    - Ignore greetings and casual conversation.
    - Do not store temporary information.
    - Do not store passwords, API keys, OTPs, or secrets.
    - Do not store sensitive personal information.
    - Return empty objects and arrays when nothing is worth saving.
    - Return valid JSON only.

    USER MESSAGE:
    {user_message}

    Expected JSON structure:
    {{
        "profile": {{}},
        "preferences": {{}},
        "facts": []
    }}
    """

    # Ask Gemini to return structured JSON.
    response = client.models.generate_content(
        model=MODEL,
        contents=extraction_prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0
        )
    )

    # Read the generated JSON response.
    if not response.text:
        return None

    try:
        extracted_memory = json.loads(response.text)
        return extracted_memory

    except json.JSONDecodeError:
        print("Memory extraction returned invalid JSON.")
        return None


# --------------------------------------------------
# 5. CHAT APPLICATION
# --------------------------------------------------

print("\n======================================")
print("       GEMINI MEMORY ASSISTANT")
print("======================================")

print("Persistent memory loaded:")
print(json.dumps(memory, indent=4, ensure_ascii=False))

print("\nType 'exit' to quit.\n")


while True:

    # Read the user's message.
    user_input = input("You: ").strip()

    if user_input.lower() == "exit":
        print("Goodbye!")
        break

    if not user_input:
        continue

    try:

        # ------------------------------------------
        # A. GENERATE CHATBOT RESPONSE
        # ------------------------------------------

        # Send the message through the existing chat session.
        # Gemini receives the current conversation history too.
        response = chat.send_message(user_input)

        print("\nGemini:", response.text)


        # ------------------------------------------
        # B. EXTRACT NEW MEMORY
        # ------------------------------------------

        print("\n[Memory] Analyzing user message...")

        extracted_memory = extract_memory(user_input)

        if extracted_memory:

            # Save newly extracted information to JSON.
            updated_memory = update_memory(extracted_memory)

            print("[Memory] Persistent memory updated.")

            # Display the latest stored memory for debugging.
            print("\n[Memory DEBUG]")
            print(
                json.dumps(
                    updated_memory,
                    indent=4,
                    ensure_ascii=False
                )
            )

        else:
            print("[Memory] No new memory extracted.")

    except Exception as error:

        # Display errors without silently terminating the application.
        print("\nApplication error:", error)
