
import os
import requests

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# STEP 1: LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

# Read GEMINI_API_KEY from the .env file.
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")


# --------------------------------------------------
# STEP 2: INITIALIZE GEMINI
# --------------------------------------------------

MODEL = "gemini-3.5-flash-lite"

client = genai.Client(api_key=GEMINI_API_KEY)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


# --------------------------------------------------
# STEP 3: PYTHON FUNCTION - GET CITY COORDINATES
# --------------------------------------------------

def get_city_coordinates(city):

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    results = data.get("results", [])

    if not results:
        raise ValueError(f"City not found: {city}")

    location = results[0]

    return {
        "name": location["name"],
        "country": location.get("country", "Unknown"),
        "latitude": location["latitude"],
        "longitude": location["longitude"]
    }


# --------------------------------------------------
# STEP 4: PYTHON FUNCTION - GET WEATHER
# --------------------------------------------------

def get_weather(city):

    print(f"\n[PYTHON TOOL] Getting weather for {city}...")

    # First convert the city name into coordinates.
    location = get_city_coordinates(city)

    latitude = location["latitude"]
    longitude = location["longitude"]

    # Prepare the current-weather API parameters.
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    # Call Open-Meteo Weather API.
    response = requests.get(
        WEATHER_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    weather_data = response.json()

    current = weather_data["current"]

    # Return structured Python data.
    return {
        "city": location["name"],
        "country": location["country"],
        "temperature_celsius": current["temperature_2m"],
        "feels_like_celsius": current["apparent_temperature"],
        "humidity_percent": current["relative_humidity_2m"],
        "wind_speed_kmh": current["wind_speed_10m"],
        "precipitation_mm": current["precipitation"],
        "weather_code": current["weather_code"],
        "local_time": current["time"]
    }


# --------------------------------------------------
# STEP 5: DECLARE THE FUNCTION TO GEMINI
# --------------------------------------------------

# This declaration tells Gemini:
# 1. The function's name.
# 2. What the function does.
# 3. What arguments it requires.

weather_declaration = types.FunctionDeclaration(
    name="get_weather",
    description=(
        "Get the current weather information "
        "for a city using its city name."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "Name of the city, for example Mumbai or Delhi."
            }
        },
        "required": ["city"]
    }
)

# Package the declaration inside a Gemini Tool.
weather_tool = types.Tool(
    function_declarations=[weather_declaration]
)


# --------------------------------------------------
# STEP 6: ASK GEMINI AND HANDLE FUNCTION CALLING
# --------------------------------------------------

def ask_weather_assistant(user_message):

    print("\n[USER]", user_message)

    # Send the user's question and available tool to Gemini.
    response = client.models.generate_content(
        model=MODEL,
        contents=user_message,
        config=types.GenerateContentConfig(
            tools=[weather_tool]
        )
    )

    # Check whether Gemini requested a function.
    function_calls = response.function_calls

    if not function_calls:
        print("\n[ASSISTANT]", response.text)
        return

    print("\n[GEMINI] Function requested!")

    # Preserve Gemini's original function-call response.
    model_content = response.candidates[0].content

    # This lesson expects one weather function call.
    function_call = function_calls[0]

    function_name = function_call.name
    arguments = function_call.args

    print("Function name:", function_name)
    print("Arguments:", arguments)

    # Execute only the function we have explicitly registered.
    if function_name == "get_weather":

        print("\n[PYTHON] Executing get_weather()...")

        try:
            weather_result = get_weather(**arguments)

            print("[PYTHON] Weather API successful!")

        except (requests.exceptions.RequestException, ValueError) as error:

            weather_result = {
                "error": str(error)
            }

    else:
        raise ValueError(f"Unknown function: {function_name}")

    # Convert Python's result into a Gemini function response.
    function_response_part = types.Part.from_function_response(
        name=function_name,
        response={
            "result": weather_result
        }
    )

    # Send the original model response and the Python result
    # back to Gemini so it can generate a natural-language answer.
    final_response = client.models.generate_content(
        model=MODEL,
        contents=[
            types.Content(
                role="user",
                parts=[types.Part(text=user_message)]
            ),
            model_content,
            types.Content(
                role="user",
                parts=[function_response_part]
            )
        ],
        config=types.GenerateContentConfig(
            tools=[weather_tool]
        )
    )

    print("\n========== FINAL GEMINI RESPONSE ==========")
    print(final_response.text)


# --------------------------------------------------
# STEP 7: RUN THE ASSISTANT
# --------------------------------------------------

if __name__ == "__main__":

    print("======================================")
    print("       GEMINI WEATHER AI ASSISTANT")
    print("======================================")

    user_query = input("\nAsk about the weather: ").strip()

    if user_query:
        ask_weather_assistant(user_query)
