
# --------------------------------------------------
# 1. CREATE MULTIPLE CONVERSATION SESSIONS
# --------------------------------------------------

# The outer dictionary stores all conversation sessions.
# Each dictionary key represents a unique session ID.

sessions = {

    # First conversation session
    "python_learning": {

        "session_name": "Python Learning",

        # Each session maintains its own conversation history.
        "conversation_history": [
            {
                "role": "user",
                "content": "I am learning Python."
            },
            {
                "role": "assistant",
                "content": "Great! Let's learn Python."
            }
        ]
    },

    # Second conversation session
    "sitecore_development": {

        "session_name": "Sitecore Development",

        "conversation_history": [
            {
                "role": "user",
                "content": "Explain Sitecore XM Cloud."
            },
            {
                "role": "assistant",
                "content": "XM Cloud is a SaaS CMS."
            }
        ]
    },

    # Third conversation session
    "agentic_ai": {

        "session_name": "Agentic AI",

        "conversation_history": [
            {
                "role": "user",
                "content": "What is Agentic AI?"
            },
            {
                "role": "assistant",
                "content": "Agentic AI involves autonomous AI agents."
            }
        ]
    }
}


# --------------------------------------------------
# 2. DISPLAY ALL AVAILABLE SESSIONS
# --------------------------------------------------

print("\n========== AVAILABLE SESSIONS ==========")

# .items() gives us both the session ID and its data.
for session_id, session_data in sessions.items():

    print(f"\nSession ID: {session_id}")

    print(f"Session Name: {session_data['session_name']}")

    print(
        f"Total Messages: "
        f"{len(session_data['conversation_history'])}"
    )


# --------------------------------------------------
# 3. SELECT ONE CONVERSATION SESSION
# --------------------------------------------------

# Imagine the user wants to continue Python learning.
selected_session_id = "python_learning"

# Retrieve only the selected session.
selected_session = sessions[selected_session_id]

print("\n========== SELECTED SESSION ==========")

print(f"Session: {selected_session['session_name']}")


# --------------------------------------------------
# 4. DISPLAY SELECTED SESSION HISTORY
# --------------------------------------------------

print("\n========== CONVERSATION HISTORY ==========")

for message in selected_session["conversation_history"]:

    print(f"{message['role']}: {message['content']}")


# --------------------------------------------------
# 5. APPEND A NEW MESSAGE TO SELECTED SESSION
# --------------------------------------------------

# Add a new user message to Python Learning.
new_message = {
    "role": "user",
    "content": "I have completed Python lists."
}

selected_session["conversation_history"].append(new_message)


# --------------------------------------------------
# 6. VERIFY SESSION ISOLATION
# --------------------------------------------------

print("\n========== UPDATED SESSION ==========")

print(
    "Python Learning messages:",
    len(sessions["python_learning"]["conversation_history"])
)

print(
    "Sitecore Development messages:",
    len(sessions["sitecore_development"]["conversation_history"])
)

print(
    "Agentic AI messages:",
    len(sessions["agentic_ai"]["conversation_history"])
)
