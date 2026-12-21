
# Import regular expressions.
import re


# Function to clean extracted document text.
def clean_text(text):

    # Replace multiple spaces with a single space.
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines.
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    # Remove unnecessary leading and trailing spaces.
    text = text.strip()

    return text
