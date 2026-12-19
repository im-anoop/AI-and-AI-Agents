
# ============================================================
# MULTI-AGENT COLLABORATION
# ============================================================
# This module coordinates multiple specialized agents.
#
# Workflow:
# 1. Weather Agent retrieves weather information.
# 2. Knowledge Agent explains outdoor suitability.
# 3. Calculator Agent calculates water requirements.
# 4. Supervisor combines all results.
# ============================================================

from weather_agent import run_weather_agent
from knowledge_agent import run_knowledge_agent
from calculator_agent import run_calculator_agent

from communication import (
    create_agent_message,
    validate_agent_message
)


def execute_collaboration(user_query: str) -> dict:

    print("\n" + "=" * 60)
    print("          MULTI-AGENT COLLABORATION")
    print("=" * 60)

    results = {}

    # --------------------------------------------------------
    # STEP 1: Weather Agent
    # --------------------------------------------------------

    print("\n[STEP 1] Calling Weather Agent...")

    weather_result = run_weather_agent(
        "What is the weather in Mumbai?"
    )

    weather_message = create_agent_message(
        sender="weather_agent",
        recipient="supervisor_agent",
        task="Retrieve Mumbai weather",
        status="success",
        content=weather_result
    )

    if not validate_agent_message(weather_message):
        return {"success": False, "message": "Invalid weather message."}

    results["weather"] = weather_message["content"]

    print("\n[WEATHER RESULT]")
    print(results["weather"])

    # --------------------------------------------------------
    # STEP 2: Knowledge Agent
    # --------------------------------------------------------

    print("\n[STEP 2] Calling Knowledge Agent...")

    knowledge_query = (
        "Explain general factors to consider when deciding "
        "whether outdoor activities are suitable in cloudy "
        "or rainy weather. Do not assume live weather conditions."
    )

    knowledge_result = run_knowledge_agent(knowledge_query)

    knowledge_message = create_agent_message(
        sender="knowledge_agent",
        recipient="supervisor_agent",
        task="Explain outdoor activity considerations",
        status="success",
        content=knowledge_result
    )

    if not validate_agent_message(knowledge_message):
        return {"success": False, "message": "Invalid knowledge message."}

    results["knowledge"] = knowledge_message["content"]

    print("\n[KNOWLEDGE RESULT]")
    print(results["knowledge"])

    # --------------------------------------------------------
    # STEP 3: Calculator Agent
    # --------------------------------------------------------

    print("\n[STEP 3] Calling Calculator Agent...")

    calculator_query = (
        "Calculate 250 multiplied by 4."
    )

    calculator_result = run_calculator_agent(calculator_query)

    calculator_message = create_agent_message(
        sender="calculator_agent",
        recipient="supervisor_agent",
        task="Calculate water quantity",
        status="success",
        content=calculator_result
    )

    if not validate_agent_message(calculator_message):
        return {"success": False, "message": "Invalid calculator message."}

    results["calculation"] = calculator_message["content"]

    print("\n[CALCULATOR RESULT]")
    print(results["calculation"])

    # --------------------------------------------------------
    # STEP 4: Return all results to the Supervisor
    # --------------------------------------------------------

    print("\n[SUPERVISOR]")
    print("All three agents have returned their results.")

    return {
        "success": True,
        "results": results
    }
