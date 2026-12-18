
# ============================================================
# agent.py
# SMART AI UTILITY AGENT
# ============================================================

# 1. Import required libraries
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import our Python tools
from tools import get_weather, calculate


# ============================================================
# 2. LOAD ENVIRONMENT VARIABLES
# ============================================================

# Load the API key from the .env file
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Please check your .env file."
    )


# ============================================================
# 3. INITIALIZE GEMINI CLIENT
# ============================================================

# Create a Gemini client using our API key
client = genai.Client(api_key=API_KEY)

# Use the Gemini model selected for this learning project
MODEL = "gemini-3.5-flash-lite"


# ============================================================
# 4. DEFINE AVAILABLE TOOLS FOR GEMINI
# ============================================================

# Tool 1: Weather tool declaration
# This tells Gemini what the function does and which arguments
# it must provide. Gemini does NOT execute this Python function.

weather_tool = types.FunctionDeclaration(
    name="get_weather",
    description="Get weather information for a given city.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "city": types.Schema(
                type=types.Type.STRING,
                description="Name of the city, for example Mumbai."
            )
        },
        required=["city"]
    )
)


# Tool 2: Calculator tool declaration
calculator_tool = types.FunctionDeclaration(
    name="calculate",
    description=(
        "Perform arithmetic calculations such as addition, "
        "subtraction, multiplication and division."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "a": types.Schema(
                type=types.Type.NUMBER,
                description="First number."
            ),
            "b": types.Schema(
                type=types.Type.NUMBER,
                description="Second number."
            ),
            "operation": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Operation to perform: add, subtract, "
                    "multiply or divide."
                )
            )
        },
        required=["a", "b", "operation"]
    )
)


# Register both function declarations with Gemini
agent_tools = [
    types.Tool(
        function_declarations=[
            weather_tool,
            calculator_tool
        ]
    )
]


# ============================================================
# 5. PYTHON TOOL DISPATCHER
# ============================================================

# Gemini selects a function by name.
# Python uses this dispatcher to execute the actual function.

def execute_tool(function_name: str, arguments: dict) -> dict:

    print("\n[TOOL EXECUTION]")
    print(f"Function: {function_name}")
    print(f"Arguments: {arguments}")

    if function_name == "get_weather":
        result = get_weather(**arguments)

    elif function_name == "calculate":
        result = calculate(**arguments)

    else:
        result = {
            "success": False,
            "error": f"Unknown function: {function_name}"
        }

    print(f"Tool Result: {result}")

    return result


# ============================================================
# 6. MAIN AI AGENT FUNCTION
# ============================================================

def ask_agent(user_prompt: str) -> str:

    print("\n[USER]")
    print(user_prompt)

    # Store the conversation.
    # Initially, it contains only the user's question.
    conversation = [user_prompt]

    # Configure Gemini for manual function calling.
    # Python will execute the functions instead of Gemini
    # automatically executing them.
    config = types.GenerateContentConfig(
        tools=agent_tools,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        )
    )

    # Limit tool-calling rounds to prevent an endless loop.
    max_rounds = 5

    for round_number in range(max_rounds):

        print(f"\n[AGENT ROUND {round_number + 1}]")

        # Send the conversation and tool definitions to Gemini.
        response = client.models.generate_content(
            model=MODEL,
            contents=conversation,
            config=config
        )

        # Read the response parts returned by Gemini.
        response_content = response.candidates[0].content

        # Find all function calls requested by Gemini.
        function_calls = []

        for part in response_content.parts:

            if part.function_call:
                function_calls.append(part.function_call)

        # If Gemini did not request a tool, it has generated
        # a normal response. Return that response to the user.
        if not function_calls:

            print("\n[FINAL RESPONSE]")
            return response.text or "Gemini returned an empty response."

        # Save Gemini's function-call message in the conversation.
        conversation.append(response_content)

        # Execute every function requested in this response.
        function_response_parts = []

        for function_call in function_calls:

            function_name = function_call.name

            # Convert Gemini's function arguments into a dictionary.
            arguments = dict(function_call.args)

            # Execute the selected Python function.
            tool_result = execute_tool(
                function_name,
                arguments
            )

            # Prepare the result to send back to Gemini.
            function_response_parts.append(
                types.Part.from_function_response(
                    name=function_name,
                    response=tool_result
                )
            )

        # Add all tool results to the conversation.
        conversation.append(
            types.Content(
                role="user",
                parts=function_response_parts
            )
        )

    return "Agent stopped: maximum tool-calling rounds reached."
