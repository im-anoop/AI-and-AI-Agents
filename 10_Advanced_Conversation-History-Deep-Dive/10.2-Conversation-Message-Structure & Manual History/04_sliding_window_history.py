
# ============================================================
# CHAPTER 10.2
# LESSON 4: SLIDING WINDOW CONVERSATION HISTORY
# ============================================================


# ------------------------------------------------------------
# 1. SAMPLE CONVERSATION HISTORY
# ------------------------------------------------------------

# We are creating a sample conversation.
#
# Each dictionary represents one message.
# The messages are stored in chronological order.

conversation_history = [

    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi! How can I help?"},

    {"role": "user", "content": "My name is Anoop"},
    {"role": "assistant", "content": "Nice to meet you, Anoop!"},

    {"role": "user", "content": "I am learning AI development"},
    {"role": "assistant", "content": "That's great!"},

    {"role": "user", "content": "I want to learn Agentic AI"},
    {"role": "assistant", "content": "Let's explore Agentic AI!"},

    {"role": "user", "content": "What am I learning?"},
    {"role": "assistant", "content": "You are learning Agentic AI."}
]


# ------------------------------------------------------------
# 2. DISPLAY COMPLETE CONVERSATION
# ------------------------------------------------------------

print("\n========== COMPLETE CONVERSATION ==========")

print("Total messages:", len(conversation_history))

for message in conversation_history:

    print(f'{message["role"]}: {message["content"]}')


# ------------------------------------------------------------
# 3. DEFINE SLIDING WINDOW SIZE
# ------------------------------------------------------------

# We want to retain only the latest 4 messages.
#
# This is a message-count limit, not a token-count limit.
#
# Four messages normally represent two complete exchanges
# when user and assistant messages alternate.

MAX_HISTORY_MESSAGES = 4


# ------------------------------------------------------------
# 4. CREATE SLIDING WINDOW
# ------------------------------------------------------------

def get_recent_history(history, max_messages):

    # Python list slicing allows us to select a portion
    # of a list.
    #
    # history[-4:] means:
    # Start from the fourth-last item and continue to the end.
    #
    # The original history list is not modified.
    
    recent_history = history[-max_messages:]

    return recent_history


# ------------------------------------------------------------
# 5. GET RECENT CONVERSATION
# ------------------------------------------------------------

recent_history = get_recent_history(
    history=conversation_history,
    max_messages=MAX_HISTORY_MESSAGES
)


# ------------------------------------------------------------
# 6. DISPLAY SLIDING WINDOW RESULT
# ------------------------------------------------------------

print("\n========== SLIDING WINDOW RESULT ==========")

print("Original messages:", len(conversation_history))

print("Retained messages:", len(recent_history))

print(
    "Removed messages:",
    len(conversation_history) - len(recent_history)
)

for message in recent_history:

    print(f'{message["role"]}: {message["content"]}')


# ------------------------------------------------------------
# 7. VERIFY ORIGINAL HISTORY
# ------------------------------------------------------------

# We can still access the complete conversation because
# slicing created a new list.

print("\n========== ORIGINAL HISTORY CHECK ==========")

print("Original history messages:", len(conversation_history))
