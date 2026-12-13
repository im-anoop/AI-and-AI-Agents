# 🧠 Lesson 08 — Conversation History & Chat Sessions

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Gemini](https://img.shields.io/badge/Gemini-API-4285F4) ![Phase](https://img.shields.io/badge/Phase_03-Memory-blue) ![Level](https://img.shields.io/badge/Level-Intermediate-orange)

> **AI Agent Development Journey** · Python + Google Gen AI SDK
>
> **Goal:** Build context-aware, multi-session conversational applications with reliable history management.

## 📊 Learning dashboard

| Lesson | Topic | Status |
|---|---|---|
| 01–07 | [LLM fundamentals](LESSON-07.md) | ✅ Covered |
| 08 | Conversation history and chat sessions | 📖 Current |
| 09 | Short-term and persistent memory | ⏳ Next |
| 10 | Context management and summarization | ⏳ Upcoming |

**Phase 3 curriculum coverage: 1/3 (33%).** Exercises must still be completed.

## 📚 Table of contents

- [Core concepts](#core-concepts)
- [Setup and repository structure](#setup-and-repository-structure)
- [Practical 1 — Stateless requests](#practical-1--stateless-requests)
- [Practical 2 — Manual history](#practical-2--manual-history)
- [Practical 3 — Gemini Chat SDK](#practical-3--gemini-chat-sdk)
- [Practical 4 — Streaming chat](#practical-4--streaming-chat)
- [Practical 5 — Token tracking](#practical-5--token-tracking)
- [Practical project](#practical-project)
- [Debugging guide](#debugging-guide)
- [Agent architecture](#agent-architecture)
- [Practical assignment](#practical-assignment)
- [Revision cheat sheet](#revision-cheat-sheet)
- [Learning checklist](#learning-checklist)
- [References and next steps](#references-and-next-steps)

## Core concepts

A standard independent `generate_content()` request does not automatically receive previous messages. A conversational application maintains history and supplies it with each new request. The SDK chat object does this for us; it is not persistent storage or model training.

| Concept | Meaning |
|---|---|
| Stateless request | Only current request context is supplied |
| Stateful conversation | Application maintains previous context |
| Turn | One user message and its corresponding model response |
| Session | Independent conversation with its own history |
| System instruction | Behavior configuration, supplied separately |
| Short-term memory | Current task state and recent context |
| Persistent memory | Information stored across restarts |

```mermaid
flowchart TD
    U[User message] --> A[Application]
    H[Conversation history] --> B[Context builder]
    S[System instruction] --> B
    A --> B
    B --> G[Gemini API]
    G --> V{Complete valid response?}
    V -->|Yes| C[Commit user and model messages]
    C --> H
    C --> R[Display response]
    V -->|No| E[Preserve previous history]
```

Gemini messages use `user` and `model` roles. A `Content` contains a role and a list of `Part` objects; parts can contain text, media or function data. Preserve the original model content rather than reconstructing it from visible text alone.

```json
[
  {"role":"user","parts":[{"text":"What is Sitecore?"}]},
  {"role":"model","parts":[{"text":"A digital experience platform."}]},
  {"role":"user","parts":[{"text":"What are its advantages?"}]}
]
```

```mermaid
classDiagram
    class Content {
        +str role
        +list parts
    }
    class Part {
        +str text
        +media data
        +function data
    }
    Content *-- Part
```

## Setup and repository structure

Use your existing Python 3.11 virtual environment. From the lesson's `01_memory` directory:

```powershell
python -m pip install google-genai python-dotenv httpx pydantic
python -m pip check
python -m pip freeze > requirements.txt
```

Set `GEMINI_API_KEY` in `.env` (never commit it). The examples retain your working model identifier `gemini-3.5-flash-lite`.

```text
08_Conversation-History-&-Chat Sessions/
├── 01_memory/
│   ├── __init__.py
│   ├── 00_stateless_conversation.py
│   ├── 01_manual_conversation_history.py
│   ├── 02_Gemini-Inbuilt-Chat-SDK/
│   │   ├── 01_gemini_chat_session.py
│   │   └── 02_streaming_chat_session.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── chat_session.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── chat_service.py
│   └── multi_session_assistant.py
└── DEMO-Conversation-token-tracker/
    └── conversation_token_tracker.py
```

The tree follows your actual layout with corrected reusable module names and an added stateless demonstration. The `__init__.py` files can be empty. Keep `.env`, `venv/`, `.venv/`, `__pycache__/`, `*.pyc`, logs and private conversation exports in `.gitignore`.

## Practical 1 — Stateless requests

Two independent calls demonstrate why a follow-up question cannot reliably use an earlier answer.

### `00_stateless_conversation.py`

```python
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

# Load credentials and initialize the client.
load_dotenv()
MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

try:
    # Each request contains only its own prompt.
    for prompt in ["My name is Anoop. I am a software developer.",
                   "What is my name and profession?"]:
        response = client.models.generate_content(model=MODEL, contents=prompt)
        print("User:", prompt)
        print("AI:", response.text)
finally:
    client.close()
```

Expected: the first response acknowledges the name; the second has no reliable access to it. Responses are illustrative, not guaranteed.

## Practical 2 — Manual history

Use a temporary request list and commit both messages only after a complete response. This avoids leaving unanswered or duplicated messages in accepted history.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Python app
    participant G as Gemini
    U->>A: My name is Anoop
    A->>G: System instruction + user message
    G-->>A: Nice to meet you
    A->>A: Commit both messages
    U->>A: What is my name?
    A->>G: System instruction + history + new question
    G-->>A: Your name is Anoop
    A->>A: Commit both messages
```

### `01_manual_conversation_history.py`

```python
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

# Load credentials and initialize the client.
load_dotenv()
MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

import httpx

SYSTEM_INSTRUCTION = """You are a senior software development instructor.
Use previous conversation messages when answering follow-up questions.
Provide accurate and practical technical explanations."""
config = types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION,
                                     max_output_tokens=2048)
# Store complete SDK Content objects, not just strings.
conversation_history: list[types.Content] = []
print("=== AI Assistant with Conversation History ===")
print("Commands: history, clear, exit")
try:
    while True:
        prompt = input("\nYou: ").strip()
        if prompt.lower() == "exit":
            break
        if prompt.lower() == "clear":
            conversation_history.clear()
            print("History cleared.")
            continue
        if prompt.lower() == "history":
            for message in conversation_history:
                for part in message.parts or []:
                    if part.text and not part.thought:
                        print(message.role, part.text)
            continue
        if not prompt:
            continue
        # Construct the new message and temporary history.
        user_message = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
        request_history = [*conversation_history, user_message]
        try:
            response = client.models.generate_content(model=MODEL, contents=request_history, config=config)
            # Reject empty, blocked or truncated responses.
            if not response.candidates or not response.text:
                print("No visible response.")
                continue
            candidate = response.candidates[0]
            if candidate.content is None or candidate.finish_reason != types.FinishReason.STOP:
                print("Incomplete response; history unchanged.")
                continue
            # Commit both messages together after validation.
            conversation_history.extend([user_message, candidate.content])
            print("AI:", response.text)
            print("Stored Messages:", len(conversation_history))
            if response.usage_metadata:
                print("Input Tokens:", response.usage_metadata.prompt_token_count)
        except (errors.APIError, httpx.TransportError) as error:
            print("Request failed:", type(error).__name__)
except (KeyboardInterrupt, EOFError):
    print("\nConversation closed.")
finally:
    client.close()
```

### Why did my input tokens increase from 38 to 91?

Actual observed run:

| Request | Prompt | Input tokens | Stored messages after response |
|---|---|---:|---:|
| 1 | my name is anoop | 38 | 2 |
| 2 | what is my name? | 91 | 4 |

The second request includes the system instruction, first user message, first model answer (the long greeting), and the current question. The previous output becomes new input. The increase is 53 tokens; cumulative input is 129 tokens. Exact per-component counts cannot be inferred from those totals alone.

```mermaid
flowchart LR
    S[System instruction] --> R[Second request: 91 tokens]
    U[Previous user message] --> R
    M[Previous model answer] --> R
    N[Current question] --> R
    R --> G[Gemini]
```

To debug, insert before `generate_content()` (only for non-sensitive test data):

```python
print(SYSTEM_INSTRUCTION)
for message in request_history:
    print(message.role)
    for part in message.parts or []:
        if part.text and not part.thought:
            print(part.text)
print("Current prompt:", client.models.count_tokens(model=MODEL, contents=prompt).total_tokens)
print("Conversation:", client.models.count_tokens(model=MODEL, contents=request_history).total_tokens)
```

These separate token-count calls exclude the system instruction in this example and may not match actual generation usage.

## Practical 3 — Gemini Chat SDK

| Method | Purpose |
|---|---|
| `client.chats.create()` | Create independent chat |
| `chat.send_message()` | Send a conversational request |
| `chat.send_message_stream()` | Stream a conversational response |
| `chat.get_history(curated=True)` | Retrieve SDK-curated history |
| `client.chats.create(history=...)` | Initialize with previous messages |

Curated history is SDK-filtered; it does not replace application-specific validation. The SDK sends history to the API, not just the latest message.

```mermaid
flowchart LR
    A[Manual approach] --> B[Developer history list] --> C[generate_content]
    D[SDK approach] --> E[Chat object history] --> F[send_message]
    C --> G[Gemini API]
    F --> G
```

### `02_Gemini-Inbuilt-Chat-SDK/01_gemini_chat_session.py`

```python
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

# Load credentials and initialize the client.
load_dotenv()
MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

import httpx
config = types.GenerateContentConfig(system_instruction="You are a technical instructor.", max_output_tokens=2048)
chat = client.chats.create(model=MODEL, config=config)
try:
    while True:
        prompt = input("You: ").strip()
        if prompt.lower() == "exit":
            break
        if prompt.lower() == "clear":
            # A fresh chat has no previous context.
            chat = client.chats.create(model=MODEL, config=config)
            continue
        if prompt.lower() == "history":
            for message in chat.get_history(curated=True):
                for part in message.parts or []:
                    if part.text and not part.thought:
                        print(message.role, part.text)
            continue
        if not prompt:
            continue
        previous = list(chat.get_history(curated=True))
        try:
            response = chat.send_message(prompt)
            if not response.text or not response.candidates or response.candidates[0].finish_reason != types.FinishReason.STOP:
                raise ValueError("Incomplete response")
            print("AI:", response.text)
            print("Stored messages:", len(chat.get_history(curated=True)))
            if response.usage_metadata:
                print("Input tokens:", response.usage_metadata.prompt_token_count)
        except (errors.APIError, httpx.TransportError, ValueError) as error:
            chat = client.chats.create(model=MODEL, config=config, history=previous)
            print("Request failed:", type(error).__name__)
except (KeyboardInterrupt, EOFError):
    pass
finally:
    client.close()
```

### Initialize with existing history

```python
existing_history = [
    types.Content(role="user", parts=[types.Part.from_text(text="I am learning Python.")]),
    types.Content(role="model", parts=[types.Part.from_text(text="Start with functions.")])
]
chat = client.chats.create(model=MODEL, config=config, history=existing_history)
print(chat.send_message("What should I learn next?").text)
```

## Practical 4 — Streaming chat

Capture previous history, stream chunks, retain latest usage metadata and validate final finish reason. If the stream fails, restore the previous accepted history. Partial text may already be visible and billable.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Chat SDK
    participant G as Gemini
    A->>C: Snapshot history
    A->>C: send_message_stream
    C->>G: History + prompt
    G-->>C: Text chunks
    C-->>A: Display chunks
    alt Complete STOP response
        C->>C: Keep updated history
    else Interrupted or incomplete
        A->>C: Recreate chat from snapshot
    end
```

### `02_Gemini-Inbuilt-Chat-SDK/02_streaming_chat_session.py`

```python
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

# Load credentials and initialize the client.
load_dotenv()
MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

import time
import httpx
from contextlib import closing
config = types.GenerateContentConfig(max_output_tokens=2048)
chat = client.chats.create(model=MODEL, config=config)
try:
    while True:
        prompt = input("You: ").strip()
        if prompt.lower() == "exit":
            break
        if not prompt:
            continue
        previous = list(chat.get_history(curated=True))
        start = time.perf_counter()
        first_text = None
        chunks, usage, reason = [], None, None
        completed = False
        try:
            # Ensure the generator is closed even on cancellation.
            with closing(chat.send_message_stream(prompt)) as stream:
                for chunk in stream:
                    if chunk.text:
                        if first_text is None:
                            first_text = time.perf_counter()
                        chunks.append(chunk.text)
                        print(chunk.text, end="", flush=True)
                    if chunk.usage_metadata is not None:
                        usage = chunk.usage_metadata
                    if chunk.candidates and chunk.candidates[0].finish_reason is not None:
                        reason = chunk.candidates[0].finish_reason
            completed = bool(chunks) and reason == types.FinishReason.STOP
        except (errors.APIError, httpx.TransportError, KeyboardInterrupt) as error:
            print("\nInterrupted:", type(error).__name__)
        finally:
            if not completed:
                chat = client.chats.create(model=MODEL, config=config, history=previous)
        if not completed:
            print("\nIncomplete response excluded from history.")
            continue
        print("\nCharacters:", len("".join(chunks)))
        print("Total seconds:", time.perf_counter() - start)
        if first_text is not None:
            print("First text seconds:", first_text - start)
        if usage is not None:
            print("Input tokens:", usage.prompt_token_count)
except (KeyboardInterrupt, EOFError):
    pass
finally:
    client.close()
```

## Practical 5 — Token tracking

Assume 100 tokens per user message and 200 per response, excluding system instructions and overhead.

| Turn | Input tokens | Output tokens |
|---:|---:|---:|
| 1 | 100 | 200 |
| 2 | 400 | 200 |
| 3 | 700 | 200 |
| 4 | 1000 | 200 |
| 10 | 2800 | 200 |

For n turns, user size U and model size M:

- Final input = U + (n − 1)(U + M)
- Cumulative input = nU + (U + M)n(n − 1)/2
- Cumulative output = nM

Ten turns consume 14,500 input tokens and 2,000 output tokens in this simplified example. Per-request input grows linearly; cumulative input grows quadratically. Cost = input tokens × input rate / 1M + (output + thinking tokens) × output rate / 1M. Rates below are illustrative, not verified model pricing.

### `DEMO-Conversation-token-tracker/conversation_token_tracker.py`

```python
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

# Load credentials and initialize the client.
load_dotenv()
MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

chat = client.chats.create(model=MODEL)
# Illustrative USD per million tokens; replace with applicable rates.
INPUT_PRICE, OUTPUT_PRICE = 0.25, 1.50
stats = dict(turns=0, input=0, output=0, thinking=0, total=0, missing=0)
try:
    while True:
        prompt = input("You: ").strip()
        if prompt.lower() == "exit":
            break
        if not prompt:
            continue
        response = chat.send_message(prompt)
        print("AI:", response.text)
        stats["turns"] += 1
        usage = response.usage_metadata
        if usage is None:
            stats["missing"] += 1
            continue
        # Count usage once per response, not once per history message.
        i = usage.prompt_token_count or 0
        o = usage.candidates_token_count or 0
        t = usage.thoughts_token_count or 0
        stats["input"] += i
        stats["output"] += o
        stats["thinking"] += t
        stats["total"] += usage.total_token_count or 0
        print("Current input:", i, "Recorded cumulative input:", stats["input"])
        print(f"Request estimate: ${(i*INPUT_PRICE+(o+t)*OUTPUT_PRICE)/1_000_000:.6f}")
finally:
    client.close()
    print("Session:", stats)
    print(f"Recorded cost: ${(stats['input']*INPUT_PRICE+(stats['output']+stats['thinking'])*OUTPUT_PRICE)/1_000_000:.6f}")
```

Experiment: ask about Sitecore, its architecture, Helix, Foundation, a practical example and Next.js. Observe the input token count. This demonstration counts returned requests, not necessarily validated turns; the project below validates completion.

## Practical project

### Multi-session conversational AI assistant

Each session has a UUID, title, timestamps, SDK chat object and independent usage statistics. Clearing history preserves recorded lifetime usage. Deleting a session removes its local record, not past API charges or provider-side records.

```mermaid
flowchart TD
    UI[Console UI] --> S[ChatService]
    S --> R[Session registry dictionary]
    R --> A[Session A: Sitecore]
    R --> B[Session B: Python]
    R --> C[Session C: Contentstack]
    A --> G[Gemini Chat SDK]
    B --> G
    C --> G
    G --> API[Gemini API]
    S --> V[Response validation and rollback]
    S --> T[Per-session statistics]
```

```mermaid
classDiagram
    class ChatService {
        +create_session(title)
        +get_session(id)
        +list_sessions()
        +get_history(id)
        +clear_history(id)
        +delete_session(id)
        +send_message(id,prompt)
        +stream_message(id,prompt)
        +close()
    }
    class ChatSession {
        +str session_id
        +str title
        +Chat chat
        +datetime created_at
        +datetime updated_at
    }
    class ChatStatistics {
        +int turns
        +int failed_requests
        +int input_tokens
        +int output_tokens
        +int thinking_tokens
        +int total_tokens
        +int missing_usage_count
    }
    ChatService o-- ChatSession
    ChatSession *-- ChatStatistics
```

### `models/chat_session.py`

```python
from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4
from google.genai.chats import Chat

@dataclass
class ChatStatistics:
    # Each session receives independent counters.
    turns: int = 0
    failed_requests: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0
    total_tokens: int = 0
    missing_usage_count: int = 0

@dataclass
class ChatSession:
    title: str
    chat: Chat
    # Factories run for every new instance, avoiding shared mutable defaults.
    session_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    statistics: ChatStatistics = field(default_factory=ChatStatistics)
```

### `services/chat_service.py`

```python
import os
import logging
import httpx
from datetime import datetime
from contextlib import closing
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from models.chat_session import ChatSession

logger = logging.getLogger(__name__)

class ChatServiceError(Exception):
    """Friendly application-level error."""

class ChatService:
    def __init__(self, model="gemini-3.5-flash-lite"):
        # Step 1: Load credentials and configure bounded HTTP behavior.
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ChatServiceError("GEMINI_API_KEY is missing.")
        self.model = model
        self.client = genai.Client(api_key=api_key, http_options=types.HttpOptions(
            timeout=30000, retry_options=types.HttpRetryOptions(attempts=1)))
        self.sessions: dict[str, ChatSession] = {}
        self.config = types.GenerateContentConfig(
            system_instruction="You are a senior software development instructor. Use conversation context and practical examples.",
            temperature=1.0, max_output_tokens=2048)

    def create_session(self, title):
        # Step 2: Create an isolated chat and register its unique ID.
        if not title.strip():
            raise ChatServiceError("Session title cannot be empty.")
        chat = self.client.chats.create(model=self.model, config=self.config)
        session = ChatSession(title=title.strip(), chat=chat)
        self.sessions[session.session_id] = session
        logger.info("Created session %s", session.session_id)
        return session

    def get_session(self, session_id):
        # Step 3: Validate session lookup.
        session = self.sessions.get(session_id)
        if session is None:
            raise ChatServiceError("Chat session not found.")
        return session

    def list_sessions(self):
        return list(self.sessions.values())

    def get_history(self, session_id):
        return self.get_session(session_id).chat.get_history(curated=True)

    def restore_history(self, session, history):
        # Step 4: Rebuild the SDK chat from accepted context.
        session.chat = self.client.chats.create(model=self.model, config=self.config, history=history)

    def clear_history(self, session_id):
        session = self.get_session(session_id)
        self.restore_history(session, [])
        session.updated_at = datetime.now()
        # Keep usage counters: clearing context does not undo API charges.

    def delete_session(self, session_id):
        self.get_session(session_id)
        del self.sessions[session_id]

    def update_statistics(self, session, usage):
        # Step 5: Record successful turns and available usage metadata.
        stats = session.statistics
        stats.turns += 1
        session.updated_at = datetime.now()
        if usage is None:
            stats.missing_usage_count += 1
            return
        stats.input_tokens += usage.prompt_token_count or 0
        stats.output_tokens += usage.candidates_token_count or 0
        stats.thinking_tokens += usage.thoughts_token_count or 0
        stats.total_tokens += usage.total_token_count or 0

    def send_message(self, session_id, prompt):
        # Step 6: Generate a normal response with rollback on failure.
        session = self.get_session(session_id)
        if not prompt.strip():
            raise ChatServiceError("Prompt cannot be empty.")
        previous = list(session.chat.get_history(curated=True))
        completed = False
        try:
            response = session.chat.send_message(prompt)
            if not response.text or not response.candidates or response.candidates[0].finish_reason != types.FinishReason.STOP:
                raise ChatServiceError("Incomplete response.")
            self.update_statistics(session, response.usage_metadata)
            completed = True
            return response.text
        except (errors.APIError, httpx.TransportError, ChatServiceError) as error:
            logger.warning("Generation failed: %s", type(error).__name__)
            raise ChatServiceError("Unable to generate a complete response.") from error
        finally:
            if not completed:
                session.statistics.failed_requests += 1
                self.restore_history(session, previous)

    def stream_message(self, session_id, prompt):
        # Step 7: Yield chunks to the caller; do not print inside the service.
        session = self.get_session(session_id)
        if not prompt.strip():
            raise ChatServiceError("Prompt cannot be empty.")
        previous = list(session.chat.get_history(curated=True))
        usage, reason = None, None
        received_text = completed = False
        try:
            with closing(session.chat.send_message_stream(prompt)) as stream:
                for chunk in stream:
                    if chunk.usage_metadata is not None:
                        usage = chunk.usage_metadata
                    if chunk.candidates and chunk.candidates[0].finish_reason is not None:
                        reason = chunk.candidates[0].finish_reason
                    if chunk.text:
                        received_text = True
                        yield chunk.text
            if not received_text or reason != types.FinishReason.STOP:
                raise ChatServiceError("Incomplete streaming response.")
            self.update_statistics(session, usage)
            completed = True
        except (errors.APIError, httpx.TransportError, ChatServiceError) as error:
            logger.warning("Stream failed: %s", type(error).__name__)
            raise ChatServiceError("Streaming generation failed.") from error
        finally:
            # Runs even if the caller closes the generator early.
            if not completed:
                session.statistics.failed_requests += 1
                self.restore_history(session, previous)

    def close(self):
        self.client.close()
```

### `multi_session_assistant.py`

```python
import logging
import time
from contextlib import closing
from services.chat_service import ChatService, ChatServiceError

logging.basicConfig(level=logging.WARNING, format="%(asctime)s | %(levelname)s | %(message)s")

def display_sessions(service):
    # Step 1: Display a numbered snapshot of the registry.
    sessions = service.list_sessions()
    if not sessions:
        print("No conversations available.")
    for index, session in enumerate(sessions, 1):
        print(f"{index}. {session.title} | Turns: {session.statistics.turns}")
    return sessions

def select_session(service):
    sessions = display_sessions(service)
    if not sessions:
        return None
    try:
        choice = int(input("Select conversation: "))
        if 1 <= choice <= len(sessions):
            return sessions[choice - 1]
    except ValueError:
        pass
    print("Invalid selection.")
    return None

def display_history(service, session):
    # Step 2: Display visible conversation text only.
    history = service.get_history(session.session_id)
    if not history:
        print("History is empty.")
    for message in history:
        for part in message.parts or []:
            if part.text and not part.thought:
                print(f"{message.role}: {part.text}")

def display_statistics(service, session):
    # Step 3: Show recorded lifetime statistics and current history size.
    print("Session:", session.title, session.session_id)
    print("Created:", session.created_at, "Updated:", session.updated_at)
    print("Stored messages:", len(service.get_history(session.session_id)))
    for key, value in vars(session.statistics).items():
        print(f"{key}: {value}")

def open_conversation(service, session):
    # Step 4: Route local commands without sending them to Gemini.
    streaming = True
    print(f"=== Conversation: {session.title} ===")
    print("Commands: history, stats, clear, mode, back")
    while True:
        prompt = input("\nYou: ").strip()
        command = prompt.lower()
        if not prompt:
            continue
        if command == "back":
            return
        if command == "history":
            display_history(service, session)
            continue
        if command == "stats":
            display_statistics(service, session)
            continue
        if command == "clear":
            service.clear_history(session.session_id)
            print("Context cleared.")
            continue
        if command == "mode":
            streaming = not streaming
            print("Streaming:", streaming)
            continue
        # Step 5: Generate and display a response through the service.
        start = time.perf_counter()
        try:
            if streaming:
                print("AI: ", end="", flush=True)
                with closing(service.stream_message(session.session_id, prompt)) as stream:
                    for chunk in stream:
                        print(chunk, end="", flush=True)
                print()
            else:
                print("AI:", service.send_message(session.session_id, prompt))
            print(f"Response time: {time.perf_counter()-start:.3f}s")
        except ChatServiceError as error:
            print("\nRequest failed:", error)
        except KeyboardInterrupt:
            print("\nGeneration cancelled.")

def main():
    # Step 6: Initialize service and manage application lifecycle.
    try:
        service = ChatService()
    except ChatServiceError as error:
        print("Startup failed:", error)
        return
    try:
        print("=== Multi-Session Conversational AI ===")
        while True:
            print("\n1. Create New Conversation\n2. Open Existing Conversation\n3. List All Conversations\n4. Delete Conversation\n5. Exit")
            choice = input("Select option: ").strip()
            try:
                if choice == "1":
                    session = service.create_session(input("Conversation title: "))
                    open_conversation(service, session)
                elif choice == "2":
                    session = select_session(service)
                    if session is not None:
                        open_conversation(service, session)
                elif choice == "3":
                    display_sessions(service)
                elif choice == "4":
                    session = select_session(service)
                    if session is not None and input(f"Delete {session.title}? (y/n): ").lower() == "y":
                        service.delete_session(session.session_id)
                        print("Conversation deleted.")
                elif choice == "5":
                    break
                else:
                    print("Invalid option.")
            except ChatServiceError as error:
                print(error)
    except (KeyboardInterrupt, EOFError):
        print("\nApplication stopped.")
    finally:
        service.close()

if __name__ == "__main__":
    main()
```

### Run and test

From `01_memory`:

```powershell
python -m multi_session_assistant
# Or:
python multi_session_assistant.py
```

```text
=== Multi-Session Conversational AI ===
1. Create New Conversation
2. Open Existing Conversation
3. List All Conversations
4. Delete Conversation
5. Exit
Select option: 1
Conversation title: Sitecore Learning
You: Explain Helix.
AI: Helix defines modular architecture principles...
You: What are its layers?
AI: Foundation, Feature and Project...
You: stats
Stored messages: 4
turns: 2
```

Create another session called Python Learning. Ask about generators, then switch back to Sitecore Learning and ask a follow-up. Each session should receive only its own history. Try `clear`, `mode`, `history`, `stats`, `back` and deletion.

### Design decisions

- `uuid4()` creates a collision-resistant identifier, not an authorization credential.
- `field(default_factory=ChatStatistics)` prevents shared mutable statistics.
- `yield` separates streaming generation from UI rendering; `closing()` ensures cleanup on early exit.
- `[*history, message]` creates a new list; it does not deep-copy its objects.
- `finally` restores accepted history on incomplete generation, including cancellation. Failed counters include cancellations in this revised service.
- The service uses a single synchronous client and disables additional SDK retries. No automatic retry of a partially visible stream.
- Recorded usage is not a billing ledger; failed/cancelled requests can incur charges and missing metadata is tracked only for completed turns.

## Debugging guide

### Error 1: No module named httpx

```powershell
python -m pip install httpx
python -m pip show httpx
python -c "import httpx; print(httpx.__version__)"
```

Your installation output showed `httpx` installed in `E:\ai_series\venv\Lib\site-packages`. Always install with the same Python interpreter used to run the program.

### Error 2: No module named models

Your original folder was `Models` and file `01_chat_session.py`. The import expects `models/chat_session.py`. Rename both, retaining the class name `ChatSession`. On Windows a case-only rename may require an intermediate name.

```powershell
# Run only if the old names still exist.
Rename-Item Models models_temp
Rename-Item models_temp models
Rename-Item models\01_chat_session.py chat_session.py
```

Create `services/__init__.py` if absent. Modern Python supports namespace packages without it, but explicit package initialization is a useful convention.

```powershell
python -c "from models.chat_session import ChatSession; print('Model import successful')"
python -c "from services.chat_service import ChatService; print('Service import successful')"
```

### Error 3: Incorrect module execution

`python -m multi_session_assistant.py` is incorrect: `-m` expects a module name, not a filename. Use `python -m multi_session_assistant` or `python multi_session_assistant.py`.

| Python element | Convention | Example |
|---|---|---|
| Package | lowercase | models |
| Reusable module | snake_case | chat_session.py |
| Class | PascalCase | ChatSession |
| Function | snake_case | create_session |
| Constant | UPPER_CASE | MODEL |

Numbered standalone scripts are fine when executed by filename. Avoid numeric prefixes on modules used in normal import statements.

## Agent architecture

```mermaid
flowchart TD
    U[Next.js UI] --> A[Future FastAPI backend]
    A --> O[Agent orchestration]
    O --> H[Conversation history]
    O --> M[Persistent memory - Lesson 9]
    O --> C[Context manager - Lesson 10]
    O --> G[Gemini]
    O --> T[Tools - Phase 4]
    T --> D[CMS pages and reference documents]
```

For our Contentstack validation capstone, an author may specify Spanish locale, then superscripts, translated CTAs, missing paragraphs and locale-specific images in separate messages. History supplies conversational context, but critical task state should be structured and validated separately.

```json
{
  "task": "content_validation",
  "locale": "es-es",
  "page_url": null,
  "reference_document": null,
  "validation_checks": ["superscripts", "cta_translations", "missing_paragraphs", "locale_images"],
  "status": "awaiting_required_inputs"
}
```

| Approach | Manual history | SDK chat |
|---|---|---|
| Control | Explicit message list | SDK-managed |
| Complexity | Higher | Lower |
| Streaming | Supported | Supported |
| Persistence | Custom | Custom |
| Best use | Advanced context and agent control | Simple conversational apps |

### Production considerations

Use authenticated ownership checks, per-session concurrency control, data retention policies, safe logging and token budgets. Do not treat history or retrieved documents as trusted instructions. Avoid logging private content. Long histories increase input consumption; sliding windows, summaries, relevant memory retrieval and supported caching can help. These are later lessons, not implemented here.

## Practical assignment

Build `39_conversational_ai_workspace.py` with four roles: Technical Assistant, Technical Interviewer, Content Validator and Python Instructor. Add per-session role configuration, rename, delete confirmation, streaming toggle, history reset, per-session token/cost reporting and global dashboard.

```text
1. Create New Conversation
2. Open Existing Conversation
3. Rename Conversation
4. List Conversations
5. Delete Conversation
6. Global Usage Dashboard
7. Exit
```

<details><summary>Hint 1 — Role configuration</summary>

```python
AI_ROLES = {
    "technical": "You are a senior software developer.",
    "interviewer": "Ask one technical interview question at a time.",
    "validator": "Review supplied CMS content for errors.",
    "python": "Teach Python step by step."
}
```

Store the selected role and config on each session and reuse it on reset and rollback.
</details>

<details><summary>Hint 2 — Rename and global statistics</summary>

```python
def rename_session(self, session_id, title):
    if not title.strip():
        raise ChatServiceError("Title cannot be empty.")
    session = self.get_session(session_id)
    session.title = title.strip()
    session.updated_at = datetime.now()

# Active sessions only; maintain separate lifetime totals for deleted sessions.
total = sum(s.statistics.total_tokens for s in service.list_sessions())
```
</details>

| Acceptance test | Expected behavior |
|---|---|
| Create two sessions | Unique IDs and separate histories |
| Tell A your name, ask B | A's name is not supplied to B |
| Return to A | Earlier context available |
| Clear A | History empty; usage retained |
| Switch streaming mode | History preserved |
| Invalid ID | Friendly error |
| Interrupted stream | Previous accepted history restored |
| Rename | Title changes without losing context |
| Delete | Removed from registry |
| Restart | In-memory sessions lost |

Mock API failures for repeatable testing rather than deliberately exhausting quota. The assignment is intentionally left for practice.

## Revision cheat sheet

| Question | Answer |
|---|---|
| Does the model remember independent requests? | Not automatically |
| What roles does Gemini use? | user and model |
| How do we create a chat? | client.chats.create() |
| How do we send a follow-up? | chat.send_message() |
| How do we stream? | chat.send_message_stream() |
| How do we inspect history? | chat.get_history(curated=True) |
| Why do input tokens grow? | Previous messages become new input |
| How do we reset? | Recreate chat with empty history |
| Is history persistent? | No, not in this implementation |
| How do we isolate sessions? | Separate chat objects and IDs |

<details><summary>Why store both user and model messages?</summary>
The model's prior responses supply references and context for follow-up questions.
</details>
<details><summary>Why not blindly retry a failed stream?</summary>
Partial text may already be displayed; retrying could duplicate output. Restore accepted context first.
</details>
<details><summary>Does clearing history reverse API charges?</summary>
No. It only changes future context.
</details>
<details><summary>Why use a service layer?</summary>
It separates generation and session management from console or future web UI code.
</details>

## Learning checklist

- [ ] Understand stateless vs stateful applications.
- [ ] Construct user/model Content objects.
- [ ] Implement manual history with successful-turn commit.
- [ ] Use Gemini Chat SDK and initialize existing history.
- [ ] Implement streaming and failure rollback.
- [ ] Explain the observed 38 → 91 input token increase.
- [ ] Track cumulative tokens and estimated cost.
- [ ] Build reusable session models and service.
- [ ] Test independent conversations and reset/delete operations.
- [ ] Resolve dependency and import errors.
- [ ] Complete the multi-role workspace assignment.

## References and next steps

- [Google Gen AI SDK](https://googleapis.github.io/python-genai/)
- [Gemini text generation](https://ai.google.dev/gemini-api/docs/text-generation)
- [Gemini tokens](https://ai.google.dev/gemini-api/docs/tokens)
- [Python dataclasses](https://docs.python.org/3/library/dataclasses.html)
- [Python modules](https://docs.python.org/3/tutorial/modules.html)
- [Python contextlib](https://docs.python.org/3/library/contextlib.html)

**Implementation notes:** The code is syntax-checked, not live API tested. It assumes a compatible installed Google Gen AI SDK and your existing model identifier. The examples are synchronous, text-only and single-user. They do not implement persistent storage, authentication, concurrent access, context limits or comprehensive billing accounting. Compared with the original lesson, the service counts cancelled/abandoned generations as failed requests and uses explicit generator cleanup and rollback for both generation modes. The actual project folder layout is retained with corrected import names.

### Next: Lesson 09 — Short-Term & Persistent Memory

JSON serialization, SQLite, session restoration, user-specific memory and reusable storage services. Lesson 10 introduces context budgets and summarization. Later phases introduce function calling, agents from scratch, RAG, LangGraph/MCP and production architecture.

> **Key takeaway:** Conversation intelligence comes from supplying relevant context. Reliable AI agents must manage that context efficiently, securely and explicitly.
