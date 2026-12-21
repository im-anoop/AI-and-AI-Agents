import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
    )

client = genai.Client(api_key=API_KEY)


def generate_document_embedding(text: str) -> list[float]:
    """Embed a document chunk for retrieval."""
    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=text,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
    )
    return response.embeddings[0].values


def generate_query_embedding(text: str) -> list[float]:
    """Embed a user question in the same embedding space."""
    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=text,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    )
    return response.embeddings[0].values


def generate_document_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings sequentially; simple and easy to debug."""
    return [generate_document_embedding(text) for text in texts]
