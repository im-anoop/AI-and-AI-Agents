
# ============================================================
# FILE: keyword_extractor.py
# PURPOSE: Extract meaningful keywords from user queries.
# LESSON: Smart Memory Retrieval - Lesson 10
# ============================================================


# Import Python's built-in regular expression module.
# We use it to identify individual words from a sentence.
import re


# ------------------------------------------------------------
# STEP 1: Define Stop Words
# ------------------------------------------------------------

# Stop words are common words that generally do not carry
# significant meaning when searching for relevant memories.
#
# Example:
# "What programming language am I learning?"
#
# Meaningful words:
# ["programming", "language", "learning"]
#
# Unnecessary words:
# ["what", "am", "I"]

STOP_WORDS = {
    "what",
    "is",
    "am",
    "i",
    "my",
    "me",
    "the",
    "a",
    "an",
    "are",
    "was",
    "were",
    "do",
    "does",
    "did",
    "have",
    "has",
    "had",
    "in",
    "on",
    "at",
    "to",
    "of",
    "for",
    "and",
    "or",
    "but",
    "with",
    "about",
    "your",
    "you",
    "can",
    "could",
    "would",
    "should"
}


# ------------------------------------------------------------
# STEP 2: Create Keyword Extraction Function
# ------------------------------------------------------------

def extract_keywords(query: str) -> list[str]:
    """
    Extract meaningful keywords from a user's query.

    Args:
        query (str): The question entered by the user.

    Returns:
        list[str]: A list containing meaningful keywords.
    """

    # Validate the input.
    # If the query is empty or is not a string,
    # return an empty list instead of processing it.
    if not isinstance(query, str) or not query.strip():
        return []

    # Convert the complete query into lowercase.
    # This ensures that Python, PYTHON and python
    # are treated as the same word.
    query = query.lower()

    # Use regular expressions to extract individual words.
    #
    # Example:
    # "What programming language am I learning?"
    #
    # Output:
    # ["what", "programming", "language", "am", "i", "learning"]
    words = re.findall(r"\b\w+\b", query)

    # Remove stop words.
    # Keep only words that can help identify relevant memories.
    keywords = [
        word
        for word in words
        if word not in STOP_WORDS
    ]

    # Remove duplicate keywords while preserving their order.
    #
    # Example:
    # ["python", "learning", "python"]
    #
    # Output:
    # ["python", "learning"]
    keywords = list(dict.fromkeys(keywords))

    # Return the final list of meaningful keywords.
    return keywords


# ------------------------------------------------------------
# STEP 3: Test the Function Independently
# ------------------------------------------------------------

if __name__ == "__main__":

    # Example user questions.
    test_queries = [
        "What programming language am I learning?",
        "What is my profession?",
        "Tell me about my AI Agent development journey",
        "What am I working with?"
    ]

    # Process each question and display extracted keywords.
    for query in test_queries:

        print("\nUser Query:", query)

        # Call our keyword extraction function.
        keywords = extract_keywords(query)

        print("Extracted Keywords:", keywords)
