
# ============================================================
# weather_agent.py
# Specialized Weather Agent
# ============================================================

import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import our existing Python weather tool.
from tools import get_weather


# ------------------------------------------------------------
# STEP 1: LOAD ENVIRONMENT VARIABLES
# ------------------------------------------------------------

# Load environment variables from the .env file.
load_dotenv()

# Retrieve Gemini API key.
API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini client.
client = genai.Client(api_key=API_KEY)


# ------------------------------------------------------------
# STEP 2: DEFINE GEMINI MODEL
# ------------------------------------------------------------

MODEL_NAME = "gemini-3.5-flash-lite"


# ------------------------------------------------------------
# STEP 3: DEFINE WEATHER AGENT INSTRUCTIONS
# ------------------------------------------------------------

WEATHER_AGENT_INSTRUCTIONS = """
You are a specialized Weather AI Agent.

Your responsibility is to handle weather-related questions.

Rules:

1. Understand the user's weather request.
2. Identify the requested city.
3. Use the get_weather function to retrieve weather information.
4. Never invent weather information.
5. If weather data is unavailable, clearly inform the user.
6. Explain the retrieved weather information in simple English.
7. Do not answer unrelated mathematical questions.
"""


# ------------------------------------------------------------
# STEP 4: DEFINE WEATHER TOOL FOR GEMINI
# ------------------------------------------------------------

# Tell Gemini which Python function is available.
weather_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_weather",
            description="Get weather information for a city.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "city": types.Schema(
                        type=types.Type.STRING,
                        description="Name of the city"
                    )
                },
                required=["city"]
            )
        )
    ]
)


# ------------------------------------------------------------
# STEP 5: CREATE WEATHER AGENT FUNCTION
# ------------------------------------------------------------

def run_weather_agent(user_query: str) -> str:

    print("\n[WEATHER AGENT]")
    print("Processing:", user_query)

    # Send user request and tool definition to Gemini.
    response = client.models.generate_content(
        model=MODEL_NAME,

        contents=user_query,

        config=types.GenerateContentConfig(
            system_instruction=WEATHER_AGENT_INSTRUCTIONS,
            tools=[weather_tool]
        )
    )

    # Check whether Gemini requested a function call.
    function_calls = response.function_calls

    if not function_calls:

        return response.text or "I could not process the weather request."

    # Process function calls requested by Gemini.
    for function_call in function_calls:

        if function_call.name == "get_weather":

            print("\n[WEATHER TOOL CALL]")
            print("Function:", function_call.name)
            print("Arguments:", function_call.args)

            # Extract the city argument.
            city = function_call.args["city"]

            # Execute the actual Python function.
            tool_result = get_weather(city)

            print("\n[WEATHER TOOL RESULT]")
            print(tool_result)

            # Send tool result back to Gemini.
            tool_response = types.Content(
    role="user",
    parts=[
        types.Part.from_function_response(
            name="get_weather",
            response=tool_result
        )
    ]
)

            # Ask Gemini to generate the final response.
            final_response = client.models.generate_content(
                model=MODEL_NAME,

                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_text(text=user_query)
                        ]
                    ),
                    response.candidates[0].content,
                    tool_response
                ],

                config=types.GenerateContentConfig(
                    system_instruction=WEATHER_AGENT_INSTRUCTIONS
                )
            )

            return final_response.text or "Unable to generate weather response."

    return "Weather tool was not executed."
