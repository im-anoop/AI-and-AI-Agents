
# --------------------------------------------------
# 1. DEFINE PYTHON FUNCTIONS
# --------------------------------------------------

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


# --------------------------------------------------
# 2. CREATE FUNCTION REGISTRY
# --------------------------------------------------

# Dictionary keys represent function names.
# Dictionary values reference actual Python functions.

available_functions = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply
}


# --------------------------------------------------
# 3. SIMULATE A GEMINI FUNCTION REQUEST
# --------------------------------------------------

# Imagine Gemini has requested the "add" function.
function_name = "add"

# Gemini has also supplied these arguments.
function_arguments = {
    "a": 20,
    "b": 10
}


# --------------------------------------------------
# 4. FIND AND EXECUTE THE FUNCTION
# --------------------------------------------------

# Look up the requested function by its name.
selected_function = available_functions.get(function_name)

if selected_function:

    # ** unpacks the dictionary:
    # add(a=20, b=10)
    result = selected_function(**function_arguments)

    print("Function Name:", function_name)
    print("Function Arguments:", function_arguments)
    print("Function Result:", result)

else:
    print("Function not found:", function_name)
