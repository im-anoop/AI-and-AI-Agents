
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# --------------------------------------------------

# Load the API key from the .env file.
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# Initialize the Gemini client.
client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. DEFINE THE ACTUAL PYTHON FUNCTION
# --------------------------------------------------

def add(a, b):
    """Add two numbers and return their sum."""

    print("\n[PYTHON] Executing add() function...")

    result = a + b

    return result


# --------------------------------------------------
# 3. CREATE FUNCTION DECLARATION
# --------------------------------------------------

# This declaration tells Gemini about our Python function.
# It describes the function but does not execute it.

add_function = types.FunctionDeclaration(
    name="add",

    description="Add two numbers and return their sum.",

    parameters_json_schema={
        "type": "object",

        "properties": {
            "a": {
                "type": "number",
                "description": "The first number."
            },

            "b": {
                "type": "number",
                "description": "The second number."
            }
        },

        "required": ["a", "b"]
    }
)


# --------------------------------------------------
# 4. CREATE GEMINI TOOL
# --------------------------------------------------

calculator_tool = types.Tool(
    function_declarations=[add_function]
)


# --------------------------------------------------
# 5. CREATE FUNCTION REGISTRY
# --------------------------------------------------

# This dictionary connects function names with
# actual executable Python functions.

available_functions = {
    "add": add
}


# --------------------------------------------------
# 6. SEND USER QUERY TO GEMINI
# --------------------------------------------------

user_query = "Please add 50 and 30 using the add function."

print("\n========== USER QUERY ==========")
print(user_query)


# ANY means Gemini must request at least one
# function call from the available declarations.
#
# We use this mode for our first controlled experiment.

tool_config = types.ToolConfig(
    function_calling_config=types.FunctionCallingConfig(
        mode="ANY"
    )
)

config = types.GenerateContentConfig(
    tools=[calculator_tool],
    tool_config=tool_config
)


# Send the user's question and tool declaration.
response = client.models.generate_content(
    model=MODEL,
    contents=user_query,
    config=config
)


# --------------------------------------------------
# 7. INSPECT GEMINI FUNCTION CALL
# --------------------------------------------------

print("\n========== GEMINI RESPONSE ==========")

# Gemini's response contains candidates.
# Each candidate contains content parts.
candidate_content = response.candidates[0].content

function_call = None

for part in candidate_content.parts:

    # Check whether this response part contains
    # a structured function call.
    if part.function_call:

        function_call = part.function_call

        break


if function_call is None:
    raise RuntimeError("Gemini did not return a function call.")


# Extract the function name and its arguments.
function_name = function_call.name
function_arguments = dict(function_call.args)

print("Function requested:", function_name)
print("Arguments received:", function_arguments)


# --------------------------------------------------
# 8. EXECUTE THE PYTHON FUNCTION
# --------------------------------------------------

# Look up the requested function in our registry.
selected_function = available_functions.get(function_name)

if selected_function is None:
    raise ValueError(f"Unknown function: {function_name}")


# Execute the actual Python function.
# Example: add(a=50, b=30)
function_result = selected_function(**function_arguments)

print("\n========== PYTHON FUNCTION RESULT ==========")
print("Result:", function_result)


# --------------------------------------------------
# 9. SEND FUNCTION RESULT BACK TO GEMINI
# --------------------------------------------------

# Convert the Python result into a Gemini
# function response part.

function_response_part = types.Part.from_function_response(
    name=function_name,
    response={
        "result": function_result
    }
)


# Preserve Gemini's original function-call response.
# Then append the result returned by our Python function.

contents = [
    types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_query)]
    ),

    candidate_content,

    types.Content(
        role="user",
        parts=[function_response_part]
    )
]


# --------------------------------------------------
# 10. ASK GEMINI FOR THE FINAL RESPONSE
# --------------------------------------------------

# We use the same tool declaration, but without
# forcing another function call.
# Gemini can now generate a normal text response.

final_config = types.GenerateContentConfig(
    tools=[calculator_tool]
)

final_response = client.models.generate_content(
    model=MODEL,
    contents=contents,
    config=final_config
)


print("\n========== FINAL GEMINI RESPONSE ==========")

print(final_response.text)
