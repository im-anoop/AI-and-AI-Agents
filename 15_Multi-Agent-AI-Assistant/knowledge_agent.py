
# ============================================================
# knowledge_agent.py
# Specialized General Knowledge Agent
# ============================================================

import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ------------------------------------------------------------
# STEP 1: LOAD ENVIRONMENT VARIABLES
# ------------------------------------------------------------

# Load Gemini API key from .env file.
load_dotenv()

# Retrieve API key.
API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini client.
client = genai.Client(api_key=API_KEY)


# ------------------------------------------------------------
# STEP 2: DEFINE GEMINI MODEL
# ------------------------------------------------------------

MODEL_NAME = "gemini-3.5-flash-lite"


# ------------------------------------------------------------
# STEP 3: DEFINE AGENT INSTRUCTIONS
# ------------------------------------------------------------

KNOWLEDGE_AGENT_INSTRUCTIONS = """
You are a specialized General Knowledge AI Agent.

Your responsibility is to answer general knowledge questions.

Rules:

1. Understand the user's question.
2. Provide accurate and useful explanations.
3. Use simple and understandable English.
4. Provide examples whenever helpful.
5. Structure lengthy explanations using bullet points.
6. Do not handle weather-related requests.
7. Do not perform mathematical calculations.
8. If you are uncertain about something, clearly mention it.
9. Stay focused on general knowledge topics.
"""


# ------------------------------------------------------------
# STEP 4: CREATE GENERAL KNOWLEDGE AGENT
# ------------------------------------------------------------

def run_knowledge_agent(user_query: str) -> str:

    print("\n[GENERAL KNOWLEDGE AGENT]")

    print("Processing:", user_query)

    # Send user request to Gemini.
    response = client.models.generate_content(

        model=MODEL_NAME,

        contents=user_query,

        config=types.GenerateContentConfig(

            system_instruction=KNOWLEDGE_AGENT_INSTRUCTIONS

        )
    )

    # Return Gemini's generated response.
    return (
        response.text
        or "Unable to generate a knowledge response."
    )
