
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"

# First independent request
response1 = client.models.generate_content(
    model=MODEL,
    contents="My name is Anoop. Remember my name."
)

print("\nFirst Response:")
print(response1.text)

# Second independent request
response2 = client.models.generate_content(
    model=MODEL,
    contents="What is my name?"
)

print("\nSecond Response:")
print(response2.text)
