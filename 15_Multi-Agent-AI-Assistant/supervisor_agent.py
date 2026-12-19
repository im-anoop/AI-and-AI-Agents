
# ============================================================
# SUPERVISOR AGENT
# ============================================================
# Responsibilities:
# 1. Receive the user's request.
# 2. Ask the Task Planner to create a plan.
# 3. Delegate tasks to specialized workers.
# 4. Collect structured worker responses.
# 5. Generate one final response using Gemini.
# ============================================================

import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from task_planner import create_task_plan

from weather_agent import run_weather_agent
from calculator_agent import run_calculator_agent
from knowledge_agent import run_knowledge_agent

from communication import (
    create_agent_message,
    validate_agent_message
)


# ------------------------------------------------------------
# GEMINI CONFIGURATION
# ------------------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing. Check your .env file.")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# ------------------------------------------------------------
# WORKER REGISTRY
# ------------------------------------------------------------
# Maps each worker name to its Python execution function.
# ------------------------------------------------------------

WORKERS = {
    "weather": run_weather_agent,
    "calculator": run_calculator_agent,
    "knowledge": run_knowledge_agent
}


# ------------------------------------------------------------
# WORKER EXECUTION
# ------------------------------------------------------------

def execute_worker_task(task: dict) -> dict:

    agent_name = task["agent"]
    instruction = task["instruction"]

    print("\n" + "-" * 55)
    print(f"[SUPERVISOR] Delegating task to {agent_name.upper()}")

    # Create a structured task message.
    task_message = create_agent_message(
        sender="supervisor_agent",
        recipient=f"{agent_name}_agent",
        task=instruction,
        status="assigned",
        content=instruction
    )

    if not validate_agent_message(task_message):
        return {
            "success": False,
            "agent": agent_name,
            "error": "Invalid task message."
        }

    print("[TASK MESSAGE]")
    print(task_message)

    try:

        # Select and execute the appropriate worker.
        worker_function = WORKERS[agent_name]

        worker_result = worker_function(
            task_message["content"]
        )

        if not isinstance(worker_result, str) or not worker_result.strip():
            raise ValueError("Worker returned an empty response.")

        # Create a structured response message.
        response_message = create_agent_message(
            sender=f"{agent_name}_agent",
            recipient="supervisor_agent",
            task=instruction,
            status="success",
            content=worker_result
        )

        if not validate_agent_message(response_message):
            raise ValueError("Invalid worker response message.")

        print("\n[WORKER RESPONSE]")
        print(response_message)

        return {
            "success": True,
            "agent": agent_name,
            "message": response_message
        }

    except Exception as error:

        print(f"\n[WORKER ERROR] {agent_name}: {error}")

        return {
            "success": False,
            "agent": agent_name,
            "error": str(error)
        }


# ------------------------------------------------------------
# FINAL RESPONSE GENERATOR
# ------------------------------------------------------------

def generate_final_response(
    user_query: str,
    worker_results: list
) -> str:

    # Prepare only successful worker results for synthesis.
    successful_results = []

    for result in worker_results:

        if result["success"]:

            message = result["message"]

            successful_results.append({
                "agent": message["sender"],
                "task": message["task"],
                "result": message["content"]
            })

    # If every worker failed, report the failure.
    if not successful_results:
        return (
            "I could not complete your request because "
            "all assigned worker agents failed."
        )

    prompt = f"""
    Original user request:
    {user_query}

    Results returned by specialized worker agents:
    {json.dumps(successful_results, indent=2)}

    Your responsibility:
    1. Answer the original user's request.
    2. Combine the available worker results.
    3. Keep the information accurate.
    4. Do not invent missing information.
    5. If a task failed, clearly mention that its result
       could not be obtained.
    6. Use clear and simple English.
    7. Avoid unnecessary repetition.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are the final response coordinator in a "
                "multi-agent AI system. Combine worker results "
                "into one helpful and accurate answer."
            )
        )
    )

    return response.text or "Unable to generate the final response."


# ------------------------------------------------------------
# MAIN SUPERVISOR FUNCTION
# ------------------------------------------------------------

def run_supervisor_agent(user_query: str) -> str:

    print("\n" + "=" * 60)
    print("                 SUPERVISOR AGENT")
    print("=" * 60)

    # STEP 1: Generate a dynamic task plan.
    plan = create_task_plan(user_query)

    if not plan["success"]:
        return "Unable to create a valid task plan."

    tasks = plan["tasks"]

    if not tasks:
        return "No suitable tasks were identified for this request."

    print("\n[SUPERVISOR]")
    print(f"Total tasks identified: {len(tasks)}")

    # STEP 2: Execute the planned tasks.
    worker_results = []

    for index, task in enumerate(tasks, start=1):

        print(f"\n[EXECUTING TASK {index}/{len(tasks)}]")

        result = execute_worker_task(task)

        worker_results.append(result)

    # STEP 3: Collect the worker results.
    successful_count = sum(
        1 for result in worker_results if result["success"]
    )

    failed_count = len(worker_results) - successful_count

    print("\n" + "=" * 60)
    print("             TASK EXECUTION SUMMARY")
    print("=" * 60)

    print("Total tasks:", len(worker_results))
    print("Successful:", successful_count)
    print("Failed:", failed_count)

    # STEP 4: Generate the final response.
    print("\n[SUPERVISOR]")
    print("Combining worker results...")

    try:
        final_response = generate_final_response(
            user_query,
            worker_results
        )

        return final_response

    except Exception as error:

        print("[FINAL RESPONSE ERROR]", error)

        # Preserve successful worker information even if
        # the final Gemini synthesis call fails.
        fallback = []

        for result in worker_results:

            if result["success"]:
                message = result["message"]

                fallback.append(
                    f"{message['sender']}:\n{message['content']}"
                )

            else:
                fallback.append(
                    f"{result['agent']}_agent failed: {result['error']}"
                )

        return "\n\n".join(fallback)
