
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors


# ============================================================
# STEP 1: Load environment variables
# ============================================================

load_dotenv()


# ============================================================
# STEP 2: Define retry configuration
# ============================================================

retry_options = types.HttpRetryOptions(

    # Maximum attempts, including the initial request.
    attempts=4,

    # Initial retry delay in seconds.
    initial_delay=1.0,

    # Maximum delay between retries.
    max_delay=30.0,

    # Exponential backoff multiplier.
    exp_base=2.0,

    # Randomization factor for retry delays.
    jitter=1.0,

    # Retry only these selected HTTP errors.
    http_status_codes=[
        408,
        429,
        500,
        502,
        503,
        504
    ]
)


# ============================================================
# STEP 3: Configure HTTP options
# ============================================================

http_options = types.HttpOptions(

    # Timeout value in milliseconds.
    timeout=30000,

    retry_options=retry_options
)


# ============================================================
# STEP 4: Initialize Gemini client
# ============================================================

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=http_options
)

MODEL = "gemini-3.5-flash-lite"


# ============================================================
# STEP 5: Execute API request
# ============================================================

prompt = input("Enter your prompt: ").strip()

try:

    # The SDK manages configured retries internally.
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    print(response.text or "No visible response.")


except errors.APIError as error:

    # The request ultimately failed or encountered
    # an error that was not eligible for retry.
    print("Request failed.")

    print("Status Code:", error.code)


except Exception as error:

    print("Unexpected error:", type(error).__name__)
