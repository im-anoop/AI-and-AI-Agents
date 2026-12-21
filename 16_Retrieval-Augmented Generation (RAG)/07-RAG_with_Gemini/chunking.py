import re

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


def split_text_into_chunks(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """
    Split text near sentence boundaries.

    Sizes are character counts, not token counts. Very long individual
    sentences are split into smaller pieces so no chunk grows indefinitely.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be between 0 and chunk_size - 1")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n+", "\n", text).strip()
    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        # Break unusually long sentences into bounded pieces.
        pieces = [
            sentence[i:i + chunk_size]
            for i in range(0, len(sentence), chunk_size)
        ]

        for piece in pieces:
            candidate = f"{current} {piece}".strip() if current else piece

            if len(candidate) <= chunk_size:
                current = candidate
                continue

            if current:
                chunks.append(current)

            overlap = current[-chunk_overlap:] if chunk_overlap and current else ""
            current = f"{overlap} {piece}".strip() if overlap else piece

            # An overlap plus a long piece can exceed the target size.
            if len(current) > chunk_size:
                current = current[-chunk_size:]

    if current:
        chunks.append(current)

    return chunks
