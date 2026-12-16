
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# 1. INITIALIZE GEMINI
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. DEFINE PYTHON FUNCTIONS
# --------------------------------------------------

def add(a, b):
    print("[PYTHON] Executing add()")
    return a + b


def multiply(a, b):
    print("[PYTHON] Executing multiply()")
    return a * b


# --------------------------------------------------
# 3. CREATE FUNCTION DECLARATIONS
# --------------------------------------------------

add_function = types.FunctionDeclaration(
    name="add",
    description="Add two numbers and return their sum.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"}
        },
        "required": ["a", "b"]
    }
)


multiply_function = types.FunctionDeclaration(
    name="multiply",
    description="Multiply two numbers and return the product.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"}
        },
        "required": ["a", "b"]
    }
)


# --------------------------------------------------
# 4. CREATE TOOL AND FUNCTION REGISTRY
# --------------------------------------------------

calculator_tool = types.Tool(
    function_declarations=[
        add_function,
        multiply_function
    ]
)

available_functions = {
    "add": add,
    "multiply": multiply
}


# --------------------------------------------------
# 5. GET USER QUERY
# --------------------------------------------------

user_query = (
    "Add 10 and 20, and separately multiply 8 by 5. "
    "Perform both calculations."
)

print("\n[USER]", user_query)


# --------------------------------------------------
# 6. SEND REQUEST TO GEMINI
# --------------------------------------------------

config = types.GenerateContentConfig(
    tools=[calculator_tool],

    tool_config=types.ToolConfig(
        function_calling_config=types.FunctionCallingConfig(
            mode="ANY"
        )
    )
)

response = client.models.generate_content(
    model=MODEL,
    contents=user_query,
    config=config
)


# --------------------------------------------------
# 7. EXTRACT ALL FUNCTION CALLS
# --------------------------------------------------

candidate_content = response.candidates[0].content

function_calls = []

for part in candidate_content.parts:

    if part.function_call:
        function_calls.append(part.function_call)


if not function_calls:
    raise RuntimeError("No function calls received from Gemini.")


print("\n========== GEMINI FUNCTION CALLS ==========")

for call in function_calls:
    print("Function:", call.name)
    print("Arguments:", dict(call.args))


# --------------------------------------------------
# 8. EXECUTE EVERY FUNCTION CALL
# --------------------------------------------------

function_response_parts = []

for call in function_calls:

    function_name = call.name
    function_arguments = dict(call.args)

    # Find the actual Python function.
    selected_function = available_functions.get(function_name)

    if selected_function is None:
        raise ValueError(f"Unknown function: {function_name}")

    # Execute the requested function.
    result = selected_function(**function_arguments)

    print(f"[RESULT] {function_name}: {result}")

    # Prepare a response for this specific function call.
    function_response_part = types.Part.from_function_response(
        name=function_name,
        response={
            "result": result
        }
    )

    function_response_parts.append(function_response_part)


# --------------------------------------------------
# 9. SEND ALL RESULTS BACK TO GEMINI
# --------------------------------------------------

contents = [
    types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_query)]
    ),

    # Preserve Gemini's original function-call message.
    candidate_content,

    # Send all function results together.
    types.Content(
        role="user",
        parts=function_response_parts
    )
]


# --------------------------------------------------
# 10. GENERATE FINAL RESPONSE
# --------------------------------------------------

final_response = client.models.generate_content(
    model=MODEL,
    contents=contents,
    config=types.GenerateContentConfig(
        tools=[calculator_tool]
    )
)

print("\n========== FINAL GEMINI RESPONSE ==========")
print(final_response.text)
