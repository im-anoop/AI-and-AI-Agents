# Import NumPy for numerical calculations.
import numpy as np


# Create the first sample vector.
# This represents a sentence about programming.
vector_1 = np.array([0.21, 0.45, 0.89, 0.12])


# Create the second sample vector.
# This represents another sentence about coding.
vector_2 = np.array([0.23, 0.43, 0.85, 0.15])


# Create the third sample vector.
# This represents an unrelated topic.
vector_3 = np.array([0.91, 0.11, 0.32, 0.76])


# Define a function to calculate cosine similarity.
def cosine_similarity(vector_a, vector_b):

    # Calculate the dot product of both vectors.
    dot_product = np.dot(vector_a, vector_b)

    # Calculate the magnitude (length) of the first vector.
    magnitude_a = np.linalg.norm(vector_a)

    # Calculate the magnitude (length) of the second vector.
    magnitude_b = np.linalg.norm(vector_b)

    # Calculate cosine similarity.
    similarity = dot_product / (magnitude_a * magnitude_b)

    return similarity


# Compare programming-related vectors.
similarity_1 = cosine_similarity(vector_1, vector_2)

# Compare programming and unrelated-topic vectors.
similarity_2 = cosine_similarity(vector_1, vector_3)


# Display the results.
print("Similarity between Vector 1 and Vector 2:")
print(round(similarity_1, 4))

print("\nSimilarity between Vector 1 and Vector 3:")
print(round(similarity_2, 4))