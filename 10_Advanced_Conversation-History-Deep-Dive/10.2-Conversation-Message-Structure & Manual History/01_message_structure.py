
# ============================================================
# CHAPTER 10.2
# LESSON 1: UNDERSTANDING MESSAGE STRUCTURE
# ============================================================

# A conversation message represents one communication
# between a user and an AI assistant.

# We use a Python dictionary to represent one message.
# "role" tells us who sent the message.
# "content" contains the actual message text.

user_message = {
    "role": "user",
    "content": "Hello, my name is Anoop."
}

assistant_message = {
    "role": "assistant",
    "content": "Hello Anoop! Nice to meet you."
}


# ------------------------------------------------------------
# 1. INSPECT INDIVIDUAL MESSAGES
# ------------------------------------------------------------

print("\n========== INDIVIDUAL MESSAGES ==========")

print("User message:", user_message)
print("Assistant message:", assistant_message)


# ------------------------------------------------------------
# 2. ACCESS DICTIONARY VALUES
# ------------------------------------------------------------

# A dictionary value can be accessed using its key.

print("\n========== ACCESS MESSAGE DATA ==========")

print("User role:", user_message["role"])
print("User content:", user_message["content"])

print("Assistant role:", assistant_message["role"])
print("Assistant content:", assistant_message["content"])


# ------------------------------------------------------------
# 3. CREATE CONVERSATION HISTORY
# ------------------------------------------------------------

# A conversation contains multiple messages.
# We use a Python list to maintain their order.
# Each item inside this list is a message dictionary.

conversation_history = [
    user_message,
    assistant_message
]

print("\n========== CONVERSATION HISTORY ==========")

print("Total messages:", len(conversation_history))


# ------------------------------------------------------------
# 4. ITERATE THROUGH CONVERSATION HISTORY
# ------------------------------------------------------------

# A for loop allows us to process each message.
# Every item in this list is a dictionary.

print("\n========== MESSAGE BY MESSAGE ==========")

for message in conversation_history:

    print("\nRole:", message["role"])
    print("Content:", message["content"])


# ------------------------------------------------------------
# 5. ADD ANOTHER MESSAGE
# ------------------------------------------------------------

# append() adds a new item to the end of a Python list.
# This is how our conversation history grows.

new_user_message = {
    "role": "user",
    "content": "What is my name?"
}

conversation_history.append(new_user_message)


print("\n========== UPDATED HISTORY ==========")

print("Total messages:", len(conversation_history))

for message in conversation_history:

    print(f'{message["role"]}: {message["content"]}')
