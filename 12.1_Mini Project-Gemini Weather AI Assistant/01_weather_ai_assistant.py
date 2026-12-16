
# ============================================================
# MINI PROJECT: GEMINI WEATHER AI ASSISTANT
# STEP 1: WEATHER API INTEGRATION
# ============================================================

import requests


# ------------------------------------------------------------
# STEP 1: DEFINE API ENDPOINTS
# ------------------------------------------------------------

# Open-Meteo Geocoding API:
# Converts a city name into latitude and longitude.

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

# Open-Meteo Weather API:
# Retrieves current weather using coordinates.

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


# ------------------------------------------------------------
# STEP 2: CREATE CITY SEARCH FUNCTION
# ------------------------------------------------------------

def get_city_coordinates(city):
    """
    Finds a city's latitude and longitude.

    Example:
        Mumbai -> latitude and longitude
    """

    # Define query parameters for the geocoding API.
    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    # Send GET request to the geocoding API.
    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    # Convert JSON response into Python dictionary.
    data = response.json()

    # Check whether the requested city exists.
    results = data.get("results", [])

    if not results:
        raise ValueError(f"City not found: {city}")

    # Extract the first matching city.
    location = results[0]

    return {
        "name": location["name"],
        "country": location.get("country", "Unknown"),
        "latitude": location["latitude"],
        "longitude": location["longitude"]
    }


# ------------------------------------------------------------
# STEP 3: CREATE WEATHER FUNCTION
# ------------------------------------------------------------

def get_weather(city):
    """
    Retrieves current weather information for a city.
    """

    print(f"\n[PYTHON] Searching location: {city}")

    # First, convert city name into coordinates.
    location = get_city_coordinates(city)

    latitude = location["latitude"]
    longitude = location["longitude"]

    print("[PYTHON] Coordinates received.")
    print("[PYTHON] Fetching weather information...")

    # Define weather API parameters.
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    # Call Open-Meteo weather API.
    response = requests.get(
        WEATHER_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    # Convert API response into Python dictionary.
    weather_data = response.json()

    # Extract current weather details.
    current = weather_data["current"]

    # Prepare a clean result for the application.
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


# ------------------------------------------------------------
# STEP 4: TEST WEATHER FUNCTION
# ------------------------------------------------------------

if __name__ == "__main__":

    city = input("\nEnter city name: ").strip()

    try:

        weather = get_weather(city)

        print("\n========== WEATHER DETAILS ==========")

        for key, value in weather.items():
            print(f"{key}: {value}")

        print("\n========== WEATHER API SUCCESS ==========")

    except requests.exceptions.RequestException as error:

        print("\nAPI REQUEST ERROR:", error)

    except ValueError as error:

        print("\nERROR:", error)
