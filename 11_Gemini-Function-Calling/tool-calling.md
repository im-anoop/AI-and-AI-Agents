from pathlib import Path

content = r"""# Chapter 11 — Gemini Function Calling

> **Learning path:** Python + Google Gemini SDK → Function Calling → AI Tools → Agentic AI  
> **Project folder:** `E:\ai_series\11_Gemini-Function-Calling`  
> **Environment:** Windows PowerShell, Python virtual environment  
> **Model used in the lessons:** `gemini-3.5-flash-lite`  
>
> This chapter teaches how Gemini can request Python functions, how your application executes them, and how results are returned to Gemini. The model name is retained from the working lessons; if the API reports that it is unavailable, check the currently supported model list and update the `MODEL` value.

---

## Table of contents

1. [Chapter overview](#1-chapter-overview)
2. [Project structure](#2-project-structure)
3. [Lesson 11.1 — What is Function Calling?](#3-lesson-111--what-is-function-calling)
4. [Lesson 11.2 — Understanding Function Declarations](#4-lesson-112--understanding-function-declarations)
5. [Lesson 11.3 — Defining Python Functions](#5-lesson-113--defining-python-functions)
6. [Lesson 11.4 — Function Registry](#6-lesson-114--function-registry)
7. [Lesson 11.5 — First Live Gemini Function Calling](#7-lesson-115--first-live-gemini-function-calling)
8. [Lesson 11.6 — Multiple Available Functions](#8-lesson-116--multiple-available-functions)
9. [Lesson 11.7 — Handling Multiple Function Calls](#9-lesson-117--handling-multiple-function-calls)
10. [Lesson 11.8 — Error Handling, Validation and Safe Execution](#10-lesson-118--error-handling-validation-and-safe-execution)
11. [Important concepts](#11-important-concepts)
12. [Common errors and troubleshooting](#12-common-errors-and-troubleshooting)
13. [Practice exercises](#13-practice-exercises)
14. [What comes next?](#14-what-comes-next)

---

## 1. Chapter overview

### What problem does Function Calling solve?

A normal language model responds with text. It can explain how to add two numbers, but it does not automatically execute your local Python function, query your database, call your API, or perform an action in your application.

Function Calling creates a controlled bridge between the model and functions that your application makes available.

For example, a user asks:

> Please add 50 and 30 using the add function.

The overall process is:

1. Your Python application sends the user request and function declarations to Gemini.
2. Gemini decides whether a declared function should be called.
3. Gemini returns a function-call request, including a function name and arguments.
4. Your Python application validates and executes the requested function.
5. Your application sends the function result back to Gemini.
6. Gemini produces a natural-language response for the user.

**Important:** Gemini requests a function call; your application executes it. Gemini does not directly execute your local Python code.

### Architecture

```text
User
 |
 v
Python application
 |
 | user prompt + tool/function declarations
 v
Gemini
 |
 | function-call request: add(a=50, b=30)
 v
Python application
 |
 | validate and execute add(50, 30)
 v
Function result: 80
 |
 | send function response to Gemini
 v
Gemini
 |
 v
Final natural-language answer
```

### Why this matters for Agentic AI

An AI agent often needs to do more than generate text. It may need to search information, call tools, inspect results, make another decision, and continue until a task is complete.

Function Calling is one of the foundations for that tool-use loop.

---

## 2. Project structure

The chapter uses the following folder and files:

```text
11_Gemini-Function-Calling/
│
├── 01_function_declaration.py
├── 02_python_functions.py
├── 03_function_registry.py
├── 04_gemini_function_calling.py
├── 05_multiple_function_calling.py
├── 06_multiple_tool_calls.py
└── 07_safe_function_execution.py
```

Activate your existing virtual environment from PowerShell if it is not already active:

```powershell
.\venv\Scripts\Activate.ps1
```

If your virtual environment is stored at the root of `E:\ai_series`, activate it using the path that matches your setup:

```powershell
E:\ai_series\venv\Scripts\Activate.ps1
```

Install the packages if needed:

```powershell
pip install google-genai python-dotenv
```

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Do not commit `.env` or expose your API key in source control.

A common setup for live lessons is:

```python
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found in the .env file.")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"
```

The exact model availability can change. Keep the model that works in your environment, or replace it with a currently supported model if the API returns a model-not-found or unsupported-model error.

---

## 3. Lesson 11.1 — What is Function Calling?

### Normal chatbot

A user asks:

> Add 50 and 30.

A normal chatbot may respond:

> 50 + 30 = 80.

It generates the answer as text. Your Python application has not necessarily executed an `add()` function.

### Function-calling chatbot

With Function Calling:

- Gemini identifies that the `add` tool is appropriate.
- Gemini requests the `add` function with arguments `50` and `30`.
- Python executes the actual function.
- Python sends the result back to Gemini.
- Gemini explains the result to the user.

### The three main responsibilities

| Component | Responsibility |
|---|---|
| Gemini | Selects a declared function and supplies arguments |
| Python application | Validates and executes the function |
| Gemini | Uses the function result to formulate the response |

**Key takeaway:** Function Calling does not give a model unrestricted access to your computer. Your application decides which functions are available and whether a requested function is allowed to run.

---

## 4. Lesson 11.2 — Understanding Function Declarations

### What is a function declaration?

A function declaration describes a function to Gemini. It tells Gemini:

- The function name.
- What the function does.
- Which parameters it accepts.
- The data types and required parameters.

A declaration is not the actual Python implementation.

### Example: `01_function_declaration.py`

```python
from google.genai import types

# Describe the function that Gemini is allowed to request.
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

# A Tool groups one or more function declarations.
calculator_tool = types.Tool(
    function_declarations=[add_function]
)

print("FUNCTION DECLARATION")
print(add_function)

print("\\nTOOL")
print(calculator_tool)
```

Run:

```powershell
python 01_function_declaration.py
```

### Understand the objects

**`types.FunctionDeclaration`**

Defines the callable interface that Gemini can see.

- `name`: the exact function name.
- `description`: explains when and why to use it.
- `parameters_json_schema`: describes the expected arguments.

**`types.Tool`**

Groups function declarations so they can be supplied to a Gemini request.

**Important distinction:** This declaration does not create an `add()` Python function. The Python implementation is created separately in the next lesson.

---

## 5. Lesson 11.3 — Defining Python Functions

Now create the real Python functions that your application will execute.

### Example: `02_python_functions.py`

```python
# Actual Python implementations.
# These functions execute inside our application.

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


# Test the functions directly.
print("Addition:", add(10, 5))
print("Subtraction:", subtract(10, 5))
print("Multiplication:", multiply(10, 5))
```

Run:

```powershell
python 02_python_functions.py
```

Expected output:

```text
Addition: 15
Subtraction: 5
Multiplication: 50
```

### Declaration vs implementation

| Function declaration | Python implementation |
|---|---|
| Describes the function to Gemini | Contains executable Python code |
| Defines parameter names and types | Performs the actual calculation |
| Sent with the Gemini request | Runs in your application |
| Does not execute anything | Returns the function result |

For a function-calling integration, you need both sides: a declaration Gemini can understand and a Python implementation your application can safely execute.

---

## 6. Lesson 11.4 — Function Registry

### Why do we need a registry?

As the application grows, you may expose many tools:

- `add`
- `subtract`
- `multiply`
- `search_products`
- `get_weather`
- `get_customer`

You need a controlled way to map a function name returned by Gemini to the Python function that implements it.

A **function registry** is commonly a Python dictionary containing approved function names and their callable implementations.

### Example: `03_function_registry.py`

```python
# Actual Python functions.

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


# Registry of functions the application permits.
available_functions = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply
}


# Simulate a function-call request from Gemini.
function_name = "add"
function_arguments = {
    "a": 10,
    "b": 20
}

# Look up the requested function by name.
selected_function = available_functions.get(function_name)

if selected_function is None:
    print("Unknown function:", function_name)
else:
    # ** unpacks the dictionary into keyword arguments.
    # This is equivalent to: add(a=10, b=20)
    result = selected_function(**function_arguments)

    print("Function:", function_name)
    print("Arguments:", function_arguments)
    print("Result:", result)
```

Run:

```powershell
python 03_function_registry.py
```

Expected output:

```text
Function: add
Arguments: {'a': 10, 'b': 20}
Result: 30
```

### Understand `**function_arguments`

Given:

```python
function_arguments = {"a": 10, "b": 20}
```

This:

```python
selected_function(**function_arguments)
```

is equivalent to:

```python
selected_function(a=10, b=20)
```

### Why use a registry?

- Only registered functions can be selected for execution.
- You avoid using unsafe techniques such as `eval()`.
- You can validate function names and arguments before execution.
- You can add or remove tools in one controlled place.

---

## 7. Lesson 11.5 — First Live Gemini Function Calling

This lesson connects Gemini to a real Python function.

### Complete example: `04_gemini_function_calling.py`

```python
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# 1. LOAD CONFIGURATION AND CREATE GEMINI CLIENT
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found.")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. DEFINE THE REAL PYTHON FUNCTION
# --------------------------------------------------

def add(a, b):
    return a + b


# --------------------------------------------------
# 3. DECLARE THE FUNCTION TO GEMINI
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

calculator_tool = types.Tool(
    function_declarations=[add_function]
)


# --------------------------------------------------
# 4. CREATE THE FUNCTION REGISTRY
# --------------------------------------------------

available_functions = {
    "add": add
}


# --------------------------------------------------
# 5. SEND THE USER QUERY TO GEMINI
# --------------------------------------------------

user_query = "Please add 50 and 30 using the add function."

print("\\n========== USER QUERY ==========")
print(user_query)

config = types.GenerateContentConfig(
    tools=[calculator_tool],
    tool_config=types.ToolConfig(
        function_calling_config=types.FunctionCallingConfig(
            # ANY asks Gemini to choose a function.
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
# 6. INSPECT GEMINI'S FUNCTION-CALL REQUEST
# --------------------------------------------------

candidate_content = response.candidates[0].content

function_name = None
function_arguments = None

for part in candidate_content.parts:
    if part.function_call:
        function_name = part.function_call.name
        function_arguments = dict(part.function_call.args)
        break

if not function_name:
    raise RuntimeError("Gemini did not return a function call.")

print("\\n========== GEMINI FUNCTION REQUEST ==========")
print("Function requested:", function_name)
print("Arguments received:", function_arguments)


# --------------------------------------------------
# 7. EXECUTE THE PYTHON FUNCTION
# --------------------------------------------------

selected_function = available_functions.get(function_name)

if selected_function is None:
    raise ValueError(f"Unknown function requested: {function_name}")

print("\\n[PYTHON] Executing function...")

function_result = selected_function(**function_arguments)

print("\\n========== PYTHON FUNCTION RESULT ==========")
print("Result:", function_result)


# --------------------------------------------------
# 8. SEND THE FUNCTION RESULT BACK TO GEMINI
# --------------------------------------------------

function_response_part = types.Part.from_function_response(
    name=function_name,
    response={
        "result": function_result
    }
)

follow_up_contents = [
    user_query,
    candidate_content,
    types.Content(
        role="user",
        parts=[function_response_part]
    )
]

final_response = client.models.generate_content(
    model=MODEL,
    contents=follow_up_contents
)


# --------------------------------------------------
# 9. DISPLAY GEMINI'S FINAL ANSWER
# --------------------------------------------------

print("\\n========== FINAL GEMINI RESPONSE ==========")
print(final_response.text)
```

Run:

```powershell
python 04_gemini_function_calling.py
```

### Successful run recorded during the lesson

The user ran this live integration successfully. The console output included:

```text
========== USER QUERY ==========
Please add 50 and 30 using the add function.

========== GEMINI RESPONSE ==========
Function requested: add
Arguments received: {'b': 30, 'a': 50}

[PYTHON] Executing add() function...

========== PYTHON FUNCTION RESULT ==========
Result: 80

========== FINAL GEMINI RESPONSE ==========
The sum of 50 and 30 is 80.
```

The order of keys in the argument dictionary does not matter because the function is called using keyword arguments.

### What does `mode="ANY"` mean?

Function calling can use different modes, depending on the SDK/API version:

- **AUTO:** Gemini can decide whether to answer normally or request a function.
- **ANY:** Gemini must choose one of the available function declarations.
- **NONE:** Function calling is disabled for the request.

Use `AUTO` for general assistants that should answer ordinary questions without always calling a tool. `ANY` is useful in controlled examples where you want to demonstrate a tool call.

---

## 8. Lesson 11.6 — Multiple Available Functions

In Lesson 11.5, Gemini had one available function: `add`.

Now we give Gemini several choices:

- `add`
- `subtract`
- `multiply`
- `divide`

This lesson demonstrates **multiple available tools**. Gemini selects the appropriate one for the user's request. The example below handles one selected function call in a response.

### Example: `05_multiple_function_calling.py`

```python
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
    raise ValueError("GEMINI_API_KEY was not found.")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. DEFINE PYTHON FUNCTIONS
# --------------------------------------------------

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero.")

    return a / b


# --------------------------------------------------
# 3. DECLARE ALL FUNCTIONS TO GEMINI
# --------------------------------------------------

function_declarations = [
    types.FunctionDeclaration(
        name="add",
        description="Add two numbers.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"]
        }
    ),
    types.FunctionDeclaration(
        name="subtract",
        description="Subtract the second number from the first.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"]
        }
    ),
    types.FunctionDeclaration(
        name="multiply",
        description="Multiply two numbers.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"]
        }
    ),
    types.FunctionDeclaration(
        name="divide",
        description="Divide the first number by the second.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"]
        }
    )
]

calculator_tool = types.Tool(
    function_declarations=function_declarations
)


# --------------------------------------------------
# 4. CREATE FUNCTION REGISTRY
# --------------------------------------------------

available_functions = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply,
    "divide": divide
}


# --------------------------------------------------
# 5. GET USER QUERY
# --------------------------------------------------

user_query = input("Ask calculator: ")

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
# 6. EXTRACT THE FUNCTION CALL
# --------------------------------------------------

candidate_content = response.candidates[0].content

function_call = None

for part in candidate_content.parts:
    if part.function_call:
        function_call = part.function_call
        break

if function_call is None:
    raise RuntimeError("Gemini did not return a function call.")

function_name = function_call.name
function_arguments = dict(function_call.args)

print("\\nFunction requested:", function_name)
print("Arguments:", function_arguments)


# --------------------------------------------------
# 7. EXECUTE THE SELECTED FUNCTION
# --------------------------------------------------

selected_function = available_functions.get(function_name)

if selected_function is None:
    raise ValueError(f"Unknown function: {function_name}")

try:
    result = selected_function(**function_arguments)
except Exception as error:
    result = {"error": str(error)}


# --------------------------------------------------
# 8. RETURN RESULT TO GEMINI
# --------------------------------------------------

function_response_part = types.Part.from_function_response(
    name=function_name,
    response={"result": result}
)

final_response = client.models.generate_content(
    model=MODEL,
    contents=[
        user_query,
        candidate_content,
        types.Content(
            role="user",
            parts=[function_response_part]
        )
    ]
)

print("\\n========== FINAL RESPONSE ==========")
print(final_response.text)
```

Run:

```powershell
python 05_multiple_function_calling.py
```

### Test these queries

```text
Add 100 and 50.
```

```text
Subtract 20 from 100.
```

```text
Multiply 8 by 5.
```

```text
Divide 100 by 5.
```

```text
Divide 100 by 0.
```

### Important distinction

There are two different ideas:

1. **Multiple available functions:** Gemini can choose from several tools. Lesson 11.6 demonstrates this.
2. **Multiple function calls in one response:** Gemini can request more than one tool call in the same response. Lesson 11.7 demonstrates this.

---

## 9. Lesson 11.7 — Handling Multiple Function Calls

A user may ask for two independent operations in one prompt:

> Add 10 and 20, and separately multiply 8 by 5. Perform both calculations.

Gemini may return two function calls:

```text
add(a=10, b=20)
multiply(a=8, b=5)
```

Your application must inspect all response parts, execute each requested function, and return all function results.

### Example: `06_multiple_tool_calls.py`

```python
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
    raise ValueError("GEMINI_API_KEY was not found.")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. DEFINE PYTHON FUNCTIONS
# --------------------------------------------------

def add(a, b):
    return a + b


def multiply(a, b):
    return a * b


# --------------------------------------------------
# 3. DECLARE FUNCTIONS
# --------------------------------------------------

function_declarations = [
    types.FunctionDeclaration(
        name="add",
        description="Add two numbers.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"]
        }
    ),
    types.FunctionDeclaration(
        name="multiply",
        description="Multiply two numbers.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"]
        }
    )
]

calculator_tool = types.Tool(
    function_declarations=function_declarations
)


# --------------------------------------------------
# 4. FUNCTION REGISTRY
# --------------------------------------------------

available_functions = {
    "add": add,
    "multiply": multiply
}


# --------------------------------------------------
# 5. ASK GEMINI TO HANDLE THE REQUEST
# --------------------------------------------------

user_query = (
    "Add 10 and 20, and separately multiply 8 by 5. "
    "Perform both calculations."
)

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
# 6. COLLECT ALL FUNCTION CALLS
# --------------------------------------------------

candidate_content = response.candidates[0].content

function_calls = []

for part in candidate_content.parts:
    if part.function_call:
        function_calls.append(part.function_call)

if not function_calls:
    raise RuntimeError("Gemini did not return any function calls.")


# --------------------------------------------------
# 7. EXECUTE EACH FUNCTION CALL
# --------------------------------------------------

function_response_parts = []

for function_call in function_calls:

    function_name = function_call.name
    function_arguments = dict(function_call.args)

    print("\\nFunction requested:", function_name)
    print("Arguments:", function_arguments)

    selected_function = available_functions.get(function_name)

    if selected_function is None:
        function_result = {
            "error": f"Unknown function: {function_name}"
        }
    else:
        try:
            function_result = selected_function(**function_arguments)
        except Exception as error:
            function_result = {"error": str(error)}

    print("Result:", function_result)

    # Create a response part for this function call.
    function_response_parts.append(
        types.Part.from_function_response(
            name=function_name,
            response={"result": function_result}
        )
    )


# --------------------------------------------------
# 8. SEND ALL FUNCTION RESULTS TO GEMINI
# --------------------------------------------------

follow_up_contents = [
    user_query,
    candidate_content,
    types.Content(
        role="user",
        parts=function_response_parts
    )
]

final_response = client.models.generate_content(
    model=MODEL,
    contents=follow_up_contents
)


# --------------------------------------------------
# 9. DISPLAY FINAL RESPONSE
# --------------------------------------------------

print("\\n========== FINAL GEMINI RESPONSE ==========")
print(final_response.text)
```

Run:

```powershell
python 06_multiple_tool_calls.py
```

Expected calculations:

```text
add(10, 20)       -> 30
multiply(8, 5)    -> 40
```

Gemini should then summarize both results.

### Independent vs dependent function calls

**Independent calls** can often be executed in the same round:

```text
add(10, 20)
multiply(8, 5)
```

The second calculation does not depend on the first result.

**Dependent calls** require another reasoning round:

```text
1. Add 10 and 20.
2. Multiply the addition result by 5.
```

The application must execute the first call, return its result to Gemini, allow Gemini to decide the next call, execute that call, and continue.

This is the beginning of an iterative tool-calling loop, which is an important building block for AI agents.

> SDK/API behavior for multiple tool calls can vary by version. In production, preserve the model's original function-call content and return a matching function response for every call. If your SDK/API version exposes call IDs, correlate each response with the corresponding call ID. Verify the exact response format supported by your installed SDK.

---

## 10. Lesson 11.8 — Error Handling, Validation and Safe Function Execution

### Why is validation necessary?

Never blindly execute a function request just because Gemini returned it.

Your application should check:

1. Does the requested function exist in the registry?
2. Are the arguments a dictionary?
3. Are all required arguments present?
4. Are there unexpected arguments?
5. Are the values of the expected types?
6. Does the function's business logic allow the operation?
7. Does execution raise an exception?

### Example: `07_safe_function_execution.py`

```python
# --------------------------------------------------
# LESSON 11.8
# SAFE FUNCTION EXECUTION
# --------------------------------------------------

# Python functions that Gemini is allowed to request.

def add(a, b):
    return a + b


def divide(a, b):
    # Business rule: division by zero is not allowed.
    if b == 0:
        raise ValueError("Cannot divide by zero.")

    return a / b


# --------------------------------------------------
# 1. FUNCTION REGISTRY
# --------------------------------------------------

# Only functions registered here can be executed.
# Never use eval() to execute a function requested by Gemini.

available_functions = {
    "add": add,
    "divide": divide
}


# --------------------------------------------------
# 2. FUNCTION VALIDATION AND EXECUTION
# --------------------------------------------------

def execute_function(function_name, arguments):

    print("\\n========== SAFE EXECUTION ==========")

    # Validate whether the requested function exists.
    if function_name not in available_functions:
        return {
            "success": False,
            "error": f"Unknown function: {function_name}"
        }

    # Validate that arguments are provided as a dictionary.
    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Function arguments must be a dictionary."
        }

    # Define required arguments for each function.
    required_arguments = {
        "add": {"a", "b"},
        "divide": {"a", "b"}
    }

    expected_keys = required_arguments[function_name]

    # Check for missing or unexpected arguments.
    if set(arguments.keys()) != expected_keys:
        return {
            "success": False,
            "error": (
                f"Expected arguments {expected_keys}, "
                f"but received {set(arguments.keys())}"
            )
        }

    # Validate argument types.
    for key, value in arguments.items():

        # Reject booleans as numbers, even though bool is a
        # subclass of int in Python.
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return {
                "success": False,
                "error": f"Argument '{key}' must be a number."
            }

    # --------------------------------------------------
    # 3. EXECUTE FUNCTION SAFELY
    # --------------------------------------------------

    try:
        selected_function = available_functions[function_name]

        # **arguments converts the dictionary into keyword arguments.
        result = selected_function(**arguments)

        return {
            "success": True,
            "result": result
        }

    except Exception as error:

        # Catch errors raised during Python function execution.
        return {
            "success": False,
            "error": str(error)
        }


# --------------------------------------------------
# 4. TEST DIFFERENT SCENARIOS
# --------------------------------------------------

test_cases = [
    ("add", {"a": 10, "b": 20}),
    ("divide", {"a": 100, "b": 5}),
    ("divide", {"a": 100, "b": 0}),
    ("subtract", {"a": 10, "b": 5}),
    ("add", {"a": 10}),
    ("add", {"a": "hello", "b": 20})
]


for function_name, arguments in test_cases:

    print(f"\\nFunction: {function_name}")
    print(f"Arguments: {arguments}")

    response = execute_function(function_name, arguments)

    print(f"Execution Response: {response}")
```

Run:

```powershell
python 07_safe_function_execution.py
```

### Expected behavior

| Test | Expected result |
|---|---|
| Add 10 + 20 | Success: 30 |
| Divide 100 / 5 | Success: 20 |
| Divide 100 / 0 | Error: Cannot divide by zero |
| Unknown function | Error: Unknown function |
| Missing argument | Validation error |
| String instead of number | Validation error |

### Understand the safe execution flow

```text
Function-call request
        |
        v
Check function name
        |
        v
Check argument structure
        |
        v
Check required argument names
        |
        v
Check argument types
        |
        v
Execute approved Python function
        |
        v
Return structured success/error result
```

### Production considerations

This is a learning example, not a complete production security framework. Real applications should also consider:

- Per-user authorization and permissions.
- Input size and numeric range limits.
- Timeouts and resource limits.
- Rate limiting and audit logging.
- Safe handling of secrets and personal data.
- Confirmation before irreversible actions.
- Network/API error handling.
- Avoiding sensitive details in error messages returned to the model.

A function registry is an allowlist, not a complete security boundary by itself.

---

## 11. Important concepts

### 11.1 Function declaration

The description of a function supplied to Gemini. It tells the model what the function does and what arguments it accepts.

### 11.2 Python implementation

The real executable function in your application.

### 11.3 Tool

A container for one or more function declarations.

### 11.4 Function registry

A dictionary or similar mapping from approved function names to Python callables.

### 11.5 Function call

A structured request from Gemini to call one of the declared functions.

### 11.6 Function response

The result your application sends back to Gemini after executing the requested function.

### 11.7 `AUTO` vs `ANY`

- `AUTO`: Gemini decides whether a function call is needed.
- `ANY`: Gemini must select an available function.
- `NONE`: Function calling is disabled.

### 11.8 Why not `eval()`?

Do not use `eval()` to turn model-generated text into executable Python. Use an explicit registry and validate arguments. This gives your application control over what can run.

---

## 12. Common errors and troubleshooting

### API key not found

Example:

```text
GEMINI_API_KEY was not found.
```

Check:

- `.env` is in the expected working directory.
- The variable is spelled `GEMINI_API_KEY`.
- You called `load_dotenv()`.
- The API key value is present.

### Model not found or unsupported

The model name may no longer be available to your API project. Check the currently supported models and update:

```python
MODEL = "your-supported-model"
```

### Module not found

For example:

```text
ModuleNotFoundError: No module named 'google'
```

Activate the intended virtual environment and install the SDK:

```powershell
pip install google-genai
```

### Function call not returned

Possible causes:

- The function declaration was not supplied correctly.
- The prompt did not make the intended operation clear.
- The selected function-calling mode does not match the task.
- The model/API version returned a different response shape.

Inspect the response's candidate content and parts before assuming a function call exists.

### Argument mismatch

Gemini's arguments should be validated before execution. Check the declaration's parameter schema, the Python function signature, and the registry implementation.

### Division by zero

Catch the exception and return a structured error. Do not allow an unhandled exception to terminate the entire application.

### Multiple function response issues

The model's original function-call content must be preserved in the follow-up conversation. Return a corresponding function response for each requested call. Check the exact protocol supported by your installed SDK version, including call IDs if present.

---

## 13. Practice exercises

Complete these exercises to reinforce the chapter.

### Beginner

- [ ] Add a `square(number)` function.
- [ ] Add a `power(base, exponent)` function.
- [ ] Declare both functions to Gemini.
- [ ] Test whether Gemini selects the correct function.

### Intermediate

- [ ] Add a `modulo(a, b)` function.
- [ ] Validate that the divisor is not zero.
- [ ] Add a `percentage(value, percent)` function.
- [ ] Add all functions to the registry.
- [ ] Test unknown function names and invalid arguments.

### Advanced

- [ ] Allow the user to enter a query repeatedly.
- [ ] Use `AUTO` so Gemini can answer normal questions without always calling a tool.
- [ ] Support multiple function calls in one model response.
- [ ] Build an iterative tool-calling loop for dependent calls.
- [ ] Add structured logging and execution limits.
- [ ] Ask for confirmation before a function performs an irreversible action.

### Mini project — AI Calculator Assistant

Build a command-line calculator that:

1. Accepts natural-language user requests.
2. Exposes add, subtract, multiply, divide, power, and percentage tools.
3. Lets Gemini select the appropriate function.
4. Validates every function request.
5. Executes only registered functions.
6. Returns function results to Gemini.
7. Displays a final natural-language response.
8. Handles errors without crashing.

---

## 14. What comes next?

The next logical chapter is **Chapter 12 — AI Tools and External API Integration**.

You will move beyond calculator functions and connect AI to practical tools and services, such as:

- Calling REST APIs.
- Fetching external data.
- Searching information.
- Working with JSON responses.
- Handling API authentication and errors.
- Combining multiple tools in one application.

After that, the learning path can progress into:

```text
Chapter 11 — Gemini Function Calling
        |
        v
Chapter 12 — AI Tools & External API Integration
        |
        v
Chapter 13 — Introduction to AI Agents
        |
        v
Chapter 14 — Advanced Agentic Workflows
        |
        v
Chapter 15 — Multi-Agent Systems
        |
        v
Chapter 16 — Retrieval-Augmented Generation (RAG)
        |
        v
Chapter 17 — Production-Ready AI Applications
        |
        v
Capstone Agentic AI Projects
```

---

## Chapter completion tracker

Use this checklist to track your own progress. A lesson is complete when you have run it and understood its output.

| Lesson | Topic | Status |
|---|---|---|
| 11.1 | What is Function Calling? | Explained |
| 11.2 | Function Declarations | Run successfully |
| 11.3 | Python Functions | Run successfully |
| 11.4 | Function Registry | Provided; execution not confirmed |
| 11.5 | First Live Gemini Function Calling | Run successfully |
| 11.6 | Multiple Available Functions | Provided; execution not confirmed |
| 11.7 | Multiple Function Calls | Provided; execution not confirmed |
| 11.8 | Error Handling and Safe Execution | Provided; execution not confirmed |

**Chapter takeaway:** Gemini decides which declared tool to request. Your Python application validates the request, executes an approved function, and returns the result to Gemini. This controlled tool-use cycle is a core building block of Agentic AI.
"""

path = Path("/mnt/data/Chapter_11_Gemini_Function_Calling_Complete.md")
path.write_text(content, encoding="utf-8")
print(f"Created: {path}")
print(f"Size: {path.stat().st_size:,} bytes")
