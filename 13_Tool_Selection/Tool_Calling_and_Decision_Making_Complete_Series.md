# Tool Calling and Decision Making --- Complete Series

> **Purpose:** A practical, beginner-friendly reference for
> understanding how an LLM decides to use tools, how Python executes
> those tools, and how the result returns to the model.
>
> **Primary stack:** Python, Google Gen AI SDK, Gemini
> (`gemini-3.5-flash-lite` as the learning model configured for this
> series), external APIs, and a Windows/PowerShell development
> environment.
>
> **Project workspace:**
> `E:\ai_series\Mini Project-Gemini Weather AI Assistant`

------------------------------------------------------------------------

## Table of contents

1.  [Learning objectives](#1-learning-objectives)
2.  [The big picture: what tool calling
    means](#2-the-big-picture-what-tool-calling-means)
3.  [Architecture overview](#3-architecture-overview)
4.  [Chapter 1 --- From normal LLM responses to tool
    calling](#4-chapter-1--from-normal-llm-responses-to-tool-calling)
5.  [Chapter 2 --- Function declarations and tool
    schemas](#5-chapter-2--function-declarations-and-tool-schemas)
6.  [Chapter 3 --- Understanding a function-call
    response](#6-chapter-3--understanding-a-function-call-response)
7.  [Chapter 4 --- External API
    integration](#7-chapter-4--external-api-integration)
8.  [Chapter 5 --- Tool selection and decision
    making](#8-chapter-5--tool-selection-and-decision-making)
9.  [Chapter 6 --- Tool registry and
    execution](#9-chapter-6--tool-registry-and-execution)
10. [Chapter 7 --- Returning tool results to
    Gemini](#10-chapter-7--returning-tool-results-to-gemini)
11. [Chapter 8 --- Validation, errors, and safe
    execution](#11-chapter-8--validation-errors-and-safe-execution)
12. [Chapter 9 --- Complete Gemini Weather Assistant
    walkthrough](#12-chapter-9--complete-gemini-weather-assistant-walkthrough)
13. [Chapter 10 --- Multi-tool decision
    architecture](#13-chapter-10--multi-tool-decision-architecture)
14. [Chapter 11 --- Testing, debugging, and
    observability](#14-chapter-11--testing-debugging-and-observability)
15. [Chapter 12 --- Exercises and next
    steps](#15-chapter-12--exercises-and-next-steps)
16. [Key terms](#16-key-terms)
17. [Final mental model](#17-final-mental-model)

------------------------------------------------------------------------

## 1. Learning objectives

By the end of this series, you should be able to:

-   Explain the difference between a normal model response and a
    function-call request.
-   Describe how a tool declaration tells Gemini which functions are
    available.
-   Understand why Gemini chooses a tool but does not execute your local
    Python function.
-   Read the function name and arguments returned by the model.
-   Connect a Python function to an external REST API.
-   Build a tool registry that maps model-requested names to approved
    Python functions.
-   Validate arguments before execution.
-   Return success and error results to Gemini in the expected
    function-response format.
-   Understand the full request → decision → execution → result →
    final-answer cycle.
-   Extend one-tool examples into a controlled multi-tool assistant.

### The most important separation

  Responsibility                             Owner
  ------------------------------------------ --------------------
  Understand the user's request              Gemini
  Decide whether a tool is needed            Gemini
  Select an available function               Gemini
  Produce structured function arguments      Gemini
  Verify the requested function is allowed   Python application
  Execute the actual function                Python application
  Call an external API or service            Python application
  Return the function result                 Python application
  Explain the result to the user             Gemini

**Remember:** Gemini proposes a function call. Your application decides
whether to execute it and performs the actual work.

------------------------------------------------------------------------

## 2. The big picture: what tool calling means

A language model normally generates text. Tool calling adds a structured
hand-off mechanism: the model can ask the application to run one of the
functions that the application has declared as available.

For example, a user asks:

> What is the current weather in Mumbai?

The model may determine that current weather requires live data and
request:

``` python
get_weather(city="Mumbai")
```

The model does not directly run this Python function. Your application
receives the request, validates it, calls the weather service, and sends
the result back to Gemini. Gemini then writes a natural-language answer.

### Normal LLM flow

``` mermaid
flowchart TD
    U[User asks a question] --> A[Application sends prompt to Gemini]
    A --> M[Gemini generates text]
    M --> R[Application displays response]
```

### Tool-calling flow

``` mermaid
flowchart TD
    U[User asks a question] --> A[Python application]
    A --> G[Gemini receives prompt and tool declarations]
    G --> D{Does the task require a tool?}
    D -->|No| F[Gemini returns normal text]
    D -->|Yes| C[Gemini returns function name and arguments]
    C --> V[Python validates the request]
    V --> X[Python executes approved function]
    X --> E[Python receives tool result]
    E --> B[Application sends function response to Gemini]
    B --> G2[Gemini generates final answer]
    F --> R[Display answer]
    G2 --> R
```

The model's function-call response is a structured instruction to the
host application, not proof that the function has already run.

------------------------------------------------------------------------

## 3. Architecture overview

### 3.1 Logical components

``` mermaid
flowchart TB
    subgraph Client
        USER[User / Console]
    end

    subgraph Application["Python application — trusted execution boundary"]
        ORCH[Orchestrator]
        DECL[Tool declarations / schemas]
        PARSE[Function-call parser]
        VALIDATE[Argument validation]
        REG[Tool registry]
        EXEC[Tool executor]
        FORMAT[Function-response formatter]
    end

    subgraph Model["Gemini"]
        REASON[Understand request and choose tool]
        FINAL[Generate final response]
    end

    subgraph External["External systems"]
        API[Weather API / REST API]
        DB[(Database or internal service)]
    end

    USER --> ORCH
    ORCH --> DECL
    DECL --> REASON
    ORCH <--> REASON
    REASON --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> REG
    REG --> EXEC
    EXEC --> API
    EXEC --> DB
    API --> FORMAT
    DB --> FORMAT
    FORMAT --> REASON
    REASON --> FINAL
    FINAL --> ORCH
    ORCH --> USER
```

### 3.2 Component responsibilities

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  User interface                      Collects the user prompt and
                                      displays the answer

  Orchestrator                        Coordinates model requests, tool
                                      execution, and follow-up requests

  Tool declaration                    Describes function names,
                                      descriptions, parameters, and types

  Gemini                              Reasons about the request and
                                      chooses whether/which tool to call

  Function-call parser                Reads the structured function-call
                                      object

  Validator                           Checks required values, types,
                                      ranges, and allowed inputs

  Tool registry                       Maps approved function names to
                                      Python callables

  Tool executor                       Invokes the selected callable

  External service                    Provides live data or performs an
                                      external operation

  Function-response formatter         Packages the result for the model

  Final response generator            Turns tool output into a
                                      user-friendly answer
  -----------------------------------------------------------------------

### 3.3 Trust boundary

Gemini's output is model-generated input. Treat function names and
arguments as untrusted until checked by the application.

-   Never execute arbitrary code or a function name using `eval()`.
-   Never expose every Python function automatically.
-   Use an explicit allow-listed registry.
-   Validate arguments and enforce business rules.
-   Keep API keys in environment variables.
-   Apply timeouts and sensible limits to external calls.
-   Require confirmation for consequential actions such as payments,
    deletion, or sending messages.

------------------------------------------------------------------------

## 4. Chapter 1 --- From normal LLM responses to tool calling

### Concept

A normal prompt asks Gemini to answer from the information available to
it. A tool-enabled prompt gives Gemini descriptions of functions that
the application is prepared to execute.

A model may answer a general question directly:

> Explain what humidity means.

It may request a tool for a live-data question:

> What is the current humidity in Mumbai?

The decision depends on the request, available tools, and tool
descriptions. It is not a guarantee that every live-data question will
always produce a tool call.

### Important distinction

  -----------------------------------------------------------------------
  Normal response                     Function-call response
  ----------------------------------- -----------------------------------
  Contains user-facing text           Contains a structured function
                                      request

  Application can display it          Application must inspect and handle
                                      it

  No local function execution is      Still does not mean the function
  implied                             has executed

  Often completes the turn            Usually requires a tool result and
                                      another model request
  -----------------------------------------------------------------------

### Learning checkpoint

You should be able to explain why asking Gemini to "check the weather"
is not the same as giving Gemini access to a weather API. The
application must implement and expose the function.

------------------------------------------------------------------------

## 5. Chapter 2 --- Function declarations and tool schemas

A function declaration is a description of a capability. It tells
Gemini:

-   The function's name.
-   What the function does.
-   Which arguments it accepts.
-   The data type of each argument.
-   Which arguments are required.

Example using the Google Gen AI Python SDK style:

``` python
from google.genai import types

get_weather_declaration = types.FunctionDeclaration(
    name="get_weather",
    description="Get current weather information for a city.",
    parameters={
        "type": "OBJECT",
        "properties": {
            "city": {
                "type": "STRING",
                "description": "The city whose current weather is requested."
            }
        },
        "required": ["city"]
    }
)

weather_tool = types.Tool(
    function_declarations=[get_weather_declaration]
)
```

The declaration does not contain the implementation of `get_weather`. It
is the model-facing contract.

### Declaration versus implementation

``` python
# Declaration: tells Gemini what it may request.
# Implementation: Python code that actually performs the work.

def get_weather(city: str):
    # Actual API integration belongs here.
    pass
```

### Schema design principles

1.  Choose clear, descriptive function names.
2.  Describe the function's outcome, not just its name.
3.  Use specific parameter descriptions.
4.  Mark mandatory arguments as required.
5.  Keep the schema narrow and unambiguous.
6.  Do not expose sensitive or unnecessary parameters.

### Learning checkpoint

If Gemini requests `get_weather` with `city="Mumbai"`, the declaration
explains what the request means. Your Python application still needs an
implementation and an execution path.

------------------------------------------------------------------------

## 6. Chapter 3 --- Understanding a function-call response

When Gemini decides to call a tool, the response can contain one or more
structured function calls.

Conceptual example:

``` text
Function requested: get_weather
Arguments: {"city": "Mumbai"}
```

With the SDK, inspect the response's function calls rather than trying
to parse a natural-language sentence:

``` python
response = client.models.generate_content(
    model=MODEL,
    contents=user_prompt,
    config=types.GenerateContentConfig(
        tools=[weather_tool]
    )
)

function_calls = response.function_calls

if function_calls:
    for function_call in function_calls:
        print("Function name:", function_call.name)
        print("Arguments:", function_call.args)
else:
    print("Normal response:", response.text)
```

### What the application must inspect

-   Is there a function call?
-   What is its exact name?
-   What arguments did Gemini provide?
-   Is the requested function in the allow-list?
-   Are the arguments valid and safe?

Do not assume that `response.text` is the only meaningful part of a
tool-enabled response. A function call is structured response data.

### Conceptual response object

``` text
Gemini response
    ├── text (may be absent for a function-call turn)
    └── function_calls
          ├── name: get_weather
          └── args
                └── city: Mumbai
```

The exact SDK object shape can vary by SDK version. Follow the installed
Google Gen AI SDK's current types and examples.

------------------------------------------------------------------------

## 7. Chapter 4 --- External API integration

A tool often acts as a bridge between Gemini and an external system.

For the weather project:

1.  Receive a city name.
2.  Resolve the city to geographic coordinates.
3.  Request current weather for those coordinates.
4.  Parse the API response.
5.  Return a compact, predictable Python dictionary.

### Weather integration architecture

``` mermaid
flowchart TD
    A[get_weather city] --> B[Validate city]
    B --> C[Geocoding API]
    C --> D{City found?}
    D -->|No| E[Return controlled error]
    D -->|Yes| F[Read latitude and longitude]
    F --> G[Weather API]
    G --> H[Extract current conditions]
    H --> I[Return structured dictionary]
```

### Example implementation pattern

This is an illustrative implementation pattern. Match endpoint
parameters and response fields to the weather provider's current
documentation.

``` python
import requests

def get_weather(city: str) -> dict:
    """Retrieve current weather for a city using external HTTP APIs."""

    city = city.strip()

    if not city:
        return {"ok": False, "error": "City is required."}

    # Step 1: Convert the city name into latitude and longitude.
    geo_response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=10
    )
    geo_response.raise_for_status()
    geo_data = geo_response.json()

    results = geo_data.get("results", [])
    if not results:
        return {"ok": False, "error": f"No location found for {city}."}

    location = results[0]
    latitude = location["latitude"]
    longitude = location["longitude"]

    # Step 2: Request current weather for the resolved coordinates.
    weather_response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m",
            "timezone": "auto"
        },
        timeout=10
    )
    weather_response.raise_for_status()
    weather_data = weather_response.json()

    current = weather_data.get("current", {})

    # Step 3: Return a small, predictable result for Gemini.
    return {
        "ok": True,
        "city": location.get("name", city),
        "country": location.get("country"),
        "temperature_c": current.get("temperature_2m"),
        "feels_like_c": current.get("apparent_temperature"),
        "humidity_percent": current.get("relative_humidity_2m"),
        "wind_speed_kmh": current.get("wind_speed_10m")
    }
```

### Why return a dictionary?

Structured results are easier to validate, test, log, and pass back to
Gemini than a long, manually formatted paragraph.

### External API responsibilities

-   Handle network timeouts.
-   Check HTTP status codes.
-   Handle missing or unexpected fields.
-   Avoid logging secrets.
-   Keep the returned data concise.
-   Distinguish "not found" from "service unavailable."

------------------------------------------------------------------------

## 8. Chapter 5 --- Tool selection and decision making

This chapter moves from one declared function to a model that can choose
among multiple tools.

Imagine the application exposes:

-   `calculate`: perform a supported arithmetic operation.
-   `analyze_text`: inspect text and return a summary or basic analysis.

Example user requests:

  -----------------------------------------------------------------------
  User request                        Suitable tool
  ----------------------------------- -----------------------------------
  "Add 50 and 30."                    `calculate`

  "Divide 250 by 5."                  `calculate`

  "Analyze this paragraph."           `analyze_text`

  "What does tool calling mean?"      Possibly no tool; Gemini can answer
                                      directly
  -----------------------------------------------------------------------

The model uses the prompt and tool descriptions to decide which function
is relevant. The application must still enforce the allow-list and
validation.

### Decision architecture

``` mermaid
flowchart TD
    U[User query] --> G[Gemini receives query and available tools]
    G --> D{Select an action}
    D -->|Arithmetic request| C[Request calculate]
    D -->|Text analysis request| T[Request analyze_text]
    D -->|No tool required| N[Return normal text]
    C --> P[Python receives function call]
    T --> P
    P --> V[Validate function name and arguments]
    V --> R[Resolve through tool registry]
    R --> X[Execute selected function]
    X --> O[Return function result to Gemini]
    O --> F[Gemini produces final response]
    N --> A[Application displays response]
    F --> A
```

### Tool selection is not execution

The model's choice is a recommendation/request. Python remains
responsible for the actual operation.

### Example tool registry

``` python
def calculate(a: float, b: float, operation: str) -> dict:
    if operation == "add":
        result = a + b
    elif operation == "subtract":
        result = a - b
    elif operation == "multiply":
        result = a * b
    elif operation == "divide":
        if b == 0:
            return {"ok": False, "error": "Cannot divide by zero."}
        result = a / b
    else:
        return {"ok": False, "error": "Unsupported operation."}

    return {"ok": True, "result": result}


def analyze_text(text: str) -> dict:
    cleaned = text.strip()

    if not cleaned:
        return {"ok": False, "error": "Text cannot be empty."}

    words = cleaned.split()

    return {
        "ok": True,
        "word_count": len(words),
        "character_count": len(cleaned),
        "preview": cleaned[:120]
    }


tool_registry = {
    "calculate": calculate,
    "analyze_text": analyze_text
}
```

### Learning checkpoint

Given a user query and a set of declared tools, explain:

1.  Why a particular tool is relevant.
2.  Why Gemini may answer without a tool.
3.  Why the application must check the requested function name.
4.  Why the tool's arguments must be validated before invocation.

------------------------------------------------------------------------

## 9. Chapter 6 --- Tool registry and execution

A tool registry is an explicit mapping between function names and Python
functions.

``` python
tool_registry = {
    "calculate": calculate,
    "analyze_text": analyze_text,
    "get_weather": get_weather
}
```

The registry provides a controlled dispatch mechanism.

### Safe execution pattern

``` python
def execute_tool(function_name: str, arguments: dict):
    """Execute only functions explicitly registered by the application."""

    function = tool_registry.get(function_name)

    if function is None:
        return {
            "ok": False,
            "error": f"Tool '{function_name}' is not available."
        }

    if not isinstance(arguments, dict):
        return {
            "ok": False,
            "error": "Tool arguments must be an object."
        }

    try:
        # The function name is resolved from the allow-listed registry.
        # It is never evaluated as arbitrary Python code.
        result = function(**arguments)
        return result

    except TypeError:
        # Usually indicates missing, unexpected, or incorrectly named arguments.
        return {
            "ok": False,
            "error": "The tool arguments did not match the function signature."
        }

    except Exception:
        # Log technical details securely in a real application.
        return {
            "ok": False,
            "error": "The tool could not complete the request."
        }
```

### Execution sequence

``` mermaid
sequenceDiagram
    participant U as User
    participant G as Gemini
    participant A as Python application
    participant R as Tool registry
    participant T as Tool function
    U->>A: Submit request
    A->>G: Prompt + tool declarations
    G-->>A: Function name + arguments
    A->>A: Validate name and arguments
    A->>R: Resolve function name
    R-->>A: Approved callable
    A->>T: Invoke callable
    T-->>A: Result or controlled error
    A->>G: Function response
    G-->>A: Final natural-language answer
    A-->>U: Display answer
```

### Why not use `eval()`?

`eval()` executes Python expressions. A model-generated string must
never be treated as arbitrary executable code. An explicit dictionary
lookup is predictable and restricts execution to functions that the
application intentionally exposes.

### Important limitation of the simple example

The `execute_tool` function above demonstrates dispatch. A production
implementation should validate each tool's exact argument schema,
enforce per-tool authorization, and distinguish expected business errors
from unexpected internal errors.

------------------------------------------------------------------------

## 10. Chapter 7 --- Returning tool results to Gemini

After Python executes the function, the application must send the result
back to Gemini as a function response. This lets Gemini use the actual
tool output to formulate the answer.

Conceptually:

``` text
Function call:
    get_weather(city="Mumbai")

Python tool result:
    {
        "ok": true,
        "city": "Mumbai",
        "temperature_c": 29,
        "humidity_percent": 70
    }

Function response:
    name = "get_weather"
    response = { ...tool result... }

Gemini:
    "The current temperature in Mumbai is 29°C..."
```

### SDK-style response hand-off

The following illustrates the common Google Gen AI SDK pattern. Keep the
original model response's function-call part and pair it with the
matching function response. Confirm exact types and fields against the
SDK version installed in your environment.

``` python
from google.genai import types

function_response_part = types.Part.from_function_response(
    name=function_call.name,
    response=tool_result
)

follow_up = client.models.generate_content(
    model=MODEL,
    contents=[
        user_prompt,
        response.candidates[0].content,
        types.Content(
            role="user",
            parts=[function_response_part]
        )
    ],
    config=types.GenerateContentConfig(
        tools=[weather_tool]
    )
)

print(follow_up.text)
```

### The conceptual conversation history

``` text
1. User:
   What is the current weather in Mumbai?

2. Model:
   Call get_weather(city="Mumbai").

3. Application:
   Execute get_weather("Mumbai").

4. Tool:
   Return structured weather data.

5. Application:
   Send function response to the model.

6. Model:
   Explain the returned weather data.

7. Application:
   Display the final answer.
```

### Critical rule

Do not ask Gemini to invent or estimate the result of a tool that has
not run. Return the actual function output, including a controlled error
when execution fails.

------------------------------------------------------------------------

## 11. Chapter 8 --- Validation, errors, and safe execution

Tool calling crosses a boundary between model-generated input and
application execution. Validation is essential.

### Validation checklist

-   [ ] Requested function name exists in the registry.
-   [ ] Arguments are an object/dictionary.
-   [ ] Required arguments are present.
-   [ ] No unsupported arguments are supplied.
-   [ ] Values have the expected types.
-   [ ] Numeric values are within acceptable ranges.
-   [ ] Strings are trimmed and length-limited where appropriate.
-   [ ] External URLs and identifiers are controlled by application
    code.
-   [ ] User authorization is checked for protected operations.
-   [ ] High-impact actions require confirmation.

### Error categories

  -----------------------------------------------------------------------
  Error                   Example                 Application behavior
  ----------------------- ----------------------- -----------------------
  Unknown tool            Model requests an       Reject safely
                          unregistered name       

  Invalid arguments       Missing city or invalid Return a validation
                          number                  error

  External API error      HTTP 503                Return a controlled
                                                  service error

  Timeout                 API does not respond in Stop waiting and report
                          time                    temporary failure

  Not found               City cannot be resolved Return a useful
                                                  not-found result

  Business rule failure   Division by zero        Return a clear domain
                                                  error

  Internal exception      Unexpected programming  Log securely; return
                          error                   generic error
  -----------------------------------------------------------------------

### Recommended error result

``` python
{
    "ok": False,
    "error": {
        "code": "LOCATION_NOT_FOUND",
        "message": "No matching city was found."
    }
}
```

Use stable error codes where possible. They make logs, tests, and
model-facing explanations more consistent.

### Security principles

1.  **Least privilege:** Expose only the tools required for the task.
2.  **Allow-listing:** Resolve names through a registry.
3.  **Input validation:** Never trust model-generated arguments.
4.  **Authorization:** Check whether the current user may perform the
    operation.
5.  **Confirmation:** Require explicit user approval before irreversible
    or consequential actions.
6.  **Secrets management:** Load credentials from environment variables
    or a secret manager.
7.  **Observability:** Record tool name, duration, outcome, and a safe
    correlation ID. Avoid logging secrets or unnecessary personal data.

------------------------------------------------------------------------

## 12. Chapter 9 --- Complete Gemini Weather Assistant walkthrough

This project connects the concepts to a working use case.

### Project location

``` text
E:\ai_series\Mini Project-Gemini Weather AI Assistant
```

### Project flow

``` mermaid
flowchart TD
    A[Start Python application] --> B[Load environment variables]
    B --> C[Initialize Gemini client]
    C --> D[Define get_weather function]
    D --> E[Create FunctionDeclaration]
    E --> F[Create Tool]
    F --> G[Ask user for a weather question]
    G --> H[Send prompt and tool to Gemini]
    H --> I{Function call returned?}
    I -->|No| J[Display normal Gemini text]
    I -->|Yes| K[Read function name and arguments]
    K --> L[Check function registry]
    L --> M[Execute get_weather]
    M --> N[Geocode city]
    N --> O[Fetch current weather]
    O --> P[Build structured result]
    P --> Q[Create function response part]
    Q --> R[Send tool result back to Gemini]
    R --> S[Display final weather explanation]
    J --> T[End]
    S --> T
```

### Core files

``` text
Mini Project-Gemini Weather AI Assistant/
│
├── 01_gemini_weather.py
├── 02_gemini_weather_function_calling.py
├── .env
├── .gitignore
└── requirements.txt
```

The first script establishes the direct weather API integration. The
second introduces Gemini function calling, where Gemini chooses
`get_weather` and Python executes it.

### Environment

Example `.env`:

``` env
GEMINI_API_KEY=your_gemini_api_key
```

Example `.gitignore`:

``` gitignore
.env
.venv/
venv/
__pycache__/
*.pyc
```

Example `requirements.txt`:

``` text
google-genai
python-dotenv
requests
```

Install dependencies in the project's virtual environment:

``` powershell
pip install -r requirements.txt
```

### Function-calling script: conceptual structure

``` python
# 1. Load configuration and initialize Gemini.
# 2. Define get_weather(city).
# 3. Declare get_weather to Gemini using a function schema.
# 4. Ask the user for a weather question.
# 5. Send the prompt and tool declaration to Gemini.
# 6. Inspect response.function_calls.
# 7. If no function call exists, display normal text.
# 8. If a function call exists:
#       a. Read function name and arguments.
#       b. Resolve the name through the approved registry.
#       c. Validate arguments.
#       d. Execute the Python function.
#       e. Create Part.from_function_response(...).
#       f. Send the original model call and function result back to Gemini.
# 9. Display Gemini's final answer.
```

### Successful learning run

The series reached a successful function-calling run in which the
console showed:

``` text
Function requested!
Function name: get_weather
Arguments: {'city': 'Mumbai'}
```

Python then called the Open-Meteo geocoding and weather endpoints,
returned the weather data to Gemini, and Gemini generated the final
response.

This verifies the key end-to-end concept: Gemini selected the tool,
while Python performed the external API work.

### What this project demonstrates

-   Tool declaration.
-   Model-driven function selection.
-   Structured arguments.
-   Python-side execution.
-   External API integration.
-   Function-response hand-off.
-   Final response generation.

------------------------------------------------------------------------

## 13. Chapter 10 --- Multi-tool decision architecture

The next architectural step is to provide multiple tools and let the
model select the appropriate one.

### Example tools

  -----------------------------------------------------------------------
  Tool                                Responsibility
  ----------------------------------- -----------------------------------
  `get_weather(city)`                 Retrieve current weather

  `calculate(a, b, operation)`        Perform supported arithmetic

  `analyze_text(text)`                Return basic text analysis

  `search_knowledge(query)`           Retrieve approved knowledge from a
                                      data source
  -----------------------------------------------------------------------

### Multi-tool architecture

``` mermaid
flowchart TB
    USER[User query] --> ORCH[Application orchestrator]
    ORCH --> MODEL[Gemini decision layer]
    MODEL --> DECISION{Choose tool or answer directly}
    DECISION -->|Weather| WEATHER[get_weather]
    DECISION -->|Math| CALC[calculate]
    DECISION -->|Text| TEXT[analyze_text]
    DECISION -->|Knowledge| SEARCH[search_knowledge]
    DECISION -->|No tool| DIRECT[Direct answer]
    WEATHER --> REG[Allow-listed registry and validation]
    CALC --> REG
    TEXT --> REG
    SEARCH --> REG
    REG --> EXEC[Tool execution]
    EXEC --> RESULT[Structured tool result]
    RESULT --> MODEL2[Gemini final response]
    DIRECT --> OUTPUT[Application output]
    MODEL2 --> OUTPUT
```

### Decision-making principles

-   Give each tool a distinct responsibility.
-   Avoid overlapping descriptions that make tool choice ambiguous.
-   Keep tool inputs small and specific.
-   Return only the data required for the user's task.
-   Let the model choose among capabilities, but keep execution under
    application control.
-   Add authorization and confirmation rules independently of the
    model's decision.

### From tool calling to an agent

A single tool call is a useful building block. An agentic workflow adds
a controlled loop:

``` mermaid
flowchart TD
    U[User goal] --> P[Plan or interpret next step]
    P --> D{Need a tool?}
    D -->|No| A[Respond to user]
    D -->|Yes| T[Request a tool]
    T --> V[Validate and authorize]
    V --> X[Execute]
    X --> O[Observe tool result]
    O --> C{Goal complete?}
    C -->|No| P
    C -->|Yes| A
```

An agent loop needs limits: maximum iterations, timeouts, budget
controls, and safeguards against repeated or unsafe actions.

------------------------------------------------------------------------

## 14. Chapter 11 --- Testing, debugging, and observability

### Test each layer independently

  -----------------------------------------------------------------------
  Layer                               Test
  ----------------------------------- -----------------------------------
  External API function               Call `get_weather("Mumbai")`
                                      directly

  Declaration                         Confirm the function name and
                                      schema

  Model decision                      Ask a query that clearly requires
                                      the tool

  Parser                              Inspect returned function name and
                                      arguments

  Registry                            Test known and unknown function
                                      names

  Validator                           Test missing, malformed, and extra
                                      arguments

  Executor                            Test success and expected failure
                                      cases

  Function response                   Confirm the result is sent under
                                      the matching function name

  Final answer                        Confirm Gemini uses returned data
                                      rather than inventing values
  -----------------------------------------------------------------------

### Suggested test cases

``` text
1. Current weather in Mumbai.
2. Current weather in a valid second city.
3. Weather for an unknown city.
4. Empty city input.
5. A general question that should not need a weather tool.
6. A request that asks for arithmetic when only weather is available.
7. A simulated external API timeout.
8. An unknown function name passed to the executor.
```

### Useful debug output

``` text
========== USER QUERY ==========
What is the current weather in Mumbai?

========== GEMINI RESPONSE ==========
Function requested: get_weather
Arguments: {'city': 'Mumbai'}

========== PYTHON TOOL EXECUTION ==========
Executing get_weather...

========== TOOL RESULT ==========
{...structured weather data...}

========== GEMINI FINAL RESPONSE ==========
...natural-language answer...
```

Do not print API keys, authorization headers, or sensitive payloads.

------------------------------------------------------------------------

## 15. Chapter 12 --- Exercises and next steps

### Exercise 1 --- Understand function calling

Explain in your own words:

-   What is a function declaration?
-   What is a function call?
-   Who executes the Python function?
-   Why does Gemini need the tool result?

### Exercise 2 --- Build a calculator tool

Implement:

``` python
calculate(a, b, operation)
```

Support addition, subtraction, multiplication, and division. Handle
division by zero and unsupported operations.

Test prompts:

``` text
Please add 50 and 30 using the add function.
What is 250 divided by 5?
Subtract 15 from 100.
```

### Exercise 3 --- Build a text-analysis tool

Implement:

``` python
analyze_text(text)
```

Return word count, character count, and a short preview. Validate empty
input.

### Exercise 4 --- Combine tools

Expose `calculate` and `analyze_text` together. Test whether Gemini
selects the appropriate tool for each request and answers general
questions without unnecessary tool execution.

### Exercise 5 --- Improve the weather assistant

Add:

-   Better handling for unknown locations.
-   External API timeout handling.
-   Structured error codes.
-   Argument validation.
-   Safe logging.
-   A clear message when weather data is unavailable.

### Completion checklist

-   [ ] I understand normal model responses versus function-call
    responses.
-   [ ] I can define a function declaration and schema.
-   [ ] I can inspect `response.function_calls`.
-   [ ] I understand that Gemini selects but Python executes.
-   [ ] I can integrate an external REST API.
-   [ ] I can implement a tool registry.
-   [ ] I can validate function arguments.
-   [ ] I can return a function result to Gemini.
-   [ ] I can support more than one tool.
-   [ ] I can test error and success paths.
-   [ ] I can explain the full architecture without looking at the code.

### Suggested next learning phase

After this foundation, continue toward:

1.  Multi-step agent loops and stopping conditions.
2.  Conversation state and persistent memory.
3.  Retrieval-Augmented Generation (RAG).
4.  Vector search and embeddings.
5.  Workflow orchestration and multi-agent patterns.
6.  Model Context Protocol (MCP) and external tool servers.
7.  Production concerns: authentication, authorization, tracing,
    evaluation, cost controls, and deployment.

------------------------------------------------------------------------

## 16. Key terms

  -----------------------------------------------------------------------
  Term                                Meaning
  ----------------------------------- -----------------------------------
  LLM                                 Large Language Model

  Tool                                An application capability the model
                                      can request

  Function declaration                Schema describing a function to the
                                      model

  Function call                       Structured request from the model
                                      to invoke a function

  Function response                   Application-provided result of
                                      executing the function

  Tool registry                       Allow-list mapping names to
                                      application functions

  Orchestrator                        Coordinates model calls and tool
                                      execution

  Schema                              Formal description of accepted
                                      input fields and types

  Validation                          Checking that input is acceptable
                                      before execution

  API                                 Interface for communicating with an
                                      external service

  Agent loop                          Repeated reason → act → observe
                                      cycle, bounded by controls

  Tool selection                      Model decision about which
                                      available capability is relevant
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 17. Final mental model

``` text
USER
  |
  v
PYTHON APPLICATION
  |
  |-- sends prompt + available tool descriptions
  v
GEMINI
  |
  |-- understands the request
  |-- decides whether a tool is needed
  |-- selects a declared tool
  |-- returns function name + arguments
  v
PYTHON APPLICATION
  |
  |-- validates the function name
  |-- validates the arguments
  |-- checks authorization and policy
  |-- finds the function in the registry
  |-- executes the function
  |-- calls an external API/service if needed
  |-- collects the result
  v
GEMINI
  |
  |-- receives the function response
  |-- interprets the real result
  |-- generates a user-friendly answer
  v
USER
```

> **The central idea:** Gemini is the decision-making layer; Python is
> the controlled execution layer. Tool calling connects the two through
> structured function requests and function responses.

### One-sentence summary

**Tool calling allows Gemini to decide which application capability is
useful, while your Python application validates and executes that
capability, returns its result, and lets Gemini produce the final
answer.**

------------------------------------------------------------------------

## Notes on scope and implementation

-   This document consolidates the concepts and practical work discussed
    in the series. It is a learning guide, not a claim that every
    optional exercise or production safeguard has already been
    implemented.
-   The Weather Assistant's successful Mumbai run is recorded as
    completed learning work. Calculator and text-analysis examples are
    included as tool-selection exercises.
-   SDK method signatures can change. Use the version installed in the
    project and verify details against the current Google Gen AI SDK
    documentation.
-   The examples are educational starting points. Production systems
    need stronger validation, authorization, retries, monitoring, and
    tests.
