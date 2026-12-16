
from google.genai import types


# --------------------------------------------------
# 1. FUNCTION DECLARATION
# --------------------------------------------------

# We are describing an addition function to Gemini.
# This does NOT execute the actual Python function.
add_function = types.FunctionDeclaration(

    # Name Gemini will use when requesting this function.
    name="add",

    # Explain what this function does.
    description="Add two numbers and return their sum.",

    # Describe the arguments using JSON Schema.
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

        # Both parameters must be provided.
        "required": ["a", "b"]
    }
)


# --------------------------------------------------
# 2. CREATE A TOOL
# --------------------------------------------------

# A Tool groups function declarations.
# We can add more functions to this list later.
calculator_tool = types.Tool(
    function_declarations=[add_function]
)


# --------------------------------------------------
# 3. DISPLAY THE DECLARATION
# --------------------------------------------------

# Convert the SDK object into a Python dictionary
# so that we can inspect its structure.
print("\n========== FUNCTION DECLARATION ==========")

print(add_function.model_dump(exclude_none=True))


print("\n========== COMPLETE TOOL ==========")

print(calculator_tool.model_dump(exclude_none=True))
