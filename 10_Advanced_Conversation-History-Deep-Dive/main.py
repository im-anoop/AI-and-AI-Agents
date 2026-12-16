
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Existing persistent memory functions.
from memory_manager import get_memory, update_memory

# Smart Memory Retrieval Engine modules.
from retrieval.memory_retriever import retrieve_memories
from retrieval.context_builder import build_memory_context
from retrieval.prompt_builder import build_prompt


# --------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# --------------------------------------------------

# Load variables from the .env file.
load_dotenv()

# Read the Gemini API key.
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Initialize Gemini client.
client = genai.Client(api_key=api_key)

# Model selected for this learning project.
MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. CREATE GEMINI CHAT SESSION
# --------------------------------------------------

# Create a new Gemini chat session.
#
# This session maintains short-term conversation history
# while this Python application is running.
#
# We dynamically retrieve relevant persistent memory
# and include it in every user prompt.
chat = client.chats.create(
    model=MODEL
)


# --------------------------------------------------
# 3. AUTOMATIC MEMORY EXTRACTION
# --------------------------------------------------

def extract_memory(user_message):
    """
    Ask Gemini to identify useful, explicitly shared
    long-term information from the latest user message.

    This is a separate API call from the chatbot response.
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

    # Request structured JSON from Gemini.
    response = client.models.generate_content(
        model=MODEL,
        contents=extraction_prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0
        )
    )

    # Check whether Gemini returned any text.
    if not response.text:
        return None

    try:
        # Convert JSON string into a Python dictionary.
        extracted_memory = json.loads(response.text)

        return extracted_memory

    except json.JSONDecodeError:
        print("[Memory] Invalid JSON returned by Gemini.")
        return None


# --------------------------------------------------
# 4. DISPLAY APPLICATION INFORMATION
# --------------------------------------------------

print("\n======================================")
print("     SMART MEMORY GEMINI ASSISTANT")
print("======================================")

# Display currently stored persistent memory.
memory = get_memory()

print("\nPersistent memory loaded:")
print(
    json.dumps(
        memory,
        indent=4,
        ensure_ascii=False
    )
)

print("\nType 'exit' to quit.\n")


# --------------------------------------------------
# 5. MAIN CHAT APPLICATION
# --------------------------------------------------

while True:

    # Read the user's question.
    user_input = input("\nYou: ").strip()

    # Exit condition.
    if user_input.lower() == "exit":
        print("Goodbye!")
        break

    # Ignore empty input.
    if not user_input:
        continue

    try:

        # ------------------------------------------
        # A. LOAD PERSISTENT MEMORY
        # ------------------------------------------

        # Read the latest memory from JSON storage.
        #
        # We load it for each question so that changes
        # saved during the previous turn are available.
        memory = get_memory()


        # ------------------------------------------
        # B. RETRIEVE RELEVANT MEMORIES
        # ------------------------------------------

        print("\n[Memory] Searching relevant memories...")

        # Pass the complete memory dictionary and
        # current question to the retrieval engine.
        #
        # The retrieval engine:
        # 1. Extracts keywords.
        # 2. Flattens nested memory records.
        # 3. Calculates relevance scores.
        # 4. Sorts the matching records.
        # 5. Returns the Top-K relevant memories.
        retrieved_memories = retrieve_memories(
            memory_data=memory,
            query=user_input,
            top_k=3
        )

        # Display retrieved records for learning/debugging.
        print("\n[Memory DEBUG] Retrieved memories:")

        print(
            json.dumps(
                retrieved_memories,
                indent=4,
                ensure_ascii=False
            )
        )


        # ------------------------------------------
        # C. BUILD READABLE MEMORY CONTEXT
        # ------------------------------------------

        # Convert retrieved memory records into
        # readable text for the Gemini prompt.
        memory_context = build_memory_context(
            retrieved_memories
        )

        print("\n[Memory DEBUG] Memory context:")
        print(memory_context)


        # ------------------------------------------
        # D. BUILD THE FINAL PROMPT
        # ------------------------------------------

        # Combine:
        # 1. System instructions.
        # 2. Relevant retrieved memories.
        # 3. Current user question.
        #
        # The result is a normal Python string.
        final_prompt = build_prompt(
            user_query=user_input,
            memory_context=memory_context
        )

        print("\n[Prompt] Final prompt prepared.")


        # ------------------------------------------
        # E. SEND PROMPT TO GEMINI
        # ------------------------------------------

        # Send the dynamically prepared prompt.
        #
        # Gemini receives relevant memory context
        # along with the user's current question.
        #
        # The chat session also maintains short-term
        # conversation history.
        response = chat.send_message(final_prompt)

        print("\nGemini:", response.text)


        # ------------------------------------------
        # F. INSPECT GEMINI CONVERSATION HISTORY
        # ------------------------------------------

        # Retrieve the conversation history maintained
        # by the current Gemini chat session.
        history = chat.get_history()

        print("\n[CHAT HISTORY DEBUG]")

        # Display the total number of messages.
        print("Total history messages:", len(history))

        # Iterate through each conversation message.
        for message in history:

            # Identify who sent the message.
            print("\nRole:", message.role)

            # Each message can contain one or more parts.
            for part in message.parts:

                # Display text content only.
                if part.text:
                    print("Content:", part.text[:300])


        # ------------------------------------------
        # G. EXTRACT NEW USER MEMORY
        # ------------------------------------------

        print("\n[Memory] Analyzing latest user message...")

        # Ask Gemini to identify useful new information.
        #
        # Important:
        # We pass the original user_input here,
        # not the final_prompt.
        extracted_memory = extract_memory(user_input)

        if extracted_memory:

            # Merge new information with existing JSON memory.
            updated_memory = update_memory(extracted_memory)

            print("[Memory] Persistent memory updated.")

            # Display updated memory for debugging.
            print("\n[Memory DEBUG] Updated persistent memory:")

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

        # Catch application errors so the chatbot
        # does not terminate unexpectedly.
        print("\nApplication error:", error)
