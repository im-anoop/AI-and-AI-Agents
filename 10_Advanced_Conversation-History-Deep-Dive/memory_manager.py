
import json
from pathlib import Path


# ---------------------------------------------------------
# STEP 1: DEFINE MEMORY STORAGE LOCATION
# ---------------------------------------------------------

# __file__ represents the location of this Python file.
# resolve() converts it into an absolute path.
#
# parent gives us the current folder:
# 02_JSON-Persistent-Memory
#
# We then navigate to storage/user_memory.json.

BASE_DIR = Path(__file__).resolve().parent

MEMORY_FILE = BASE_DIR / "storage" / "user_memory.json"


# ---------------------------------------------------------
# STEP 2: DEFINE DEFAULT MEMORY STRUCTURE
# ---------------------------------------------------------

# This structure will be used when:
# 1. The JSON file doesn't exist.
# 2. We need to initialize a new user's memory.

DEFAULT_MEMORY = {
    "user_id": "default_user",
    "profile": {},
    "preferences": {},
    "facts": []
}


# ---------------------------------------------------------
# STEP 3: LOAD MEMORY
# ---------------------------------------------------------

def load_memory():

    """
    Reads existing user memory from the JSON file.

    Returns:
        dict: User memory as a Python dictionary.
    """

    # Check whether the memory file already exists.
    if not MEMORY_FILE.exists():

        # Create the storage directory if necessary.
        MEMORY_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Initialize the JSON file with default memory.
        save_memory(DEFAULT_MEMORY)

        return DEFAULT_MEMORY.copy()

    # Open the existing JSON file in read mode.
    with open(MEMORY_FILE, "r", encoding="utf-8") as file:

        # json.load() converts JSON data into
        # a Python dictionary.
        memory = json.load(file)

    # Return the loaded memory to the caller.
    return memory


# ---------------------------------------------------------
# STEP 4: SAVE MEMORY
# ---------------------------------------------------------

def save_memory(memory):

    """
    Saves the updated Python dictionary into JSON storage.

    Args:
        memory (dict): Updated user memory.
    """

    # Ensure that the storage directory exists.
    MEMORY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Open the JSON file in write mode.
    # Existing content will be replaced.
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:

        # json.dump() converts the Python dictionary
        # into JSON format and writes it to the file.
        #
        # indent=4 makes the JSON human-readable.
        # ensure_ascii=False preserves Unicode characters.
        json.dump(
            memory,
            file,
            indent=4,
            ensure_ascii=False
        )


# ---------------------------------------------------------
# STEP 5: UPDATE USER PROFILE
# ---------------------------------------------------------

def update_profile(key, value):

    """
    Adds or updates a profile property.

    Example:
        update_profile("name", "Anoop")
        update_profile("profession", "Sitecore Developer")
    """

    # Retrieve the existing memory.
    memory = load_memory()

    # Update the requested profile property.
    #
    # If the key already exists, its value is replaced.
    # Otherwise, a new property is created.
    memory["profile"][key] = value

    # Persist the updated memory.
    save_memory(memory)

    print(f"Profile updated: {key} = {value}")


# ---------------------------------------------------------
# STEP 6: UPDATE USER PREFERENCES
# ---------------------------------------------------------

def update_preference(key, value):

    """
    Adds or updates a user preference.

    Example:
        update_preference("language", "Python")
    """

    memory = load_memory()

    # Update the requested preference.
    memory["preferences"][key] = value

    # Save changes to persistent storage.
    save_memory(memory)

    print(f"Preference updated: {key} = {value}")


# ---------------------------------------------------------
# STEP 7: ADD IMPORTANT USER FACTS
# ---------------------------------------------------------

def add_fact(fact):

    """
    Adds an important fact to the user's memory.

    Avoids storing duplicate facts.
    """

    memory = load_memory()

    # Normalize whitespace before checking duplicates.
    fact = fact.strip()

    if not fact:
        return

    # Only add the fact if it doesn't already exist.
    if fact not in memory["facts"]:

        memory["facts"].append(fact)

        # Save the updated facts.
        save_memory(memory)

        print(f"New fact saved: {fact}")

    else:

        print("Fact already exists.")


# ---------------------------------------------------------
# STEP 8: RETRIEVE COMPLETE USER MEMORY
# ---------------------------------------------------------

def get_memory():

    """
    Returns the complete stored user memory.

    Useful when building context for Gemini.
    """

    return load_memory()

def update_memory(extracted_memory):
    """
    Merge newly extracted information into existing JSON memory.

    We load the existing memory once, update it, and save it once.
    Existing information is preserved unless a new value updates
    the same profile or preference key.
    """

    # Load existing persistent memory from JSON.
    memory = load_memory()

    # Extract profile and preference dictionaries safely.
    profile = extracted_memory.get("profile", {})
    preferences = extracted_memory.get("preferences", {})
    facts = extracted_memory.get("facts", [])

    # Update profile only when a non-empty string value exists.
    # Example: {"name": "Anoop"}
    if isinstance(profile, dict):
        for key, value in profile.items():
            if isinstance(key, str) and isinstance(value, str) and value.strip():
                memory["profile"][key] = value.strip()

    # Update preferences using the same approach.
    # Example: {"programming_language": "Python"}
    if isinstance(preferences, dict):
        for key, value in preferences.items():
            if isinstance(key, str) and isinstance(value, str) and value.strip():
                memory["preferences"][key] = value.strip()

    # Add new facts without creating duplicates.
    # Example: ["Learning AI Agent Development"]
    if isinstance(facts, list):
        for fact in facts:
            if isinstance(fact, str) and fact.strip():
                cleaned_fact = fact.strip()

                if cleaned_fact not in memory["facts"]:
                    memory["facts"].append(cleaned_fact)

    # Save the complete updated memory to JSON.
    save_memory(memory)

    return memory