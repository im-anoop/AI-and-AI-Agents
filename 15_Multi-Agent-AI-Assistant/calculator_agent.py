
# ============================================================
# calculator_agent.py
# Specialized Calculator Agent
# ============================================================

import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import our existing calculator Python function.
from tools import calculate


# ------------------------------------------------------------
# STEP 1: LOAD ENVIRONMENT VARIABLES
# ------------------------------------------------------------

# Load Gemini API key from .env file.
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini client.
client = genai.Client(api_key=API_KEY)


# ------------------------------------------------------------
# STEP 2: DEFINE GEMINI MODEL
# ------------------------------------------------------------

MODEL_NAME = "gemini-3.5-flash-lite"


# ------------------------------------------------------------
# STEP 3: DEFINE CALCULATOR AGENT INSTRUCTIONS
# ------------------------------------------------------------

CALCULATOR_AGENT_INSTRUCTIONS = """
You are a specialized Calculator AI Agent.

Your responsibility is to perform mathematical calculations.

Rules:

1. Understand the user's mathematical request.
2. Identify the two numbers.
3. Identify the required mathematical operation.
4. Use the calculate function to perform calculations.
5. Never calculate the final result yourself.
6. Always use the Python calculator tool.
7. Do not invent calculation results.
8. Explain the result in simple English.
9. Do not answer unrelated weather questions.

Supported operations:

- add
- subtract
- multiply
- divide
"""


# ------------------------------------------------------------
# STEP 4: DEFINE CALCULATOR TOOL FOR GEMINI
# ------------------------------------------------------------

calculator_tool = types.Tool(
    function_declarations=[

        types.FunctionDeclaration(
            name="calculate",

            description=(
                "Perform mathematical operations "
                "such as addition, subtraction, "
                "multiplication and division."
            ),

            parameters=types.Schema(
                type=types.Type.OBJECT,

                properties={

                    "a": types.Schema(
                        type=types.Type.NUMBER,
                        description="First number"
                    ),

                    "b": types.Schema(
                        type=types.Type.NUMBER,
                        description="Second number"
                    ),

                    "operation": types.Schema(
                        type=types.Type.STRING,
                        description=(
                            "Operation: add, subtract, "
                            "multiply or divide"
                        )
                    )
                },

                required=["a", "b", "operation"]
            )
        )
    ]
)


# ------------------------------------------------------------
# STEP 5: CREATE CALCULATOR AGENT FUNCTION
# ------------------------------------------------------------

def run_calculator_agent(user_query: str) -> str:

    print("\n[CALCULATOR AGENT]")
    print("Processing:", user_query)

    # Send the request to Gemini.
    # Gemini decides which calculation tool to call.
    response = client.models.generate_content(

        model=MODEL_NAME,

        contents=user_query,

        config=types.GenerateContentConfig(

            system_instruction=CALCULATOR_AGENT_INSTRUCTIONS,

            tools=[calculator_tool]
        )
    )

    # Check whether Gemini requested a function call.
    function_calls = response.function_calls

    # If no function call was requested, return the response.
    if not function_calls:

        return response.text or "Unable to process calculation."

    # Process the function call.
    for function_call in function_calls:

        if function_call.name == "calculate":

            print("\n[CALCULATOR TOOL CALL]")

            print("Function:", function_call.name)

            print("Arguments:", function_call.args)

            # Extract function arguments.
            a = function_call.args["a"]

            b = function_call.args["b"]

            operation = function_call.args["operation"]

            # Execute actual Python calculator function.
            tool_result = calculate(a, b, operation)

            print("\n[CALCULATOR TOOL RESULT]")

            print(tool_result)

            # Prepare tool result for Gemini.
            tool_response = types.Content(
    role="user",
    parts=[
        types.Part.from_function_response(
            name="calculate",
            response=tool_result
        )
    ]
)

            # Send calculation result back to Gemini.
            final_response = client.models.generate_content(

                model=MODEL_NAME,

                contents=[

                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_text(
                                text=user_query
                            )
                        ]
                    ),

                    response.candidates[0].content,

                    tool_response
                ],

                config=types.GenerateContentConfig(

                    system_instruction=CALCULATOR_AGENT_INSTRUCTIONS
                )
            )

            return (
                final_response.text
                or "Unable to generate calculation response."
            )

    return "Calculator tool was not executed."
