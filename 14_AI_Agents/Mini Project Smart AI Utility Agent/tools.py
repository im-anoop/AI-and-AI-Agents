
# ============================================================
# SMART AI UTILITY AGENT
# File: tools.py
# Purpose:
#   1. Provide weather information.
#   2. Perform mathematical calculations.
# ============================================================


# ------------------------------------------------------------
# TOOL 1: GET WEATHER
# ------------------------------------------------------------

def get_weather(city: str) -> dict:
    """
    Retrieves weather information for a given city.

    Args:
        city (str): Name of the city.

    Returns:
        dict: Weather information or an error.
    """

    # Demo weather database.
    # In a real application, this function would call
    # an external weather API.
    weather_data = {
        "mumbai": {
            "temperature": 29,
            "condition": "Cloudy",
            "humidity": 72
        },
        "delhi": {
            "temperature": 32,
            "condition": "Sunny",
            "humidity": 45
        },
        "bangalore": {
            "temperature": 24,
            "condition": "Rainy",
            "humidity": 80
        }
    }

    # Normalize the city name so that Mumbai and mumbai
    # both match the same dictionary entry.
    city_key = city.strip().lower()

    # Search for the requested city.
    weather = weather_data.get(city_key)

    # Handle cities that are not in our demo database.
    if weather is None:
        return {
            "success": False,
            "error": f"Weather data not available for {city}"
        }

    # Return structured weather information.
    return {
        "success": True,
        "city": city.title(),
        "temperature": weather["temperature"],
        "condition": weather["condition"],
        "humidity": weather["humidity"]
    }


# ------------------------------------------------------------
# TOOL 2: CALCULATOR
# ------------------------------------------------------------

def calculate(a: float, b: float, operation: str) -> dict:
    """
    Performs a mathematical calculation.

    Args:
        a (float): First number.
        b (float): Second number.
        operation (str): add, subtract, multiply or divide.

    Returns:
        dict: Calculation result or an error.
    """

    # Normalize the operation name.
    operation = operation.strip().lower()

    # Select the requested mathematical operation.
    if operation == "add":
        result = a + b

    elif operation == "subtract":
        result = a - b

    elif operation == "multiply":
        result = a * b

    elif operation == "divide":

        # Prevent division by zero.
        if b == 0:
            return {
                "success": False,
                "error": "Division by zero is not allowed."
            }

        result = a / b

    else:
        # Handle unsupported operations.
        return {
            "success": False,
            "error": f"Unsupported operation: {operation}"
        }

    # Return the successful calculation result.
    return {
        "success": True,
        "a": a,
        "b": b,
        "operation": operation,
        "result": result
    }
