import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_CHAT_MODEL", "gemini-2.5-flash")
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
    )

client = genai.Client(api_key=API_KEY)


def generate_answer(prompt: str) -> str:
    """Generate an answer from the RAG prompt."""
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )
    return response.text or "Gemini returned an empty response."
