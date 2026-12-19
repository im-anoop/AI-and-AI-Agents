
# ============================================================
# DYNAMIC TASK PLANNER
# ============================================================
# The planner analyzes the user's request and decides which
# specialized workers should execute the required tasks.
# ============================================================

import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables from .env.
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing.")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# Instructions given to the planning model.
PLANNER_INSTRUCTIONS = """
You are a Task Planning Agent in a multi-agent system.

Your responsibility is to analyze the user's request and
divide it into tasks for specialized worker agents.

Available workers:

1. weather
   Handles weather-related questions.

2. calculator
   Handles mathematical calculations.

3. knowledge
   Handles general knowledge questions.

Rules:

1. Identify every task required to answer the user.
2. Select only the workers needed.
3. Create a clear instruction for each worker.
4. Do not invent tasks unrelated to the request.
5. Keep tasks in a sensible execution order.
6. Return valid JSON only.

Expected JSON structure:

{
    "tasks": [
        {
            "agent": "weather",
            "instruction": "Get weather information for Mumbai"
        },
        {
            "agent": "calculator",
            "instruction": "Calculate 500 multiplied by 20"
        }
    ]
}
"""


def create_task_plan(user_query: str) -> dict:

    print("\n[TASK PLANNER]")
    print("Analyzing the user's request...")

    # Ask Gemini to generate a structured task plan.
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=user_query,
        config=types.GenerateContentConfig(
            system_instruction=PLANNER_INSTRUCTIONS,
            response_mime_type="application/json"
        )
    )

    # Convert the JSON response into a Python dictionary.
    try:
        plan = json.loads(response.text or "{}")

    except json.JSONDecodeError:
        return {"success": False, "tasks": []}

    # Validate the top-level plan.
    if not isinstance(plan, dict):
        return {"success": False, "tasks": []}

    tasks = plan.get("tasks")

    if not isinstance(tasks, list):
        return {"success": False, "tasks": []}

    allowed_agents = {
        "weather",
        "calculator",
        "knowledge"
    }

    # Validate individual tasks before execution.
    for task in tasks:

        if not isinstance(task, dict):
            return {"success": False, "tasks": []}

        agent = task.get("agent")
        instruction = task.get("instruction")

        if agent not in allowed_agents:
            return {"success": False, "tasks": []}

        if not isinstance(instruction, str) or not instruction.strip():
            return {"success": False, "tasks": []}

    print("\n[TASK PLAN]")
    
    for index, task in enumerate(tasks, start=1):
        print(f"\nTask {index}:")
        print("Agent:", task["agent"])
        print("Instruction:", task["instruction"])

    return {
        "success": True,
        "tasks": tasks
    }
