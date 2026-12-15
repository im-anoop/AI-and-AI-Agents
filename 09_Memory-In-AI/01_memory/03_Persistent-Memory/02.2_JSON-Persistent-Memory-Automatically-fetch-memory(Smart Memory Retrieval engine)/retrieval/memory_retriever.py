
"""
memory_retriever.py

This module retrieves relevant memories from the user's
persistent JSON memory.

It combines:
1. keyword_extractor.py
2. relevance_scorer.py

The final result contains only the most relevant memories.
"""

import json
from pathlib import Path

# Import our previously created functions.
# These imports use the retrieval package from the project root.
from retrieval.keyword_extractor import extract_keywords
from retrieval.relevance_scorer import calculate_relevance_score


def flatten_memories(memory_data: dict) -> list[dict]:
    """
    Convert nested JSON memory into individual searchable records.

    Example input:
    {
        "profile": {
            "name": "Anoop",
            "profession": "Sitecore Developer"
        },
        "preferences": {
            "programming_language": "Python"
        },
        "facts": [
            "Learning AI Agent Development"
        ]
    }

    Example output:
    [
        {
            "category": "profile",
            "key": "name",
            "content": "Anoop"
        },
        {
            "category": "profile",
            "key": "profession",
            "content": "Sitecore Developer"
        }
    ]
    """

    # This list will store all individual memory records.
    records = []

    # Go through each top-level section of the JSON.
    for category, value in memory_data.items():

        # user_id identifies the user; it is not a searchable memory.
        if category == "user_id":
            continue

        # Case 1: The value is a nested dictionary.
        # Example: profile or preferences.
        if isinstance(value, dict):

            # Extract each key-value pair from the dictionary.
            for key, content in value.items():

                records.append({
                    "category": category,
                    "key": key,
                    "content": str(content)
                })

        # Case 2: The value is a list.
        # Example: facts.
        elif isinstance(value, list):

            # Each list item becomes a separate memory record.
            for item in value:

                records.append({
                    "category": category,
                    "key": category,
                    "content": str(item)
                })

        # Case 3: The value is a simple data type.
        # Example: a string, number, or boolean.
        elif isinstance(value, (str, int, float, bool)):

            records.append({
                "category": category,
                "key": category,
                "content": str(value)
            })

    return records


def sort_memories(scored_memories: list[dict]) -> list[dict]:
    """
    Sort memory records by relevance score.

    reverse=True means the highest score comes first.
    """

    return sorted(
        scored_memories,
        key=lambda memory: memory["score"],
        reverse=True
    )


def get_top_memories(
    sorted_memories: list[dict],
    top_k: int = 3
) -> list[dict]:
    """
    Return only the top K memories.

    For example:
    top_k=3 returns at most three relevant memories.
    """

    if top_k <= 0:
        return []

    return sorted_memories[:top_k]


def retrieve_memories(
    memory_data: dict,
    query: str,
    top_k: int = 3
) -> list[dict]:
    """
    Main retrieval function.

    Steps:
    1. Extract keywords from the user query.
    2. Flatten the JSON memory.
    3. Calculate the relevance score for each memory.
    4. Ignore memories with zero relevance.
    5. Sort memories by score.
    6. Return the top K memories.
    """

    # Step 1: Extract meaningful keywords from the query.
    keywords = extract_keywords(query)

    # If no keywords are found, there is nothing to retrieve.
    if not keywords:
        return []

    # Step 2: Convert nested JSON into individual records.
    memory_records = flatten_memories(memory_data)

    # This list will contain records along with their scores.
    scored_memories = []

    # Step 3: Calculate the relevance score for each memory.
    for memory in memory_records:

        score = calculate_relevance_score(
            keywords=keywords,
            memory_content=memory["content"],
            memory_key=memory["key"]
        )

        # Step 4: Ignore memories that have no relevance.
        if score > 0:

            # Create a new record containing the original memory
            # fields and its calculated relevance score.
            scored_memory = {
                **memory,
                "score": score
            }

            scored_memories.append(scored_memory)

    # Step 5: Sort memories from highest to lowest score.
    sorted_memories = sort_memories(scored_memories)

    # Step 6: Return only the requested number of memories.
    return get_top_memories(sorted_memories, top_k)


# --------------------------------------------------
# TESTING
# --------------------------------------------------

if __name__ == "__main__":

    # Find the storage folder relative to this Python file.
    # This works when the module is executed from the project root.
    project_root = Path(__file__).resolve().parent.parent

    memory_file = project_root / "storage" / "user_memory.json"

    # Open and load the JSON file as a Python dictionary.
    with open(memory_file, "r", encoding="utf-8") as file:
        memory_data = json.load(file)

    # Example user question.
    user_query = "What programming language am I learning?"

    # Retrieve the three most relevant memories.
    results = retrieve_memories(
        memory_data=memory_data,
        query=user_query,
        top_k=3
    )

    # Display the results.
    print("\nUser Query:", user_query)

    print("\nRetrieved Memories:")

    for memory in results:

        print("\nCategory:", memory["category"])
        print("Memory Key:", memory["key"])
        print("Memory Content:", memory["content"])
        print("Relevance Score:", memory["score"])
