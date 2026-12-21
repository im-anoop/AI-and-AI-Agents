
from sentence_transformers import SentenceTransformer


# Load the embedding model.
# The first execution downloads the model if it is not
# already available in the local Hugging Face cache.
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

embedding_model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts):
    """
    Convert a list of text strings into numerical vectors.

    normalize_embeddings=True normalizes each vector,
    which works well with cosine similarity.
    """

    embeddings = embedding_model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    # Convert NumPy arrays into ordinary Python lists.
    return embeddings.tolist()


def generate_query_embedding(query):
    """
    Convert a single user question into an embedding.
    """

    query_embedding = embedding_model.encode(
        query,
        normalize_embeddings=True
    )

    return query_embedding.tolist()
