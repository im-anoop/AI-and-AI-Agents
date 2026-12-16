import pypandoc

markdown = r"""# Chapter 10.2 — Conversation Message Structure & Manual History

**Learning track:** Python + Google Gemini SDK  
**Project folder:** `10_Advanced_Conversation-History-Deep-Dive/10.2-Conversation-Message-Structure & Manual History`  
**Gemini model used in this learning series:** `gemini-3.5-flash-lite`

---

## Chapter objectives

By the end of this chapter, you should understand how to:

- Represent messages with Python dictionaries.
- Store an ordered conversation using a Python list.
- Build conversation history dynamically.
- Convert application-managed messages into Gemini `Content` objects.
- Send manually managed history to Gemini.
- Limit history with a sliding window.
- Summarize older conversation messages.
- Persist summaries and active history in JSON.
- Separate conversations into independent sessions.
- Create, select, switch, and persist multiple sessions.

## Learning roadmap

| Lesson | Topic | Main outcome |
|---|---|---|
| 01 | Message Structure | Understand message dictionaries and history lists |
| 02 | Dynamic Conversation History | Append messages as a conversation develops |
| 03 | Gemini Manual History | Convert internal history into Gemini request format |
| 04 | Sliding Window History | Keep only the most recent messages |
| 05 | Conversation Summarization | Compress older history into a summary |
| 06 | Persistent Conversation History | Save and restore one conversation using JSON |
| 07.1 | Multiple Sessions with Dictionaries | Store independent conversations |
| 07.2 | Dynamic Session Creation and Switching | Create, list, and select sessions interactively |
| 07.3 | Persistent Multiple Sessions | Save and restore all sessions using JSON |

> Lesson 07.2 was provided as an implementation but the output shared during the learning session was still from Lesson 07.1. Lesson 07.3 was provided for implementation; its run and restart test are still pending.

---

# Part 1 — Message Structure

## 1.1 What is a conversation message?

A conversation is made up of individual messages. Each message has information such as:

- `role`: who sent the message.
- `content`: the actual text.

A simple Python dictionary represents one message:

```python
message = {
    "role": "user",
    "content": "Hello, how are you?"
}
```

The assistant's reply can use the same structure:

```python
message = {
    "role": "assistant",
    "content": "I'm doing well. How can I help?"
}
```

The role identifies the speaker. The content stores what they said.

## 1.2 Store messages in a list

A conversation contains multiple messages in chronological order. A Python list is suitable because it preserves order and supports adding new items.

```python
conversation_history = [
    {
        "role": "user",
        "content": "Hello"
    },
    {
        "role": "assistant",
        "content": "Hi! How can I help?"
    },
    {
        "role": "user",
        "content": "What is Python?"
    }
]
```

The structure is:

```text
conversation_history (list)
│
├── [0] (dictionary)
│   ├── role: user
│   └── content: Hello
│
├── [1] (dictionary)
│   ├── role: assistant
│   └── content: Hi! How can I help?
│
└── [2] (dictionary)
    ├── role: user
    └── content: What is Python?
```

## 1.3 Access nested values

```python
print(conversation_history[0]["role"])
print(conversation_history[0]["content"])
print(conversation_history[-1]["content"])
```

- `conversation_history[0]` retrieves the first dictionary.
- `["content"]` retrieves a value from that dictionary.
- `[-1]` retrieves the last list item.

## 1.4 Iterate through history

```python
for message in conversation_history:
    print(message["role"], ":", message["content"])
```

## 1.5 Add a message

```python
new_message = {
    "role": "user",
    "content": "I am learning AI development."
}

conversation_history.append(new_message)
```

`append()` adds the new message to the end of the list.

### Key takeaway

A dictionary represents one message. A list of dictionaries represents an ordered conversation.

---

# Part 2 — Dynamic Conversation History

## 2.1 Why dynamic history?

A chatbot cannot know all future messages in advance. It must accept input, create message objects, and append them as the conversation happens.

The basic flow is:

```text
User input
    |
    v
Create user message dictionary
    |
    v
Append to conversation_history
    |
    v
Generate assistant response
    |
    v
Create assistant message dictionary
    |
    v
Append to conversation_history
    |
    v
Wait for next user input
```

## 2.2 Important Python concepts

| Python concept | Purpose |
|---|---|
| `while True` | Keep the chatbot running |
| `input()` | Read user input |
| `.strip()` | Remove surrounding whitespace |
| `.lower()` | Normalize text for comparisons |
| `if` | Check exit conditions |
| `continue` | Skip the rest of the current loop iteration |
| `.append()` | Add a message to history |
| `len()` | Count messages |

## 2.3 Simplified implementation

```python
conversation_history = []

while True:

    user_input = input("You: ").strip()

    if user_input.lower() == "exit":
        break

    if not user_input:
        continue

    # Store the user's message.
    conversation_history.append({
        "role": "user",
        "content": user_input
    })

    # Simulate an assistant response for this Python exercise.
    assistant_response = f"You said: {user_input}"

    print("Assistant:", assistant_response)

    # Store the assistant's response.
    conversation_history.append({
        "role": "assistant",
        "content": assistant_response
    })

print("Total messages:", len(conversation_history))
```

This exercise uses a simulated response. It teaches Python history management before introducing an AI API.

## 2.4 Why does the message count increase by two?

One completed exchange normally adds:

1. One user message.
2. One assistant message.

Therefore, after three completed exchanges, the history contains six messages.

### Key takeaway

The conversation history is dynamic: it grows as new user and assistant messages are appended.

---

# Part 3 — Gemini Manual History

## 3.1 What is manual history?

In a manually managed conversation, the application owns the history.

The application:

1. Stores user messages.
2. Stores assistant messages.
3. Converts history into the provider's request format.
4. Sends the history with a new request.
5. Extracts and stores the assistant response.

This differs from an SDK-managed chat session, where the SDK manages conversation state and history for the application.

## 3.2 Internal application format

The application can use a simple, provider-independent structure:

```python
conversation_history = [
    {
        "role": "user",
        "content": "My name is Anoop."
    },
    {
        "role": "assistant",
        "content": "Nice to meet you!"
    }
]
```

The internal assistant role is `assistant`.

Gemini's conversation content uses `model` for assistant-generated messages. Therefore, a conversion step is needed.

## 3.3 Convert internal history to Gemini format

```python
from google.genai import types


def convert_history_to_gemini_format(history):

    gemini_history = []

    for message in history:

        # Translate the application's assistant role
        # into Gemini's model role.
        if message["role"] == "assistant":
            gemini_role = "model"
        else:
            gemini_role = "user"

        # Create a Gemini Content object for each message.
        gemini_message = types.Content(
            role=gemini_role,
            parts=[
                types.Part.from_text(text=message["content"])
            ]
        )

        gemini_history.append(gemini_message)

    return gemini_history
```

The conversion looks like this:

```text
Application message                 Gemini Content
--------------------                --------------
role = user                         role = user
role = assistant                    role = model
content = text                      parts = [Part.from_text(text)]
```

## 3.4 Send manual history to Gemini

The central request pattern is:

```python
response = client.models.generate_content(
    model=MODEL,
    contents=gemini_history
)
```

The complete application flow is:

```text
Python conversation_history
          |
          v
convert_history_to_gemini_format()
          |
          v
Gemini Content objects
          |
          v
client.models.generate_content()
          |
          v
Gemini response
          |
          v
Append assistant response to Python history
```

After receiving the response, store the assistant's text in the application's own history:

```python
assistant_response = response.text

conversation_history.append({
    "role": "assistant",
    "content": assistant_response
})
```

### Key takeaway

Manual history gives the application control over what context is sent to Gemini. It also means the application is responsible for storing, trimming, summarizing, and restoring that history.

---

# Part 4 — Sliding Window History

## 4.1 Why limit conversation history?

As a conversation grows, sending every previous message can increase token usage, latency, and cost. A sliding window keeps only a recent portion of the conversation.

For example, suppose history contains ten messages and the maximum retained count is four.

```python
MAX_HISTORY_MESSAGES = 4

recent_history = conversation_history[-MAX_HISTORY_MESSAGES:]
```

The slice `[-4:]` means: take the last four elements.

## 4.2 Example

```text
Original history:
[M1, M2, M3, M4, M5, M6, M7, M8, M9, M10]

Retained history:
[M7, M8, M9, M10]

Removed from the retained window:
[M1, M2, M3, M4, M5, M6]
```

## 4.3 Important: slicing creates a new list

```python
recent_history = conversation_history[-4:]
```

This creates a new list containing references to the selected elements. It does not remove elements from the original list.

To replace the original history:

```python
conversation_history = conversation_history[-4:]
```

These two statements have different effects:

| Statement | Effect |
|---|---|
| `recent_history = history[-4:]` | Creates a separate list |
| `history = history[-4:]` | Reassigns the history variable to the recent list |

## 4.4 Limitation of a message-count window

A four-message window is not a four-token window. Messages can have very different lengths.

A simple sliding window can also remove important facts, such as a user's name or long-term goal.

### Key takeaway

A sliding window controls the number of retained messages, but it does not preserve every important fact. Summarization can complement it.

---

# Part 5 — Conversation Summarization

## 5.1 Why summarization?

A sliding window discards older messages. Summarization attempts to preserve the important information from older messages in a compact form.

Instead of keeping every old message, the application stores:

- A conversation summary.
- A small active history containing recent messages.

```text
Older conversation messages
           |
           v
    Gemini summarization
           |
           v
    conversation_summary
           +
    recent active_history
           |
           v
    Next Gemini request
```

## 5.2 Data model

```python
conversation_summary = ""

active_history = []
```

The summary stores the important context extracted from older messages. The active history stores recent, detailed exchanges.

## 5.3 Format messages for summarization

The application may convert message dictionaries into readable text:

```python
def format_messages_for_summary(messages):

    formatted_lines = []

    for message in messages:

        line = f"{message['role']}: {message['content']}"

        formatted_lines.append(line)

    return "\n".join(formatted_lines)
```

## 5.4 Summarize older history

The summarization request should instruct Gemini to preserve relevant facts, goals, progress, preferences, and ongoing project context, without inventing details.

Conceptually:

```python
def summarize_conversation(existing_summary, messages_to_summarize):

    formatted_history = format_messages_for_summary(
        messages_to_summarize
    )

    prompt = f"""
    Existing summary:
    {existing_summary}

    New conversation messages:
    {formatted_history}

    Update the summary using only supported information.
    Preserve important facts, goals, progress and preferences.
    Do not invent facts.
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text
```

This is a simplified illustration of the summarization call. The full Lesson 05 implementation also manages the active history and summary update.

## 5.5 Manage history

A common strategy is to trigger summarization when the active history reaches a configured threshold.

Example configuration:

```python
MAX_ACTIVE_MESSAGES = 6
KEEP_RECENT_MESSAGES = 2
```

When the threshold is reached:

```python
messages_to_summarize = active_history[:-KEEP_RECENT_MESSAGES]

