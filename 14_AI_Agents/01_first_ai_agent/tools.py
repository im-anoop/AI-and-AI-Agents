
# ==========================================
# tools.py
# ==========================================

# Tool 1: Weather information
def get_weather(city: str) -> dict:

    """
    Get weather information for a city.

    In this learning project, we return simulated
    weather data instead of calling a real API.
    """

    print(f"\n[TOOL] Getting weather for {city}...")

    # Simulated weather database.
    weather_data = {
        "mumbai": {
            "city": "Mumbai",
            "temperature": 28,
            "condition": "Rainy",
            "rain_probability": 80
        },
        "delhi": {
            "city": "Delhi",
            "temperature": 32,
            "condition": "Sunny",
            "rain_probability": 10
        },
        "bangalore": {
            "city": "Bangalore",
            "temperature": 24,
            "condition": "Cloudy",
            "rain_probability": 30
        }
    }

    # Normalize city name for lookup.
    city_key = city.strip().lower()

    # Return matching weather information.
    if city_key in weather_data:
        return weather_data[city_key]

    # Return a controlled error for unknown cities.
    return {
        "error": f"Weather information not available for {city}"
    }


# Tool 2: Calculator
def calculate(a: float, b: float, operation: str) -> dict:

    """
    Perform a mathematical calculation.
    Supported operations: add, subtract, multiply, divide.
    """

    print(
        f"\n[TOOL] Calculating {a} "
        f"{operation} {b}..."
    )

    if operation == "add":
        result = a + b

    elif operation == "subtract":
        result = a - b

    elif operation == "multiply":
        result = a * b

    elif operation == "divide":

        if b == 0:
            return {"error": "Cannot divide by zero"}

        result = a / b

    else:
        return {"error": "Unsupported operation"}

    return {
        "a": a,
        "b": b,
        "operation": operation,
        "result": result
    }
