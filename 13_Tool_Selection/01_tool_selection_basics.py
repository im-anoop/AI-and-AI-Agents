
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ==================================================
# STEP 1: INITIALIZE GEMINI
# ==================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing!")

MODEL = "gemini-3.5-flash-lite"

client = genai.Client(api_key=API_KEY)


# ==================================================
# STEP 2: CREATE PYTHON TOOLS
# ==================================================

# Tool 1: Calculator
def calculate(a, b, operation):

    print("\n[PYTHON TOOL] Executing calculate()")

    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":

        if b == 0:
            raise ValueError("Cannot divide by zero")

        return a / b

    else:
        raise ValueError("Unsupported operation")


# Tool 2: Text analyzer
def analyze_text(text):

    print("\n[PYTHON TOOL] Executing analyze_text()")

    words = text.split()

    return {
        "word_count": len(words),
        "character_count": len(text),
        "sentence_count": sum(
            text.count(mark) for mark in [".", "!", "?"]
        )
    }


# ==================================================
# STEP 3: DECLARE AVAILABLE TOOLS TO GEMINI
# ==================================================

calculate_declaration = types.FunctionDeclaration(
    name="calculate",
    description=(
        "Perform basic mathematical calculations. "
        "Use this for addition, subtraction, "
        "multiplication, or division."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "a": {
                "type": "number",
                "description": "First number"
            },
            "b": {
                "type": "number",
                "description": "Second number"
            },
            "operation": {
                "type": "string",
                "enum": [
                    "add",
                    "subtract",
                    "multiply",
                    "divide"
                ],
                "description": "Mathematical operation"
            }
        },
        "required": ["a", "b", "operation"]
    }
)


analyze_text_declaration = types.FunctionDeclaration(
    name="analyze_text",
    description=(
        "Analyze a text paragraph and return "
        "word count, character count, and sentence count."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "text": {
                "type": "string",
                "description": "Text that needs analysis"
            }
        },
        "required": ["text"]
    }
)


# Make both tools available to Gemini.
available_tools = types.Tool(
    function_declarations=[
        calculate_declaration,
        analyze_text_declaration
    ]
)


# ==================================================
# STEP 4: CREATE TOOL REGISTRY
# ==================================================

# The registry connects Gemini's function names
# to the actual Python functions.

tool_registry = {
    "calculate": calculate,
    "analyze_text": analyze_text
}


# ==================================================
# STEP 5: EXECUTE THE SELECTED TOOL
# ==================================================

def execute_tool(function_name, arguments):

    print("\n========== TOOL EXECUTION ==========")

    print("Selected tool:", function_name)
    print("Arguments:", arguments)

    # Find the requested function in our registry.
    python_function = tool_registry.get(function_name)

    if python_function is None:
        raise ValueError(f"Unknown tool: {function_name}")

    # Execute the matching Python function.
    return python_function(**arguments)


# ==================================================
# STEP 6: GEMINI TOOL SELECTION
# ==================================================

def ask_agent(user_message):

    print("\n========== USER QUERY ==========")
    print(user_message)

    # Send the user query and all available tools to Gemini.
    response = client.models.generate_content(
        model=MODEL,
        contents=user_message,
        config=types.GenerateContentConfig(
            tools=[available_tools]
        )
    )

    # Gemini may choose one or more functions.
    function_calls = response.function_calls

    # If no function is needed, display Gemini's answer.
    if not function_calls:
        print("\n[ASSISTANT]", response.text)
        return

    # Preserve Gemini's original function-call message.
    model_content = response.candidates[0].content

    print("\n========== GEMINI TOOL SELECTION ==========")

    # Prepare a list for Python tool results.
    function_response_parts = []

    # Process every function call returned by Gemini.
    for function_call in function_calls:

        function_name = function_call.name
        arguments = function_call.args

        print("\nGemini selected:", function_name)

        try:
            # Execute the selected Python tool.
            result = execute_tool(function_name, arguments)

            tool_result = {
                "success": True,
                "result": result
            }

        except Exception as error:

            # Return execution errors to Gemini.
            tool_result = {
                "success": False,
                "error": str(error)
            }

        # Convert the Python result into a Gemini
        # function response.
        response_part = types.Part.from_function_response(
            name=function_name,
            response=tool_result
        )

        function_response_parts.append(response_part)

    # ==================================================
    # STEP 7: SEND TOOL RESULTS BACK TO GEMINI
    # ==================================================

    print("\n========== RETURNING RESULTS TO GEMINI ==========")

    final_response = client.models.generate_content(
        model=MODEL,
        contents=[
            types.Content(
                role="user",
                parts=[types.Part(text=user_message)]
            ),
            model_content,
            types.Content(
                role="user",
                parts=function_response_parts
            )
        ],
        config=types.GenerateContentConfig(
            tools=[available_tools]
        )
    )

    print("\n========== FINAL ASSISTANT RESPONSE ==========")
    print(final_response.text)


# ==================================================
# STEP 8: RUN THE AGENT
# ==================================================

if __name__ == "__main__":

    print("\n========================================")
    print("       MULTI-TOOL AI AGENT")
    print("========================================")

    user_query = input("\nAsk something: ").strip()

    if user_query:
        ask_agent(user_query)
