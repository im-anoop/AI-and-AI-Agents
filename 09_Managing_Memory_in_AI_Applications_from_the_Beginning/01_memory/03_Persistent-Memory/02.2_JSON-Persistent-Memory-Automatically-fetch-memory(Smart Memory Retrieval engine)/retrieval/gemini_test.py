
# ---------------------------------------------------------
# LESSON 10: First Gemini API Request
# File: retrieval/gemini_test.py
# ---------------------------------------------------------

# Import Google's Generative AI SDK.
# This gives our Python application access to Gemini.
from google import genai

# ---------------------------------------------------------
# STEP 1: CREATE THE GEMINI CLIENT
# ---------------------------------------------------------

# Create a client object.
#
# The client is responsible for communicating with
# Google's Gemini API.
#
# It automatically looks for the API key in environment
# variables such as GEMINI_API_KEY.
client = genai.Client()


# ---------------------------------------------------------
# STEP 2: PREPARE THE INPUT
# ---------------------------------------------------------

# For this first test, we are sending a simple string.
# Later, this will be our complete prompt containing
# the user's question and retrieved memory context.
user_prompt = "Explain what an AI agent is in simple words."


# ---------------------------------------------------------
# STEP 3: SEND THE REQUEST TO GEMINI
# ---------------------------------------------------------

# generate_content() sends the input to the selected model.
#
# model:
#   Specifies which Gemini model should process the request.
#
# contents:
#   Contains the actual input we want Gemini to process.
#
# The returned response object is stored in 'response'.
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=user_prompt
)


# ---------------------------------------------------------
# STEP 4: READ THE GENERATED RESPONSE
# ---------------------------------------------------------

# The response object contains information returned
# by the Gemini API.
#
# response.text extracts the generated textual answer.
print("\nGemini Response:")
print(response.text)
