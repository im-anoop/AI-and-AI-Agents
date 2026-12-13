
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from pydantic import BaseModel, ValidationError


# STEP 1: Initialize Gemini client
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"


# STEP 2: Define the expected response structure
class TechnicalTopic(BaseModel):

    topic: str

    definition: str

    advantages: list[str]

    practical_example: str


# STEP 3: Accept dynamic input
topic = input("Enter technical topic: ").strip()


# STEP 4: Execute the request and validate the result
try:

    response = client.models.generate_content(
        model=MODEL,
        contents=f"Explain {topic}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TechnicalTopic,
            max_output_tokens=2048
        )
    )

    # Check whether the response contains text.
    if not response.text:

        raise ValueError(
            "Gemini returned an empty response."
        )

    # Check the finish reason when available.
    if response.candidates:

        reason = response.candidates[0].finish_reason

        if reason != types.FinishReason.STOP:

            raise ValueError(
                f"Generation did not finish normally: {reason}"
            )

    # Validate the complete JSON response.
    result = TechnicalTopic.model_validate_json(
        response.text
    )

    print(result.model_dump_json(indent=2))


# STEP 5: Handle structured validation failures
except ValidationError as error:

    print("Invalid structured response.")

    # Display field locations and error types
    # without exposing the original input values.
    for issue in error.errors():

        print("Field:", issue["loc"])

        print("Error Type:", issue["type"])


# STEP 6: Handle API failures
except errors.APIError as error:

    print("API Error:", error.code)


# STEP 7: Handle empty or incomplete responses
except ValueError as error:

    print("Response Error:", error)
