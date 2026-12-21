
import re


def clean_text(text):
    """
    Clean extracted document text before chunking.

    1. Remove unnecessary spaces and tabs.
    2. Normalize line breaks.
    3. Remove excessive blank lines.
    """

    # Replace multiple spaces or tabs with a single space.
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces before newline characters.
    text = re.sub(r" *\n *", "\n", text)

    # Replace three or more newlines with two newlines.
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove leading and trailing whitespace.
    return text.strip()
