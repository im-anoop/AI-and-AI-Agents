from pathlib import Path

content = r"""# Chapter 13 – Introduction to AI Agents
## Complete Learning Summary, Architecture & Practical Implementation

> **Learning track:** AI Agent Development with Python and Gemini  
> **Chapter:** 13  
> **Level:** Beginner to intermediate  
> **Primary model used in this learning series:** `gemini-3.5-flash-lite`

---

## Table of Contents

1. [Chapter Overview](#1-chapter-overview)
2. [13.1 – What Is an AI Agent?](#2-131--what-is-an-ai-agent)
3. [13.2 – LLM vs AI Assistant vs AI Agent](#3-132--llm-vs-ai-assistant-vs-ai-agent)
4. [13.3 – AI Agent Architecture](#4-133--ai-agent-architecture)
5. [13.4 – Goals, Planning and Execution](#5-134--goals-planning-and-execution)
6. [13.5 – Agent Decision-Making](#6-135--agent-decision-making)
7. [13.6 – The Agent Execution Loop](#7-136--the-agent-execution-loop)
8. [13.7 – Building Your First AI Agent](#8-137--building-your-first-ai-agent)
9. [End-to-End Architecture and Execution Flow](#9-end-to-end-architecture-and-execution-flow)
10. [Important Concepts and Common Misunderstandings](#10-important-concepts-and-common-misunderstandings)
11. [Quick Revision](#11-quick-revision)
12. [Knowledge Check](#12-knowledge-check)
13. [Learning Outcomes and What Comes Next](#13-learning-outcomes-and-what-comes-next)

---

# 1. Chapter Overview

This chapter introduces the fundamental ideas behind AI agents and explains how an LLM can be connected to tools and application logic to complete tasks.

| Topic | What you learned |
|---|---|
| 13.1 – What Is an AI Agent? | An agent receives a goal, decides what to do, uses tools when needed, and works toward an outcome. |
| 13.2 – LLM vs AI Assistant vs AI Agent | The differences between a language model, a conversational assistant, and a tool-using goal-oriented system. |
| 13.3 – Agent Architecture | The major components that work together inside an agent. |
| 13.4 – Goals, Planning and Execution | How an agent turns a user goal into smaller steps and carries them out. |
| 13.5 – Agent Decision-Making | How an agent selects an appropriate next action. |
| 13.6 – Agent Execution Loop | How an agent repeatedly reasons about the next action, calls tools, observes results, and decides whether to continue. |
| 13.7 – Building Your First AI Agent | A practical Python and Gemini example that can use weather and calculator tools. |

## The central idea

An LLM can understand and generate language. An AI agent combines an LLM with instructions, tools, application logic, context, and a controlled execution process so it can work toward a goal.

```text
User Goal
   |
   v
AI Agent
   |
   +---- Understand the goal
   |
   +---- Decide the next action
   |
   +---- Use a tool when needed
   |
   +---- Observe the tool result
   |
   +---- Continue or finish
   |
   v
Useful Result for the User
```

---

# 2. 13.1 – What Is an AI Agent?

## Definition

An **AI agent** is a software system that receives an objective, uses available context and capabilities to decide what to do, takes actions, observes the results, and continues until it reaches a completion condition or needs help.

An agent may use an LLM as its decision-making component, but an LLM alone is not automatically a complete agent.

## Simple example: Weather agent

User asks:

> What is the current weather in Mumbai?

A basic chatbot might explain what weather means. A weather agent can identify that it needs weather information, call a weather service, receive the result, and present it.

```mermaid
flowchart TD
    A[User: Weather in Mumbai?] --> B[Agent receives the goal]
    B --> C[Determine that weather data is needed]
    C --> D[Select get_weather tool]
    D --> E[Application executes the tool]
    E --> F[Weather result returned]
    F --> G[Agent prepares response]
    G --> H[Answer the user]
```

## Main characteristics

| Characteristic | Explanation |
|---|---|
| Goal-oriented | Works toward an objective rather than only producing an isolated response. |
| Context-aware | Uses the current request and relevant conversation or application context. |
| Decision-making | Chooses an appropriate next action. |
| Tool use | Can request external capabilities such as APIs, databases, search, or calculations. |
| Observation | Uses tool results and errors to decide what to do next. |
| Iteration | May perform several steps before completing the task. |
| Controlled autonomy | Can act within permissions and limits defined by the application. |

## What an agent is not

- An agent is not necessarily a robot.
- An agent does not need to be fully autonomous.
- An agent does not need to use multiple LLMs.
- An agent does not need a complicated framework.
- A single function call does not, by itself, make an application a sophisticated agent.

## Everyday examples

- A travel assistant that compares options and prepares an itinerary.
- A support agent that checks an order and explains its status.
- A coding agent that inspects a problem, edits files, and runs tests under controlled permissions.
- A research agent that searches sources, gathers evidence, and prepares a report.

---

# 3. 13.2 – LLM vs AI Assistant vs AI Agent

These concepts are related, but they describe different levels of capability.

## 1. LLM – Large Language Model

An LLM is a model trained to understand and generate language. It receives input and produces output based on its training and the context supplied to it.

Examples of LLM capabilities:

- Answering questions.
- Summarizing text.
- Translating languages.
- Generating code.
- Classifying or extracting information.

An LLM does not automatically have permission or ability to access your database, call an API, or change a record. The surrounding application must provide and execute those capabilities.

## 2. AI Assistant

An AI assistant is an application built around an AI model to help a user. It may provide a chat interface, instructions, conversation history, and selected tools.

Examples:

- A customer-support chatbot.
- A coding assistant.
- A personal productivity assistant.

An assistant may be simple and respond directly, or it may use agent-like workflows.

## 3. AI Agent

An AI agent is designed to work toward a goal by choosing and carrying out actions. It may plan multiple steps, use tools, inspect the results, and adapt its next action.

## Comparison

| Capability | LLM | AI Assistant | AI Agent |
|---|---|---|---|
| Understand language | Yes | Usually, through an LLM or other model | Usually, through an LLM or other model |
| Respond conversationally | Yes | Yes | Often |
| User-facing application | Not required | Usually | Optional |
| Use tools | Only when connected through an application | May | Common |
| Plan multiple steps | Not inherently | Sometimes | Often |
| Observe action results | Not inherently | If implemented | Usually part of the workflow |
| Work toward a goal | Through generated output only | Depends on design | Core design principle |

```mermaid
flowchart TD
    A[LLM: language intelligence] --> B[AI Assistant: user-facing experience]
    B --> C[Agentic capabilities: goals, decisions, tools, observations]
    C --> D[AI Agent workflow]
```

**Important:** This is a conceptual comparison, not a strict industry taxonomy. A modern assistant can contain an agent, and an agent can be exposed through an assistant interface.

---

# 4. 13.3 – AI Agent Architecture

An AI agent is normally a system of cooperating components. The exact design depends on the task and the application's requirements.

## Core components

| Component | Responsibility |
|---|---|
| User Input | Receives the request or goal. |
| Agent Controller | Coordinates the workflow and manages the execution loop. |
| LLM | Interprets the request and may select an action or generate a response. |
| Instructions | Define the agent's role, available capabilities, and boundaries. |
| Context / Memory | Supplies relevant conversation or stored information. |
| Planner | Breaks a larger goal into steps when planning is needed. |
| Tool Selector | Identifies an appropriate available tool. |
| Tool Executor | Validates and executes the requested tool in application code. |
| Observation | Captures the tool result or error. |
| Response Generator | Produces the user-facing result. |

## Architecture diagram

```mermaid
flowchart TD
    U[User Input / Goal] --> C[Agent Controller]
    C --> I[Instructions and Context]
    I --> L[LLM]
    L --> D{Next action?}
    D -->|Need a tool| S[Tool Selection]
    S --> V[Validate arguments and permissions]
    V --> X[Tool Executor]
    X --> O[Observation: result or error]
    O --> C
    D -->|More planning needed| P[Planning]
    P --> C
    D -->|Task complete| R[Final Response]
    R --> U
```

## Important responsibility boundary

The LLM can request a tool call, but your application is responsible for executing it.

```text
LLM:
    "Please call get_weather with city='Mumbai'."

Application:
    1. Receives the function-call request.
    2. Checks that get_weather is an allowed tool.
    3. Validates the arguments.
    4. Executes the Python function.
    5. Collects the result.
    6. Sends the result back to the model.
```

This boundary is essential for security, validation, and control.

## Example project structure

A small agent can be separated into files by responsibility:

```text
13_AI_Agents/
└── 01_basic_agent/
    ├── main.py       # Application entry point and user interaction
    ├── agent.py      # Agent controller and Gemini interaction
    ├── tools.py      # Python functions the agent is allowed to use
    └── memory.py     # Optional conversation/context storage
```

You do not need all these files for every project. Start small and separate responsibilities as the application grows.

---

# 5. 13.4 – Goals, Planning and Execution

## What is a goal?

A **goal** describes the outcome the user wants.

Examples:

- Find a hotel under ₹5,000 per night.
- Calculate the total cost of an order.
- Find the weather in Mumbai.
- Compare two products and recommend one.

A clear goal makes it easier to determine what information and actions are required.

## Goal → Plan → Execute → Evaluate

An agent may convert a goal into smaller tasks.

Example goal:

> Find a suitable hotel under ₹5,000 per night.

Possible plan:

1. Understand the destination and travel dates.
2. Identify the budget limit.
3. Search for hotels.
4. Filter out hotels above the budget.
5. Compare the remaining options.
6. Present a recommendation.

```mermaid
flowchart TD
    A[User Goal] --> B[Understand requirements]
    B --> C[Create a plan]
    C --> D[Select next step]
    D --> E[Execute action or tool]
    E --> F[Evaluate result]
    F --> G{Goal achieved?}
    G -->|No| D
    G -->|Yes| H[Present result]
```

## Common planning styles

| Planning style | Meaning | Example |
|---|---|---|
| Sequential | Steps happen in a known order. | Get data, calculate total, show result. |
| Conditional | The next step depends on a condition. | If the price is over budget, reject the option. |
| Dynamic | The plan can change after observing new information. | Search again with a different filter if no results are found. |

## Simple planning example

Suppose the available hotels are:

| Hotel | Price per night | Rating |
|---|---:|---:|
| Hotel A | ₹4,000 | 4.5 |
| Hotel B | ₹5,500 | 4.8 |
| Hotel C | ₹3,500 | 4.2 |

User's budget: **₹5,000 per night**.

The agent can:

1. Read the budget.
2. Filter out Hotel B because it exceeds the budget.
3. Compare Hotel A and Hotel C.
4. Recommend an option based on the user's priorities.

If the user values rating among the hotels within budget, Hotel A is the higher-rated eligible option. A real recommendation should also consider location, dates, availability, cancellation terms, and user preferences.

## Illustrative Python logic

```python
hotels = [
    {"name": "Hotel A", "price": 4000, "rating": 4.5},
    {"name": "Hotel B", "price": 5500, "rating": 4.8},
    {"name": "Hotel C", "price": 3500, "rating": 4.2},
]

budget = 5000

# Keep only hotels that satisfy the budget condition.
eligible_hotels = [
    hotel for hotel in hotels
    if hotel["price"] <= budget
]

# Among eligible hotels, choose the highest-rated one.
recommended_hotel = max(
    eligible_hotels,
    key=lambda hotel: hotel["rating"]
)

print(recommended_hotel)
```

This example uses ordinary Python rules. In an LLM-based agent, the model may help interpret the user's goal or choose a search action, while deterministic code should handle important filtering and validation wherever possible.

---

# 6. 13.5 – Agent Decision-Making

Decision-making is the process of choosing what the agent should do next.

An agent may need to decide:

- Can I answer directly?
- Do I need more information?
- Which tool is appropriate?
- Are the tool arguments valid?
- Should I continue after seeing the result?
- Is the goal complete?
- Do I need user approval?

## Decision-making stages

1. **Understand:** Interpret the user's request and relevant context.
2. **Assess:** Determine what information or action is required.
3. **Choose:** Select a response, a tool, a clarification, or another step.
4. **Validate:** Check arguments, permissions, and safety constraints.
5. **Evaluate:** Inspect the outcome and choose whether to continue or finish.

```mermaid
flowchart TD
    A[User Request] --> B[Understand intent]
    B --> C{Can answer directly?}
    C -->|Yes| D[Prepare answer]
    C -->|No| E{Need clarification?}
    E -->|Yes| F[Ask user]
    E -->|No| G[Select suitable tool]
    G --> H[Validate action]
    H --> I[Execute tool]
    I --> J[Evaluate result]
    J --> K{Continue?}
    K -->|Yes| G
    K -->|No| D
```

## Example: Weather request

User:

> What is the current weather in Mumbai?

Possible decision process:

| Question | Decision |
|---|---|
| What does the user want? | Current weather for Mumbai. |
| Can the model reliably know live weather from its training? | No. |
| Is a weather tool available? | Yes, if configured by the application. |
| Which tool is appropriate? | `get_weather(city="Mumbai")`. |
| What happens next? | Application executes the function and returns its result. |
| What should the agent do with the result? | Explain the returned weather information. |

## Common decision strategies

- **Rule-based:** Application-defined conditions, such as rejecting a price above a budget.
- **LLM-based:** The model interprets natural language and chooses among available actions.
- **Context-based:** The decision uses relevant conversation or application state.
- **Hybrid:** The model handles flexible language understanding while deterministic code enforces important rules.

## Decision-making vs tool selection

These terms are related but not identical:

- **Decision-making** is the broader process of choosing the next step.
- **Tool selection** is one possible decision: choosing which available function or service to use.

The correct decision may be to answer directly, ask a question, request approval, or call a tool.

---

# 7. 13.6 – The Agent Execution Loop

## What is an execution loop?

An agent often needs more than one model response or tool call to complete a task. The **execution loop** allows the application to repeatedly:

1. Send the current goal and context to the model.
2. Receive either a response or a tool-call request.
3. Validate and execute an approved tool call.
4. Return the tool result to the model.
5. Continue until a stop condition is reached.

A simplified conceptual loop is:

**Understand → Decide → Act → Observe → Continue or Finish**

The word “think” is sometimes used informally in agent diagrams. It does not mean an application should expose private internal reasoning. For production systems, log concise decisions, selected actions, and observable results instead.

## Execution-loop architecture

```mermaid
flowchart TD
    A[Start with user goal] --> B[Send goal and context to LLM]
    B --> C{Model response type?}
    C -->|Final answer| D[Return answer]
    C -->|Function call| E[Check tool name]
    E --> F[Validate arguments]
    F --> G[Check permissions and approval]
    G --> H[Execute tool]
    H --> I[Capture result or error]
    I --> J[Append tool result to context]
    J --> K{Iteration and resource limits reached?}
    K -->|No| B
    K -->|Yes| L[Stop safely and report status]
```

## One-shot tool call vs execution loop

| One-shot function calling | Agent execution loop |
|---|---|
| Model requests a tool. | Model may request tools repeatedly. |
| Application executes the requested function. | Application executes, observes, and continues. |
| Often suitable for a single lookup or calculation. | Useful for multi-step tasks. |
| Usually has a simple flow. | Requires loop limits, state handling, and stop conditions. |

## Stop conditions

An agent should not run forever. Common stop conditions include:

- The model returns a final answer.
- The user's goal has been completed.
- The application reaches its maximum number of iterations.
- A timeout or resource limit is reached.
- A required clarification or user approval is missing.
- A tool fails in a way that cannot be safely recovered from.

## Error handling

Tools can fail. For example:

| Failure | Possible handling |
|---|---|
| Invalid arguments | Reject the call and return a clear validation error. |
| Network timeout | Retry only when appropriate and within a limit. |
| Authentication failure | Stop and request that credentials or permissions be fixed. |
| Rate limit | Wait or stop according to the service's retry guidance. |
| Service unavailable | Report the failure or use an approved alternative. |
| Unexpected result format | Validate the response and avoid pretending it is valid. |

Do not blindly retry operations that may create side effects, such as placing an order, sending an email, or making a payment. Use idempotency controls or require confirmation where appropriate.

## Essential safeguards

| Safeguard | Why it matters |
|---|---|
| Maximum iterations | Prevents an endless loop. |
| Timeouts | Prevents a tool or request from running indefinitely. |
| Argument validation | Prevents malformed or unexpected input. |
| Tool allowlist | Restricts which functions the model can request. |
| Permissions | Ensures the user/application is authorized to act. |
| Approval gates | Requires confirmation for sensitive or irreversible actions. |
| Error handling | Makes failures explicit and recoverable where safe. |
| Logging | Makes actions and failures auditable. |

---

# 8. 13.7 – Building Your First AI Agent

## Project objective

Build a small **Personal AI Assistant Agent** using Python and Gemini.

The agent will support two tools:

1. `get_weather(city)` – returns sample weather data.
2. `calculate(a, b, operation)` – performs a basic arithmetic operation.

The model can decide when one of these tools is useful. Python executes the selected function and sends the result back to Gemini.

> **Important implementation note:** This is an educational function-calling pattern, not a claim that the code has been executed or verified against every version of the Gemini SDK. Gemini SDK interfaces and model availability can change. Keep `gemini-3.5-flash-lite` as the model name for this learning series, but confirm that it is available to your API project. If your installed SDK exposes a different response or function-calling interface, adjust the integration to the documentation for that installed version.

## 8.1 Project structure

```text
13_AI_Agents/
└── 05_first_ai_agent/
    ├── main.py
    ├── agent.py
    ├── tools.py
    ├── requirements.txt
    └── .env
```

Responsibilities:

- `main.py`: Gets input from the user and starts the agent.
- `agent.py`: Communicates with Gemini and manages tool calls.
- `tools.py`: Contains the Python functions that the agent is allowed to use.
- `requirements.txt`: Lists project dependencies.
- `.env`: Stores the API key outside the source code.

## 8.2 Install dependencies

Create `requirements.txt`:

```text
google-genai
python-dotenv
```

Install:

```powershell
pip install -r requirements.txt
```

## 8.3 Configure the API key

Create `.env`:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Do not commit `.env` to Git. Add it to `.gitignore`:

```text
.env
venv/
__pycache__/
```

## 8.4 Create `tools.py`

```python
# tools.py
# This file contains the real Python functions that the application
# allows the AI agent to use.

# Sample weather data.
# This is static demonstration data, NOT live weather information.
WEATHER_DATA = {
    "mumbai": {
        "temperature": 28,
        "condition": "Rainy",
        "humidity": 80
    },
    "delhi": {
        "temperature": 32,
        "condition": "Sunny",
        "humidity": 10
    },
    "bangalore": {
        "temperature": 24,
        "condition": "Cloudy",
        "humidity": 30
    }
}


def get_weather(city: str) -> dict:
    """
    Return sample weather information for a supported city.

    The function receives a city name, normalizes it, and looks
    for a matching entry in WEATHER_DATA.
    """

    city_key = city.strip().lower()

    if city_key not in WEATHER_DATA:
        return {
            "success": False,
            "message": f"Weather data is not available for {city}."
        }

    return {
        "success": True,
        "city": city.title(),
        **WEATHER_DATA[city_key]
    }


def calculate(a: float, b: float, operation: str) -> dict:
    """
    Perform a basic arithmetic operation.

    The application, not the language model, performs the calculation.
    """

    operation = operation.strip().lower()

    if operation == "add":
        result = a + b

    elif operation == "subtract":
        result = a - b

    elif operation == "multiply":
        result = a * b

    elif operation == "divide":
        if b == 0:
            return {
                "success": False,
                "message": "Division by zero is not allowed."
            }

        result = a / b

    else:
        return {
            "success": False,
            "message": (
                "Unsupported operation. Use add, subtract, "
                "multiply, or divide."
            )
        }

    return {
        "success": True,
        "a": a,
        "b": b,
        "operation": operation,
        "result": result
    }
```

## 8.5 Understand the tools

A tool has two important parts:

1. **Declaration/schema:** Describes the function name, parameters, and expected parameter types to the model.
2. **Implementation:** The actual Python function that performs the work.

The model uses the declaration to decide whether to request a tool. Your application maps the requested function name to a Python implementation and executes it.

The model does not execute the Python function by itself.

## 8.6 Create `agent.py`

The following is a teaching-oriented controller outline using the Google Gen AI Python SDK's function-calling concepts. SDK versions can differ, so verify the exact `GenerateContentConfig`, function-call response, and function-response content conventions against the version installed in your environment before running it.

```python
# agent.py

import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import get_weather, calculate


# Load environment variables from the .env file.
load_dotenv()

# Read the API key without hardcoding it in the source code.
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY was not found. Add it to your .env file."
    )


# Create the Gemini client.
client = genai.Client(api_key=api_key)

# Keep the model choice consistent with this learning series.
MODEL_NAME = "gemini-3.5-flash-lite"

# Limit the number of tool/model cycles so the agent cannot loop forever.
MAX_ITERATIONS = 5


# Map the tool names that Gemini may request to Python functions.
# Only functions in this registry are executable by this application.
AVAILABLE_TOOLS = {
    "get_weather": get_weather,
    "calculate": calculate
}


# Describe the functions to Gemini.
# These declarations tell the model what tools exist and what
# arguments each tool expects.
TOOL_DECLARATIONS = [
    {
        "name": "get_weather",
        "description": (
            "Get sample weather information for a supported city. "
            "This tool uses demonstration data, not live weather."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "city": {
                    "type": "STRING",
                    "description": "The city name, for example Mumbai."
                }
            },
            "required": ["city"]
        }
    },
    {
        "name": "calculate",
        "description": "Perform a basic arithmetic calculation.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "a": {
                    "type": "NUMBER",
                    "description": "The first number."
                },
                "b": {
                    "type": "NUMBER",
                    "description": "The second number."
                },
                "operation": {
                    "type": "STRING",
                    "enum": ["add", "subtract", "multiply", "divide"],
                    "description": "The arithmetic operation."
                }
            },
            "required": ["a", "b", "operation"]
        }
    }
]


class AIAgent:

    def __init__(self):
        # Keep the conversation history for this agent session.
        self.history = []

        # Define the tool configuration.
        # In SDK versions supporting automatic function calling,
        # disable it here when you want to demonstrate manual execution.
        self.config = types.GenerateContentConfig(
            tools=[
                types.Tool(
                    function_declarations=TOOL_DECLARATIONS
                )
            ],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            )
        )

    def run(self, user_message: str) -> str:
        """
        Run the agent loop for one user request.

        Each iteration asks Gemini what should happen next.
        If Gemini requests a tool, this application validates and
        executes it, then returns the result to Gemini.
        """

        # Add the user's latest request to the conversation.
        self.history.append(
            types.Content(
                role="user",
                parts=[types.Part(text=user_message)]
            )
        )

        for iteration in range(MAX_ITERATIONS):

            print(f"\\n[AGENT] Iteration {iteration + 1}")

            # Ask Gemini to respond or request a tool.
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=self.history,
                config=self.config
            )

            # A function call means Gemini wants the application
            # to execute one of the declared functions.
            function_calls = response.function_calls

            if not function_calls:
                # No function call: treat the model response as final.
                final_text = response.text or (
                    "The model did not return a text response."
                )

                self.history.append(
                    types.Content(
                        role="model",
                        parts=[types.Part(text=final_text)]
                    )
                )

                return final_text

            # Preserve the model's function-call content in the
            # conversation so the function result can be associated
            # with the request.
            if response.candidates:
                model_content = response.candidates[0].content
                if model_content:
                    self.history.append(model_content)

            function_response_parts = []

            for function_call in function_calls:

                tool_name = function_call.name
                tool_args = function_call.args or {}

                print(f"[AGENT] Requested tool: {tool_name}")
                print(f"[AGENT] Arguments: {tool_args}")

                # Security boundary: never execute an arbitrary name.
                if tool_name not in AVAILABLE_TOOLS:
                    tool_result = {
                        "success": False,
                        "message": f"Tool '{tool_name}' is not allowed."
                    }

                else:
                    try:
                        # Execute only a function in the allowlisted registry.
                        tool_function = AVAILABLE_TOOLS[tool_name]

                        # In a production application, validate argument
                        # types, ranges, permissions, and user approval
                        # before executing the function.
                        tool_result = tool_function(**tool_args)

                    except TypeError as error:
                        # Handles missing or unexpected function arguments.
                        tool_result = {
                            "success": False,
                            "message": f"Invalid tool arguments: {error}"
                        }

                    except Exception as error:
                        # Convert unexpected tool failures into an explicit
                        # result instead of crashing the whole agent loop.
                        tool_result = {
                            "success": False,
                            "message": f"Tool execution failed: {error}"
                        }

                print(f"[AGENT] Tool result: {tool_result}")

                # Send the function result back to Gemini.
                function_response_parts.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response={"result": tool_result}
                    )
                )

            # Append all tool results so Gemini can observe them
            # and decide whether another action is necessary.
            self.history.append(
                types.Content(
                    role="user",
                    parts=function_response_parts
                )
            )

        return (
            "I reached the maximum number of agent iterations. "
            "Please simplify the request or try again."
        )
```

### SDK compatibility checklist

Before running the example, verify these details for your installed `google-genai` version:

- Whether `types.Tool(function_declarations=...)` accepts the declaration format shown.
- Whether the model supports the configured function declarations.
- Whether `response.function_calls` is available in the response object.
- Whether `types.Part.from_function_response(...)` and the conversation role format match the SDK version.
- Whether the requested model name is enabled for your API project.

If your SDK version differs, update the integration layer rather than changing the agent's core concepts. Do not expose your API key in logs or source control.

## 8.7 Create `main.py`

```python
# main.py

from agent import AIAgent


def main():

    print("=" * 55)
    print("             PERSONAL AI AGENT")
    print("=" * 55)

    # Create one agent instance for this interactive session.
    agent = AIAgent()

    while True:

        user_input = input(
            "\\nYou: "
        ).strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Agent: Goodbye!")
            break

        if not user_input:
            continue

        try:
            # Pass the user's request to the agent controller.
            answer = agent.run(user_input)

            print("\\nAgent:", answer)

        except Exception as error:
            print("\\nApplication error:", error)


if __name__ == "__main__":
    main()
```

## 8.8 Run the project

From the project directory:

```powershell
python main.py
```

## 8.9 Try these test prompts

| User prompt | Expected agent behavior |
|---|---|
| `What is the weather in Mumbai?` | Request `get_weather` with Mumbai, then explain the returned sample data. |
| `What is 25 multiplied by 8?` | Request `calculate` with 25, 8, and multiply. |
| `What is 100 divided by 4?` | Request `calculate` with 100, 4, and divide. |
| `What is the weather in Delhi and what is 10 plus 20?` | The model may request both tools, depending on its function-calling behavior. |
| `What is the weather in Pune?` | The tool should return a clear unavailable-data result because Pune is not in the sample dictionary. |

The exact wording and number of tool calls are model-dependent. The expected behavior is illustrative, not a guaranteed transcript.

## 8.10 What happens internally?

Example request:

> What is 25 multiplied by 8?

```mermaid
sequenceDiagram
    participant U as User
    participant M as main.py
    participant A as agent.py
    participant G as Gemini
    participant T as tools.py

    U->>M: What is 25 multiplied by 8?
    M->>A: run(user_message)
    A->>G: Send request and tool declarations
    G-->>A: Function call: calculate(25, 8, multiply)
    A->>A: Validate tool name and arguments
    A->>T: calculate(25, 8, multiply)
    T-->>A: Result: 200
    A->>G: Send function result
    G-->>A: Final natural-language response
    A-->>M: Return final text
    M-->>U: Display answer
```

### Execution breakdown

| Step | Component | Responsibility |
|---:|---|---|
| 1 | `main.py` | Reads the user's prompt. |
| 2 | `agent.py` | Sends the prompt and tool declarations to Gemini. |
| 3 | Gemini | Determines that a calculation tool is appropriate. |
| 4 | Gemini | Returns a structured function-call request. |
| 5 | `agent.py` | Checks the tool name and arguments. |
| 6 | `tools.py` | Executes the actual calculation. |
| 7 | `agent.py` | Sends the function result back to Gemini. |
| 8 | Gemini | Generates a user-facing response. |
| 9 | `main.py` | Displays the response. |

## 8.11 What makes this an agent?

This small project demonstrates several agent building blocks:

- A user-defined goal.
- An LLM that interprets the request.
- A set of available tools.
- Model-driven tool selection.
- Application-controlled tool execution.
- Tool-result observation.
- A loop that can continue after tool execution.
- A maximum iteration limit.

It is a basic, bounded tool-using agent. It is not yet a production-grade autonomous agent: it has no live weather integration, durable memory, sophisticated planner, authentication system, monitoring, or approval workflow.

---

# 9. End-to-End Architecture and Execution Flow

The following diagram combines the main concepts from this chapter.

```mermaid
flowchart TD
    U[User] --> G[Goal / Request]
    G --> C[Agent Controller]
    C --> X[Context and Instructions]
    X --> L[LLM]
    L --> D{Choose next step}
    D -->|Answer directly| R[Final Response]
    D -->|Need more information| Q[Ask clarification]
    D -->|Use a tool| S[Select tool]
    S --> V[Validate name, arguments, and permissions]
    V --> T[Execute Python function or external service]
    T --> O[Observe result or error]
    O --> C
    C --> Z{Goal complete or stop limit reached?}
    Z -->|No| L
    Z -->|Yes| R
    Q --> U
    R --> U
```

## Complete mental model

Remember these responsibilities:

- **LLM:** Interprets language and proposes responses or actions.
- **Agent controller:** Orchestrates the process.
- **Planner:** Helps break complex goals into steps.
- **Tool schema:** Describes available functions to the model.
- **Tool implementation:** Performs the actual work.
- **Observation:** Supplies the result or error to the agent.
- **Guardrails:** Control what the agent is allowed to do and when it must stop.

---

# 10. Important Concepts and Common Misunderstandings

## 10.1 An LLM is not the whole agent

The LLM is one component. The agent also needs application logic, tools, context, and an execution strategy.

## 10.2 Function calling is not function execution

A function-call response is a structured request from the model. Your application must validate and execute the corresponding function.

## 10.3 Tool results must be returned to the model

After a tool runs, the agent should send the result back in the expected function-response format. Otherwise, the model cannot reliably use that observation in its next response.

## 10.4 Memory and conversation history are different

- **Conversation history** is the sequence of messages in a session.
- **Memory** is information retained or retrieved for use beyond the immediate message sequence.

A project can have conversation history without durable memory. Memory design should include relevance, privacy, retention, and deletion controls.

## 10.5 More autonomy requires more safeguards

An agent that can only calculate a number has limited impact. An agent that can send messages, update customer records, or make purchases needs stronger permissions, confirmation, auditing, and recovery controls.

## 10.6 Not every task needs an agent

Use a normal function or deterministic workflow when the steps are fixed and predictable. Use an agent when flexible interpretation, action selection, or adaptation provides real value.

---

# 11. Quick Revision

| Question | Short answer |
|---|---|
| What is an AI agent? | A system that works toward a goal by selecting actions, using capabilities, and observing outcomes. |
| What is an LLM? | A model that understands and generates language. |
| What is an AI assistant? | A user-facing application that helps users, often using an LLM. |
| What is planning? | Breaking a goal into steps. |
| What is decision-making? | Choosing the next appropriate action. |
| What is a tool? | An external or application-provided capability the agent can request. |
| Who executes a tool? | The application or tool runtime, not the LLM itself. |
| What is observation? | The result or error returned after an action. |
| What is an execution loop? | Repeating model decisions and tool actions until a stop condition is met. |
| Why set iteration limits? | To prevent endless execution and control cost and resources. |

## Five ideas to remember

1. An agent is goal-oriented.
2. An LLM can be the agent's language and decision component, but it is not the entire system.
3. The model can request tools; the application validates and executes them.
4. Tool results become observations that guide the next step.
5. Safe agents need clear limits, permissions, error handling, and stop conditions.

---

# 12. Knowledge Check

Try answering these questions without looking at the earlier sections.

1. What is the main difference between an LLM and an AI agent?
2. Can an AI assistant use agentic capabilities?
3. What is the responsibility of an agent controller?
4. Why does an agent need a goal?
5. What is the difference between planning and decision-making?
6. Does a function-call request mean that Python has already executed the function?
7. Why should the tool result be returned to the model?
8. What is the purpose of an execution loop?
9. Name three safeguards that should be used in an agent.
10. When is a deterministic workflow preferable to an agent?

## Suggested answers

1. An LLM generates language; an agent is a larger system that works toward goals using decisions, actions, and observations.
2. Yes. An assistant can provide the user interface for an agentic workflow.
3. It coordinates model calls, tool execution, context, limits, and the overall workflow.
4. A goal defines the desired outcome and helps the system decide what steps are relevant.
5. Planning creates or updates a sequence of steps; decision-making selects the next action.
6. No. The application must validate and execute the requested function.
7. The model needs the result as context to produce an informed response or choose another action.
8. It allows the agent to perform multiple steps and adapt based on observations.
9. Examples: iteration limits, timeouts, argument validation, tool allowlists, permission checks, and approval gates.
10. When the task has fixed, predictable steps and does not benefit from flexible model-driven decisions.

---

# 13. Learning Outcomes and What Comes Next

After completing this chapter, you should be able to:

- Explain what an AI agent is.
- Distinguish an LLM, an AI assistant, and an AI agent.
- Identify the major components of an agent architecture.
- Explain goals, planning, execution, and decision-making.
- Describe the agent execution loop.
- Explain the difference between a function-call request and actual tool execution.
- Build a small Gemini-powered Python agent with an allowlisted set of tools.
- Identify basic safeguards required for reliable tool execution.

## Suggested next topics

A natural continuation of this learning track is:

1. **Agent Memory:** Conversation state, short-term context, and durable memory.
2. **Advanced Planning:** Task decomposition, replanning, and handling dependencies.
3. **Tool Selection and Execution:** Schemas, validation, multiple tools, and robust error handling.
4. **RAG for Agents:** Retrieving relevant information from documents and knowledge bases.
5. **Multi-Agent Systems:** Delegating work between specialized agents.
6. **Agent Evaluation and Observability:** Testing decisions, tool calls, success rates, and failures.
7. **Agent Safety and Deployment:** Permissions, human approval, secrets, monitoring, and production controls.

---

## Final Chapter Summary

An AI agent is more than a prompt sent to an LLM. It is a controlled software system that combines a model with goals, instructions, context, tools, application logic, and an execution loop.

The key execution pattern is:

```text
User Goal
   |
   v
Understand the request
   |
   v
Choose the next action
   |
   v
Validate the action
   |
   v
Execute a tool if needed
   |
   v
Observe the result
   |
   +------> Continue when necessary
   |
   v
Return the final response
```

**Core takeaway:** The LLM proposes; the application controls and executes; the agent uses the resulting observations to move toward the user's goal.
"""
path = Path("/mnt/data/Chapter_13_Introduction_to_AI_Agents_Complete_Summary.md")
path.write_text(content, encoding="utf-8")
print(f"Created: {path}")
print(f"Size: {path.stat().st_size:,} bytes")
