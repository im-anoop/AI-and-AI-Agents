
# --------------------------------------------------
# CHUNKING CONFIGURATION
# --------------------------------------------------

# Maximum number of characters in each chunk.
CHUNK_SIZE = 300

# Number of characters shared between consecutive chunks.
CHUNK_OVERLAP = 50


# --------------------------------------------------
# TEXT CHUNKING FUNCTION
# --------------------------------------------------

def split_text_into_chunks(text):

    # Store the generated chunks.
    chunks = []

    # Start position of the current chunk.
    start = 0

    # Total length of the document.
    text_length = len(text)

    # Continue until the entire text is processed.
    while start < text_length:

        # Calculate the end position.
        end = start + CHUNK_SIZE

        # Extract the current text segment.
        chunk = text[start:end]

        # Remove unnecessary spaces.
        chunk = chunk.strip()

        # Store non-empty chunks.
        if chunk:
            chunks.append(chunk)

        # Stop when we reach the end of the document.
        if end >= text_length:
            break

        # Move forward while preserving overlap.
        start = end - CHUNK_OVERLAP

    return chunks
