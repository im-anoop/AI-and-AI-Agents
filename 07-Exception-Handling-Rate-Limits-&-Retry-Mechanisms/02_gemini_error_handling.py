
import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors


# ============================================================
# STEP 1: Load environment variables
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")


# ============================================================
# STEP 2: Validate application configuration
# ============================================================

# Fail early if the API key is missing.
if not api_key:

    raise ValueError(
        "GEMINI_API_KEY is missing from the .env file."
    )


# ============================================================
# STEP 3: Initialize Gemini client
# ============================================================

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# ============================================================
# STEP 4: Start continuous application loop
# ============================================================

print("=== Gemini Error Handling Demo ===")

while True:

    prompt = input("\nEnter your prompt: ").strip()

    # Exit condition
    if prompt.lower() == "exit":
        break

    # Validate user input before making an API request.
    if not prompt:

        print("Prompt cannot be empty.")
        continue


    # ========================================================
    # STEP 5: Execute Gemini API request
    # ========================================================

    try:

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        # A successful HTTP response does not necessarily
        # contain visible generated text.
        if response.text:

            print("\nAI Response:")
            print(response.text)

        else:

            print("No visible response was generated.")


    # ========================================================
    # STEP 6: Handle client-side API errors
    # ========================================================

    except errors.ClientError as error:

        print("\nClient API Error")

        print("Status Code:", error.code)

        if error.code == 400:

            print("Invalid request or configuration.")

        elif error.code == 401:

            print("Authentication failed.")

        elif error.code == 403:

            print("Check API permissions and credentials.")

        elif error.code == 404:

            print("The requested model or resource was not found.")

        elif error.code == 429:

            print("Rate limit or quota exceeded.")

        else:

            print("The API rejected the request.")


    # ========================================================
    # STEP 7: Handle server-side API errors
    # ========================================================

    except errors.ServerError as error:

        print("\nServer API Error")

        print("Status Code:", error.code)

        print("Gemini is temporarily unable to respond.")


    # ========================================================
    # STEP 8: Handle other API errors
    # ========================================================

    except errors.APIError as error:

        print("API request failed.")

        print("Status Code:", error.code)


    # ========================================================
    # STEP 9: Handle unexpected application errors
    # ========================================================

    except Exception as error:

        print("Unexpected error:", type(error).__name__)


print("\nApplication closed.")
