
"""
context_builder.py

Responsibility:
Convert retrieved memory records into readable text
that can be included in an LLM prompt.
"""


def build_memory_context(retrieved_memories: list[dict]) -> str:

    # Step 1: Check whether the retrieval engine returned
    # any relevant memories.
    #
    # If the list is empty, there is no personal context
    # to provide to Gemini.
    if not retrieved_memories:
        return "No relevant memories found."

    # Step 2: Create an empty list.
    #
    # We will store each formatted memory as a separate
    # string inside this list.
    memory_lines = []

    # Step 3: Iterate through every retrieved memory.
    #
    # Each memory is a dictionary containing fields such as
    # category, key, content, and score.
    for memory in retrieved_memories:

        # Extract the category from the dictionary.
        category = memory["category"]

        # Extract the memory key.
        # Example: programming_language
        memory_key = memory["key"]

        # Extract the actual memory content.
        # Example: Python
        memory_content = memory["content"]

        # Replace underscores with spaces to make the
        # memory key easier for an LLM to read.
        readable_key = memory_key.replace("_", " ")

        # Step 4: Use an f-string to create a readable
        # representation of this individual memory.
        formatted_memory = (
            f"- Category: {category} | "
            f"{readable_key}: {memory_content}"
        )

        # Step 5: Add the formatted memory to our list.
        memory_lines.append(formatted_memory)

    # Step 6: Combine all memory strings into one string.
    #
    # A newline is inserted between every memory record.
    memory_context = "\n".join(memory_lines)

    # Step 7: Return the final context string.
    return memory_context


# --------------------------------------------------
# Testing the Context Builder independently
# --------------------------------------------------

if __name__ == "__main__":

    # Sample output from our memory retrieval engine.
    # We are using sample data here so that we can test
    # this file independently.
    sample_memories = [
        {
            "category": "preferences",
            "key": "programming_language",
            "content": "Python",
            "score": 0.67
        },
        {
            "category": "facts",
            "key": "facts",
            "content": "Learning AI Agent Development",
            "score": 0.33
        }
    ]

    # Call our context builder function.
    context = build_memory_context(sample_memories)

    # Display the generated context.
    print("\nGenerated Memory Context:\n")
    print(context)