recent_messages = active_history[-KEEP_RECENT_MESSAGES:]
```

Then:

1. Summarize the older messages.
2. Update the existing summary with the new information.
3. Keep the recent messages as active history.
4. Send the summary and recent history with the next model request.

## 5.6 Include summary in the Gemini request

The summary can be supplied as a system instruction:

```python
config = types.GenerateContentConfig(
    system_instruction=conversation_summary
)

response = client.models.generate_content(
    model=MODEL,
    contents=gemini_history,
    config=config
)
```

When there is no summary, the application can omit that configuration or use an appropriate default.

## 5.7 Important limitations

- Summaries can omit details.
- The model can overgeneralize or misstate a fact.
- A message-count threshold does not measure token usage.
- Summarizing an incomplete exchange can produce confusing context.
- If summarization fails, the application should not discard the old messages.

### Key takeaway

Summarization compresses older context. The summary and recent active history work together to provide continuity without sending the entire conversation every time.

---

# Part 6 — Persistent Conversation History

## 6.1 RAM versus disk

Until this point, conversation history existed in Python memory.

When the application exits, that in-memory data disappears.

JSON persistence stores the conversation state on disk so the application can restore it later.

```text
Python memory
     |
     | json.dump()
     v
conversation_data.json
     |
     | Application exits
     |
     | Application restarts
     |
     | json.load()
     v
