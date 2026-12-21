# Import the cosine similarity function.
from vector_similarity import cosine_similarity

import numpy as np


print("=" * 55)
print("          EMBEDDINGS AND VECTOR SIMILARITY")
print("=" * 55)


# Sample sentence embeddings.
# These are manually created illustrative vectors.
sentences = {
    "I love programming": np.array([0.21, 0.45, 0.89, 0.12]),

    "I enjoy writing code": np.array([0.23, 0.43, 0.85, 0.15]),

    "The weather is cold": np.array([0.91, 0.11, 0.32, 0.76])
}


# Select the first sentence as the comparison sentence.
query = "I love programming"

query_vector = sentences[query]


print(f"\nQuery: {query}")
print("\nSimilarity Results:")
print("-" * 55)


# Compare the query against every sentence.
for sentence, vector in sentences.items():

    # Calculate similarity.
    score = cosine_similarity(query_vector, vector)

    print(f"{sentence}: {score:.4f}")