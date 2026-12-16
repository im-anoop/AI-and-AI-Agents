
# ============================================================
# FILE: relevance_scorer.py
# PURPOSE: Calculate how relevant a stored memory is
#          to the user's query.
# LESSON: Smart Memory Retrieval - Lesson 10
# ============================================================

# Import regular expressions to tokenize memory content
# into individual words.
import re


# ------------------------------------------------------------
# STEP 1: Define Scoring Weights
# ------------------------------------------------------------

# Exact matches receive higher points because they provide
# stronger evidence that a memory is relevant.
EXACT_MATCH_SCORE = 10

# Partial matches receive fewer points because they are
# weaker evidence of relevance.
PARTIAL_MATCH_SCORE = 3


# ------------------------------------------------------------
# STEP 2: Create a Text Normalization Function
# ------------------------------------------------------------

def normalize_text(text: str) -> list[str]:

    # Convert text to lowercase.
    text = text.lower()

    # Replace underscores and hyphens with spaces.
    # This ensures programming_language becomes
    # programming language.
    text = re.sub(r"[_-]", " ", text)

    # Extract individual words.
    words = re.findall(r"\b[a-z0-9]+\b", text)

    return words


# ------------------------------------------------------------
# STEP 3: Create the Relevance Scoring Function
# ------------------------------------------------------------

def calculate_relevance_score(
    keywords: list[str],
    memory_content: str,
    memory_key: str = ""
) -> float:
    """
    Calculate how relevant a memory is to extracted keywords.

    Args:
        keywords: Keywords extracted from the user query.
        memory_content: Actual stored memory value.
        memory_key: Optional JSON key describing the memory.

    Returns:
        float: Normalized relevance score between 0 and 1.
    """

    # If there are no keywords, there is nothing to compare.
    if not keywords:
        return 0.0

    # Normalize the memory content into individual words.
    content_words = normalize_text(memory_content)

    # Normalize the memory key separately.
    # Example: programming_language becomes
    # ["programming", "language"].
    key_words = normalize_text(memory_key)

    # Combine both sources of searchable information.
    all_memory_words = content_words + key_words

    # Store the total score accumulated by matching keywords.
    total_score = 0

    # Process every keyword extracted from the user query.
    for keyword in keywords:

        # Normalize the keyword to maintain consistent comparisons.
        keyword = keyword.lower()

        # ----------------------------------------------------
        # EXACT MATCH
        # ----------------------------------------------------

        # Check whether the complete keyword exists in the
        # memory content or its associated JSON key.
        if keyword in all_memory_words:

            # Award exact match points.
            total_score += EXACT_MATCH_SCORE

        # ----------------------------------------------------
        # PARTIAL MATCH
        # ----------------------------------------------------

        # If an exact match is not available, check whether
        # the keyword partially matches a stored word.
        #
        # Example:
        # Query keyword: learn
        # Stored word: learning
        #
        # This is a partial match.
        elif any(
            len(keyword) >= 4
            and len(word) >= 4
            and (
                keyword in word
                or word in keyword
            )
            for word in all_memory_words
        ):

            # Award fewer points for partial matches.
            total_score += PARTIAL_MATCH_SCORE

    # --------------------------------------------------------
    # STEP 4: Normalize the Final Score
    # --------------------------------------------------------

    # Calculate the maximum possible score.
    # Each query keyword can contribute 10 points.
    maximum_score = len(keywords) * EXACT_MATCH_SCORE

    # Convert the score into a value between 0 and 1.
    normalized_score = total_score / maximum_score

    # Return the final relevance score.
    return round(normalized_score, 2)


# ------------------------------------------------------------
# STEP 5: Test the Scoring Function Independently
# ------------------------------------------------------------

if __name__ == "__main__":

    # Simulate keywords returned by keyword_extractor.py.
    query_keywords = [
        "programming",
        "language",
        "learning"
    ]

    # Create sample memory records.
    # These records are for testing only.
    test_memories = [
        {
            "key": "programming_language",
            "content": "Python"
        },
        {
            "key": "facts",
            "content": "Learning AI Agent Development"
        },
        {
            "key": "facts",
            "content": "Working with Gemini API"
        },
        {
            "key": "profession",
            "content": "Sitecore Developer"
        }
    ]

    # Compare every memory against the extracted keywords.
    for memory in test_memories:

        # Calculate the relevance score.
        score = calculate_relevance_score(
            keywords=query_keywords,
            memory_content=memory["content"],
            memory_key=memory["key"]
        )

        # Display the memory and its calculated score.
        print("\nMemory:", memory["content"])
        print("Memory Key:", memory["key"])
        print("Relevance Score:", score)