Python memory restored
```

## 6.2 JSON serialization and deserialization

| Operation | Function | Meaning |
|---|---|---|
| Serialization | `json.dump()` | Python data to JSON file |
| Deserialization | `json.load()` | JSON file to Python data |

Example:

```python
import json

data = {
    "conversation_summary": "Learning Python for AI development.",
    "active_history": [
        {
            "role": "user",
            "content": "Hello"
        }
    ]
}

# Save Python data to JSON.
with open("conversation_data.json", "w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=4)

# Restore JSON data into Python.
with open("conversation_data.json", "r", encoding="utf-8") as file:
    restored_data = json.load(file)
```

## 6.3 Store the file beside the Python script

```python
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONVERSATION_FILE = os.path.join(
    BASE_DIR,
    "conversation_data.json"
)
```

This avoids depending on the shell's current working directory.

## 6.4 Load state safely

The Lesson 06 implementation uses a load function with a first-run check:

```python
def load_conversation_state():

    if not os.path.exists(CONVERSATION_FILE):

        return {
            "conversation_summary": "",
            "active_history": []
        }

    with open(CONVERSATION_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data
```

A production implementation should also handle malformed JSON, incompatible schemas, and file access errors.

## 6.5 Save state

```python
def save_conversation_state(conversation_summary, active_history):

    data = {
        "conversation_summary": conversation_summary,
        "active_history": active_history
    }

    with open(CONVERSATION_FILE, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )
```

## 6.6 Save after each completed exchange

A useful sequence is:

1. Accept user input.
2. Add the user message.
3. Call Gemini.
4. Add the assistant response.
5. Manage history and summarization.
6. Save the updated state.

If the Gemini request fails before a response is added, the implementation should avoid leaving an unanswered message in the active history unless that is an intentional design choice.

## 6.7 Restart test

The critical persistence test is not simply seeing a JSON file appear.

You must:

1. Run the chatbot.
2. Send several messages.
3. Confirm the JSON file is updated.
4. Exit the application.
5. Run the script again.
6. Confirm the previous summary and active messages are restored.
7. Ask a question that requires the restored context.

In Lesson 06, the restart test successfully restored the summary and four active messages. Gemini answered the question about the user's name using the restored conversation context.

## 6.8 Summarization quality observation

A summary can be inaccurate even when JSON persistence works perfectly.

For example, the model generalized the user's stated progress on Python lists into a broader claim about completing Python fundamentals.

This demonstrates two independent concerns:

- Persistence correctness: Did we save and restore the summary?
- Information correctness: Does the summary accurately represent the original conversation?

Both need testing.

### Key takeaway

JSON persistence makes conversation state survive application restarts. It does not automatically guarantee that the saved summary is accurate.

---

# Part 7 — Conversation Session Management

## 7.1 Why multiple sessions?

A single assistant application may be used for different topics or tasks.

For example:

- Python learning.
- Sitecore development.
- Agentic AI learning.

Mixing all these messages into one history can introduce irrelevant context.

A session is an independent conversation container.

## 7.2 What is a session ID?

A session ID identifies a particular conversation.

```python
python_session_id = "python_learning"
sitecore_session_id = "sitecore_development"
agentic_ai_session_id = "agentic_ai"
```

Important distinctions:

| Identifier | Purpose |
|---|---|
| User ID | Identifies the application user |
| Session ID | Identifies one conversation |
| Message ID | Can identify an individual message |

A session ID is an application-level identifier. It is not automatically a Gemini-managed chat identifier.

---

## Lesson 07.1 — Multiple Sessions Using Dictionaries

### 7.1.1 Nested dictionary architecture

```python
sessions = {

    "python_learning": {
        "session_name": "Python Learning",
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

    "sitecore_development": {
        "session_name": "Sitecore Development",
        "conversation_history": []
    },

    "agentic_ai": {
        "session_name": "Agentic AI",
        "conversation_history": []
    }
}
```

The outer dictionary stores all sessions. Each session ID maps to an inner dictionary containing its metadata and conversation history.

### 7.1.2 Select a session

```python
selected_session_id = "python_learning"

selected_session = sessions[selected_session_id]
```

### 7.1.3 Append to the selected history

```python
selected_session["conversation_history"].append({
    "role": "user",
    "content": "I have completed Python lists."
})
```

Because `selected_session` refers to the dictionary inside `sessions`, modifying it updates the original nested data structure.

### 7.1.4 Verify isolation

```python
print(
    len(sessions["python_learning"]["conversation_history"])
)

print(
    len(sessions["sitecore_development"]["conversation_history"])
)

print(
    len(sessions["agentic_ai"]["conversation_history"])
)
```

Only the selected session should have gained the new message.

### Concepts learned

- Nested dictionaries.
- Dictionary key access.
- Lists inside dictionaries.
- Object references and mutability.
- Independent conversation histories.

---

## Lesson 07.2 — Dynamic Session Creation and Switching

### 7.2.1 Required functions

The interactive session manager separates tasks into functions:

| Function | Responsibility |
|---|---|
| `create_session()` | Create a new conversation |
| `display_sessions()` | List available conversations |
| `select_session()` | Let the user choose a session |
| `chat_with_session()` | Add messages to the selected history |
| `main()` | Control the application menu |

### 7.2.2 Create sessions dynamically

```python
session_id = input("Enter Session ID: ").strip().lower()

if session_id in sessions:
    print("A session with this ID already exists.")
else:
    session_name = input("Enter Session Name: ").strip()

    sessions[session_id] = {
        "session_name": session_name,
        "conversation_history": []
    }
```

This adds a new entry at runtime.

### 7.2.3 Display sessions

```python
for session_id, session_data in sessions.items():

    print("Session ID:", session_id)
    print("Session Name:", session_data["session_name"])
```

`.items()` returns key-value pairs from the dictionary.

### 7.2.4 Numbered session selection

```python
session_items = list(sessions.items())

for index, (session_id, session_data) in enumerate(
    session_items, start=1
):
    print(index, session_data["session_name"])
```

After validating the user's number:

```python
selected_session_id = session_items[choice - 1][0]
```

The user sees a numbered list, while the application retains the actual session ID.

### 7.2.5 Session chat loop

```python
def chat_with_session(session_id):

    selected_session = sessions[session_id]

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() == "back":
            break

        if not user_input:
            continue

        selected_session["conversation_history"].append({
            "role": "user",
            "content": user_input
        })

        assistant_response = f"You said: {user_input}"

        selected_session["conversation_history"].append({
            "role": "assistant",
            "content": assistant_response
        })
```

The assistant response is simulated in this lesson. Gemini is integrated in a later step.

### 7.2.6 Main menu

```text
1. Create New Session
2. View All Sessions
3. Select Existing Session
4. Exit
```

The `main()` function runs the menu in a loop and calls the appropriate function for each option.

### Validation to test

- Empty session ID.
- Duplicate session ID.
- Empty session name.
- Invalid menu choice.
- Invalid session number.
- Switching between sessions.
- Confirming that each history remains separate.

---

## Lesson 07.3 — Persistent Multiple Sessions Using JSON

### 7.3.1 New JSON data model

The single-conversation JSON structure from Lesson 06 is no longer sufficient.

We now need a mapping of session IDs to session data:

```json
{
    "user_id": "default_user",
    "sessions": {
        "python_learning": {
            "session_name": "Python Learning",
            "conversation_summary": "",
            "active_history": []
        },
        "sitecore_development": {
            "session_name": "Sitecore Development",
            "conversation_summary": "",
            "active_history": []
        },
        "agentic_ai": {
            "session_name": "Agentic AI",
            "conversation_summary": "",
            "active_history": []
        }
    }
}
```

Every session has independent:

- Session name.
- Conversation summary.
- Active history.

### 7.3.2 Load all sessions

```python
def load_sessions():

    if not os.path.exists(CONVERSATION_FILE):

        conversation_data = {
            "user_id": "default_user",
            "sessions": DEFAULT_SESSIONS.copy()
        }

        return conversation_data

    with open(CONVERSATION_FILE, "r", encoding="utf-8") as file:

        conversation_data = json.load(file)

    return conversation_data
```

The returned object contains all sessions.

### 7.3.3 Save all sessions

```python
def save_sessions(conversation_data):

    with open(CONVERSATION_FILE, "w", encoding="utf-8") as file:

        json.dump(
            conversation_data,
            file,
            ensure_ascii=False,
            indent=4
        )
```

Saving the complete structure ensures that updating one session does not intentionally discard the other sessions.

### 7.3.4 Access one session

```python
selected_session = conversation_data["sessions"][session_id]
```

To append a message:

```python
selected_session["active_history"].append({
    "role": "user",
    "content": "I am learning Python dictionaries."
})
```

### 7.3.5 Save after an exchange

```python
save_sessions(conversation_data)
```

The Lesson 07.3 implementation saves after session creation, after each simulated exchange, and again on exit.

### 7.3.6 Expected file structure

```text
10.2-Conversation-Message-Structure & Manual History/
│
├── 01_message_structure.py
├── 02_dynamic_conversation_history.py
├── 03_gemini_manual_history.py
├── 04_sliding_window_history.py
├── 05_conversation_summarization.py
├── 06_persistent_conversation_history.py
├── 07_conversation_session_management.py
└── conversation_sessions.json
```

### 7.3.7 Restart test

1. Start the application.
2. Create a new session called `machine_learning`.
3. Add messages to Python Learning.
4. Add a different message to Sitecore Development.
5. Exit the application.
6. Start it again.
7. Confirm all sessions are restored.
8. Select each session and verify its own history.

### Important implementation note

The Lesson 07.3 code shown in this chapter uses `DEFAULT_SESSIONS.copy()`. That is a shallow copy. For this particular structure, a deep copy is safer if nested defaults may be modified:

```python
import copy

sessions = copy.deepcopy(DEFAULT_SESSIONS)
```

Also, a production implementation should validate the loaded JSON schema, handle malformed or partially written files, and consider atomic writes or backups.

---

# Part 8 — How the whole chapter fits together

## 8.1 Evolution of the conversation system

```text
01. Message Structure
        |
        v
02. Dynamic Conversation History
        |
        v
03. Gemini Manual History
        |
        v
04. Sliding Window History
        |
        v
05. Conversation Summarization
        |
        v
06. Persistent Conversation History
        |
        v
07. Multiple Conversation Sessions
        |
        v
Independent, persistent conversation contexts
```

## 8.2 Single-session versus multi-session architecture

### Single-session

```text
Application
    |
    v
One conversation summary
    +
One active history
    |
    v
One JSON state file
```

### Multi-session

```text
Application
    |
    v
Session Manager
    |
    +---- Python Learning
    |       +-- Summary
    |       +-- Active History
    |
    +---- Sitecore Development
    |       +-- Summary
    |       +-- Active History
    |
    +---- Agentic AI
            +-- Summary
            +-- Active History
    |
    v
One JSON file containing all sessions
```

## 8.3 Persistent memory versus conversation history

These are related but different concepts.

| Persistent user memory | Conversation history |
|---|---|
| Stores useful facts that may matter across conversations | Stores the messages and context of a conversation |
| Example: User is learning Agentic AI | Example: Messages in the Agentic AI session |
| Retrieved when relevant | Retrieved by selecting a session |
| Can be shared across different sessions | Normally isolated by session |

A future assistant can combine both: use a selected session's conversation context plus relevant long-term user memory.

---

# Part 9 — Important engineering considerations

The exercises in this chapter teach the fundamentals. A production system needs additional safeguards.

## 9.1 Token-based context management

Message count is a simple approximation. Real systems should monitor token usage and reserve room for the model's response.

## 9.2 Summary accuracy

Summaries should preserve important facts accurately. Critical information may need structured storage and validation instead of relying only on free-form summaries.

## 9.3 Session identity and authorization

A session ID is not an authorization mechanism. In a multi-user application, the backend must verify that the authenticated user owns the session they are trying to access.

## 9.4 Storage limitations

JSON is useful for learning and small local applications. For larger or concurrent applications, a database is generally more appropriate.

## 9.5 Error handling

Consider:

- Invalid JSON.
- Missing fields.
- Failed Gemini requests.
- Failed summarization.
- Interrupted writes.
- Duplicate session IDs.
- Concurrent updates.

## 9.6 Privacy

Conversation files may contain personal or confidential information. Avoid committing them to public Git repositories. Use appropriate access controls and retention policies.

---

# Part 10 — Final revision checklist

- [ ] I understand a message dictionary.
- [ ] I understand a list of message dictionaries.
- [ ] I can access nested dictionary/list values.
- [ ] I can append messages dynamically.
- [ ] I understand manual history versus SDK-managed chat.
- [ ] I can convert application roles into Gemini roles.
- [ ] I understand sliding-window history.
- [ ] I understand why summarization is useful.
- [ ] I can explain `json.dump()` and `json.load()`.
- [ ] I understand serialization and deserialization.
- [ ] I can persist and restore a conversation.
- [ ] I understand session IDs.
- [ ] I can represent multiple sessions with nested dictionaries.
- [ ] I understand how to select and switch sessions.
- [ ] I understand how all sessions can be persisted in one JSON file.

---

# Chapter completion status

| Lesson | Status |
|---|---|
| 01 — Message Structure | Completed and tested |
| 02 — Dynamic Conversation History | Completed and tested |
| 03 — Gemini Manual History | Completed and tested |
| 04 — Sliding Window History | Completed and tested |
| 05 — Conversation Summarization | Completed and tested |
| 06 — Persistent Conversation History | Completed, including restart test |
| 07.1 — Multiple Sessions Using Dictionaries | Completed and tested |
| 07.2 — Dynamic Session Creation and Switching | Implementation provided; run/test still to verify |
| 07.3 — Persistent Multiple Sessions | Implementation provided; run/restart test still to verify |

## Suggested next milestone

After completing and testing Lesson 07.3, continue with:

- **07.4 — Gemini Integration with Selected Sessions:** Send only the selected session's summary and history to Gemini.
- **07.5 — Complete Multi-Session Chatbot:** Combine session management, Gemini, summarization, history limits, and JSON persistence.

The final goal is an application that can maintain several independent conversations, preserve them across restarts, and send the correct context to Gemini for each selected session.

---

**End of Chapter 10.2 — Conversation Message Structure & Manual History**
"""

output_path = "/mnt/data/Chapter_10.2_Conversation_Message_Structure_and_Manual_History.md"
pypandoc.convert_text(
    markdown,
    to="gfm",
    format="md",
    outputfile=output_path,
    extra_args=["--standalone"]
)

import os
assert os.path.exists(output_path) and os.path.getsize(output_path) > 0
print(f"Created: {output_path}")
print(f"Size: {os.path.getsize(output_path):,} bytes")
