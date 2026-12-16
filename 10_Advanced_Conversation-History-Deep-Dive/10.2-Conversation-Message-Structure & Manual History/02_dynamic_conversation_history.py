
# ============================================================
# CHAPTER 10.2
# LESSON 2: DYNAMIC CONVERSATION HISTORY
# ============================================================

# In the previous lesson, we manually created messages.
#
# Now we will create messages dynamically while the
# chatbot is running.
#
# IMPORTANT:
# We are not connecting Gemini yet.
# The bot response will be simulated so that we can
# understand how Python manages conversation history.


# ------------------------------------------------------------
# 1. INITIALIZE CONVERSATION HISTORY
# ------------------------------------------------------------

# An empty list means that no messages have been exchanged yet.
#
# As the conversation continues, we will append user and
# assistant messages to this list.

conversation_history = []

print("\n========== DYNAMIC CONVERSATION CHATBOT ==========")
print("Type 'exit' to stop the conversation.")


# ------------------------------------------------------------
# 2. START THE CHAT LOOP
# ------------------------------------------------------------

# while True creates a continuous loop.
#
# The chatbot will keep accepting messages until we
# explicitly stop the loop using break.

while True:

    # --------------------------------------------------------
    # STEP A: ACCEPT USER INPUT
    # --------------------------------------------------------

    # input() waits for the user to type something.
    # strip() removes unnecessary spaces from the beginning
    # and end of the entered text.

    user_input = input("\nYou: ").strip()


    # --------------------------------------------------------
    # STEP B: CHECK EXIT CONDITION
    # --------------------------------------------------------

    # If the user types exit, we stop the loop.
    #
    # break immediately terminates the current loop.

    if user_input.lower() == "exit":

        print("\nChat ended.")

        break


    # --------------------------------------------------------
    # STEP C: HANDLE EMPTY INPUT
    # --------------------------------------------------------

    # If the user presses Enter without typing anything,
    # there is no message to process.
    #
    # continue skips the remaining code in this iteration
    # and starts the next loop iteration.

    if not user_input:

        print("Please enter a message.")

        continue


    # --------------------------------------------------------
    # STEP D: CREATE USER MESSAGE
    # --------------------------------------------------------

    # We create a dictionary dynamically.
    #
    # The role identifies who sent this message.
    # The content contains the actual user input.

    user_message = {
        "role": "user",
        "content": user_input
    }


    # --------------------------------------------------------
    # STEP E: ADD USER MESSAGE TO HISTORY
    # --------------------------------------------------------

    # append() adds the user message to the end of the list.
    #
    # Our conversation history now contains the latest
    # user message.

    conversation_history.append(user_message)


    # --------------------------------------------------------
    # STEP F: GENERATE A SIMULATED BOT RESPONSE
    # --------------------------------------------------------

    # We are not calling an AI model in this lesson.
    #
    # We are simply creating a response using Python.
    # This helps us focus on conversation management.

    assistant_response = f"You said: {user_input}"


    # --------------------------------------------------------
    # STEP G: CREATE ASSISTANT MESSAGE
    # --------------------------------------------------------

    # Just like the user message, the assistant response
    # is also represented as a dictionary.

    assistant_message = {
        "role": "assistant",
        "content": assistant_response
    }


    # --------------------------------------------------------
    # STEP H: ADD ASSISTANT MESSAGE TO HISTORY
    # --------------------------------------------------------

    # We append the assistant response to the same list.
    #
    # Now the history contains both sides of the exchange.

    conversation_history.append(assistant_message)


    # --------------------------------------------------------
    # STEP I: DISPLAY ASSISTANT RESPONSE
    # --------------------------------------------------------

    print("\nBot:", assistant_response)


    # --------------------------------------------------------
    # STEP J: DISPLAY CURRENT HISTORY
    # --------------------------------------------------------

    # len() returns the total number of messages.
    #
    # Every successful exchange adds:
    # 1 user message
    # 1 assistant message

    print("\n---------- HISTORY DEBUG ----------")

    print("Total messages:", len(conversation_history))


    # Print every message stored in the conversation history.

    for message in conversation_history:

        print(f'{message["role"]}: {message["content"]}')


# ------------------------------------------------------------
# 3. DISPLAY FINAL CONVERSATION HISTORY
# ------------------------------------------------------------

# This section runs after the while loop ends.
#
# Because we used break when the user typed exit,
# Python continues executing from here.

print("\n========== FINAL CONVERSATION SUMMARY ==========")

print("Total messages:", len(conversation_history))

for message in conversation_history:

    print(f'{message["role"]}: {message["content"]}')
    
# ------------------------------------------------------------
# 4. ACCESS A PREVIOUS USER MESSAGE
# ------------------------------------------------------------

print("\n========== ACCESS PREVIOUS MESSAGE ==========")

# conversation_history is a list.
# Each item inside it is a dictionary.
#
# Index 0 means the first message.
# Index 1 means the second message.
# Index -1 means the last message.

print("First message:", conversation_history[0]["content"])

print("Last message:", conversation_history[-1]["content"])
