
# --------------------------------------------------
# BASIC KEYWORD RETRIEVAL
# --------------------------------------------------

def retrieve_documents(query, chunks, top_k=3):

    # Convert the query into lowercase words.
    query_words = set(query.lower().split())

    # Store matching results.
    results = []

    # Examine every chunk.
    for chunk in chunks:

        # Convert the chunk into lowercase words.
        chunk_words = set(chunk.lower().split())

        # Count matching words.
        matching_words = query_words.intersection(chunk_words)

        # Calculate a simple keyword score.
        score = len(matching_words)

        # Store chunks with matching words.
        if score > 0:

            results.append({
                "chunk": chunk,
                "score": score
            })

    # Sort chunks by matching score.
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # Return the top matching chunks.
    return results[:top_k]
