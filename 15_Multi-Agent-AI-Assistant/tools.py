
# ============================================================
# tools.py
# Shared tools for the Multi-Agent AI Assistant
# ============================================================


# ------------------------------------------------------------
# TOOL 1: WEATHER TOOL
# ------------------------------------------------------------

def get_weather(city: str) -> dict:
    """
    Returns weather information for the requested city.

    Args:
        city: Name of the city.

    Returns:
        Dictionary containing weather information.
    """

    # Demo weather data.
    # In a future version, we can connect a real weather API.
    weather_data = {
        "mumbai": {
            "temperature": 29,
            "condition": "Cloudy",
            "humidity": 72
        },
        "delhi": {
            "temperature": 18,
            "condition": "Foggy",
            "humidity": 65
        },
        "bangalore": {
            "temperature": 24,
            "condition": "Rainy",
            "humidity": 80
        }
    }

    # Convert city name to lowercase.
    city = city.lower().strip()

    # Check whether the city exists.
    if city not in weather_data:

        return {
            "success": False,
            "message": f"Weather data not available for {city}"
        }

    # Retrieve weather information.
    weather = weather_data[city]

    # Return structured weather information.
    return {
        "success": True,
        "city": city.title(),
        "temperature": weather["temperature"],
        "condition": weather["condition"],
        "humidity": weather["humidity"]
    }


# ------------------------------------------------------------
# TOOL 2: CALCULATOR TOOL
# ------------------------------------------------------------

def calculate(a: float, b: float, operation: str) -> dict:
    """
    Performs mathematical calculations.

    Args:
        a: First number.
        b: Second number.
        operation: Mathematical operation.

    Returns:
        Dictionary containing calculation result.
    """

    # Normalize operation name.
    operation = operation.lower().strip()

    # Perform the requested calculation.
    try:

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
                    "message": "Cannot divide by zero."
                }

            result = a / b

        else:
            return {
                "success": False,
                "message": "Unsupported mathematical operation."
            }

        # Return calculation result.
        return {
            "success": True,
            "a": a,
            "b": b,
            "operation": operation,
            "result": result
        }

    except Exception as error:

        return {
            "success": False,
            "message": str(error)
        }
