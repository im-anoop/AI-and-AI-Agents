
# ==========================================
# agent.py
# ==========================================

import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import our Python tools.
from tools import get_weather, calculate


# Load environment variables from .env.
load_dotenv()

# Read Gemini API key.
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")


# Configure Gemini client.
client = genai.Client(api_key=API_KEY)

# Model configured for this learning project.
MODEL = "gemini-3.5-flash-lite"


# Map tool names to actual Python functions.
# Gemini provides the function name.
# Python uses this dictionary to find the function.
AVAILABLE_TOOLS = {
    "get_weather": get_weather,
    "calculate": calculate
}


class AIAgent:

    def __init__(self, max_iterations=5):

        # Prevent unlimited tool execution.
        self.max_iterations = max_iterations


    def run(self, user_goal):

        print("\n[AGENT] Starting AI Agent...")

        print("[USER]", user_goal)

        # Store the complete conversation.
        # Gemini needs previous messages and tool results
        # to understand the current execution context.
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=user_goal)
                ]
            )
        ]

        # Define the Gemini function-calling configuration.
        config = types.GenerateContentConfig(

            # Give Gemini access to our Python functions.
            tools=[get_weather, calculate],

            # Disable automatic execution.
            # We want our Python application to control
            # the tool execution loop.
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )

        # Start the agent execution loop.
        for iteration in range(1, self.max_iterations + 1):

            print(f"\n========== ITERATION {iteration} ==========")

            # STEP 1: Send conversation to Gemini.
            print("\n[GEMINI] Analyzing the request...")

            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=config
            )

            # Save Gemini's response in conversation history.
            model_content = response.candidates[0].content
            contents.append(model_content)

            # STEP 2: Check whether Gemini requested tools.
            function_calls = response.function_calls

            # No tool request means Gemini has produced
            # a normal final response.
            if not function_calls:

                print("\n[AGENT] Final response received.")

                return response.text

            # STEP 3: Execute requested tools.
            tool_response_parts = []

            for function_call in function_calls:

                function_name = function_call.name

                # Gemini provides function arguments.
                function_args = dict(function_call.args or {})

                print("\n[TOOL REQUEST]", function_name)

                print("[ARGUMENTS]", function_args)

                # Validate that the requested tool exists.
                if function_name not in AVAILABLE_TOOLS:

                    tool_result = {
                        "error": "Unknown tool requested"
                    }

                else:

                    try:

                        # Find the actual Python function.
                        selected_tool = AVAILABLE_TOOLS[
                            function_name
                        ]

                        print(
                            f"[PYTHON] Executing {function_name}()..."
                        )

                        # Execute the Python function.
                        tool_result = selected_tool(
                            **function_args
                        )

                    except Exception as error:

                        # Return an error as tool information
                        # rather than crashing the entire loop.
                        tool_result = {
                            "error": str(error)
                        }

                # STEP 4: Observe tool result.
                print("[TOOL RESULT]", tool_result)

                # Convert result into a Gemini function response.
                tool_response_parts.append(
                    types.Part.from_function_response(
                        name=function_name,
                        response=tool_result
                    )
                )

            # STEP 5: Send tool results back to Gemini.
            contents.append(
                types.Content(
                    role="user",
                    parts=tool_response_parts
                )
            )

            print("\n[AGENT] Tool results sent back to Gemini.")

        # Maximum iteration limit reached.
        print("\n[AGENT] Maximum iterations reached.")

        return (
            "I could not complete the request within "
            "the allowed number of tool iterations."
        )
