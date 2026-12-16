
# ==================================================
# LESSON 07.2
# DYNAMIC CONVERSATION SESSION CREATION & SWITCHING
# ==================================================


# --------------------------------------------------
# 1. INITIAL SESSION DATA
# --------------------------------------------------

# This dictionary stores all conversations.
# Each session has its own ID, name and message history.

sessions = {

    "python_learning": {
        "session_name": "Python Learning",
        "conversation_history": []
    },

    "sitecore_development": {
        "session_name": "Sitecore Development",
        "conversation_history": []
    },

    "agentic_ai": {
        "session_name": "Agentic AI",
        "conversation_history": []
    }
}


# --------------------------------------------------
# 2. CREATE A NEW SESSION
# --------------------------------------------------

def create_session():

    print("\n========== CREATE NEW SESSION ==========")

    # Ask the user for a unique session ID.
    session_id = input("Enter Session ID: ").strip().lower()

    # Validate empty input.
    if not session_id:
        print("Session ID cannot be empty.")
        return

    # Check whether this ID already exists.
    if session_id in sessions:
        print("A session with this ID already exists.")
        return

    # Ask for a human-readable session name.
    session_name = input("Enter Session Name: ").strip()

    if not session_name:
        print("Session name cannot be empty.")
        return

    # Dynamically add a new dictionary entry.
    sessions[session_id] = {

        "session_name": session_name,

        # Every new session starts with an empty history.
        "conversation_history": []
    }

    print("\nSession created successfully!")


# --------------------------------------------------
# 3. DISPLAY ALL AVAILABLE SESSIONS
# --------------------------------------------------

def display_sessions():

    print("\n========== AVAILABLE SESSIONS ==========")

    # Check whether any sessions exist.
    if not sessions:
        print("No sessions available.")
        return

    # Iterate through every session.
    for session_id, session_data in sessions.items():

        print(f"\nSession ID: {session_id}")

        print(f"Session Name: {session_data['session_name']}")

        print(
            "Total Messages:",
            len(session_data["conversation_history"])
        )


# --------------------------------------------------
# 4. SELECT AN EXISTING SESSION
# --------------------------------------------------

def select_session():

    print("\n========== SELECT SESSION ==========")

    # Convert dictionary entries into a list
    # so we can display numbered choices.
    session_items = list(sessions.items())

    if not session_items:
        print("No sessions available.")
        return None

    # Display numbered sessions.
    for index, (session_id, session_data) in enumerate(
        session_items, start=1
    ):

        print(
            f"{index}. {session_data['session_name']} "
            f"({session_id})"
        )

    # Get the user's choice.
    choice = input("\nSelect a session number: ").strip()

    # Validate that the input contains a number.
    if not choice.isdigit():
        print("Please enter a valid number.")
        return None

    # Convert input string into integer.
    choice = int(choice)

    # Check whether the selected number is valid.
    if choice < 1 or choice > len(session_items):
        print("Invalid session selection.")
        return None

    # Retrieve the selected session ID.
    selected_session_id = session_items[choice - 1][0]

    print("\nSelected session successfully!")

    return selected_session_id


# --------------------------------------------------
# 5. CHAT INSIDE THE SELECTED SESSION
# --------------------------------------------------

def chat_with_session(session_id):

    # Retrieve the selected session dictionary.
    selected_session = sessions[session_id]

    print("\n========== SESSION CHAT ==========")

    print("Session:", selected_session["session_name"])

    print("Type 'back' to return to the main menu.")

    # Keep accepting messages until the user types back.
    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() == "back":
            print("Returning to session menu...")
            break

        if not user_input:
            print("Please enter a message.")
            continue

        # Store the user's message in this session only.
        selected_session["conversation_history"].append({
            "role": "user",
            "content": user_input
        })

        # For now, simulate an assistant response.
        # Gemini integration comes in Lesson 07.4.
        assistant_response = f"You said: {user_input}"

        print("\nAssistant:", assistant_response)

        # Store the assistant response.
        selected_session["conversation_history"].append({
            "role": "assistant",
            "content": assistant_response
        })


# --------------------------------------------------
# 6. MAIN APPLICATION MENU
# --------------------------------------------------

def main():

    print("\n========== CONVERSATION SESSION MANAGER ==========")

    while True:

        print("\n1. Create New Session")
        print("2. View All Sessions")
        print("3. Select Existing Session")
        print("4. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":

            create_session()

        elif choice == "2":

            display_sessions()

        elif choice == "3":

            selected_session_id = select_session()

            # Only open chat if selection was successful.
            if selected_session_id is not None:

                chat_with_session(selected_session_id)

        elif choice == "4":

            print("\nExiting Session Manager. Goodbye!")

            break

        else:

            print("Invalid choice. Please select 1, 2, 3 or 4.")


# --------------------------------------------------
# 7. APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    main()
