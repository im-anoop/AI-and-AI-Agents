# Phase 4 & 5 — AI Agents, Multi-Agent Systems & RAG

## A Detailed Concept Guide: Chapters 13 to 17

> **Goal of this guide:** Move from *calling an LLM* to *building systems that can plan, use tools, remember, collaborate, and answer from your own documents.*
>
> **Stack used in examples:** Python + Gemini API (`google-genai`) + ChromaDB for vectors. Concepts apply to any LLM.

### How to Use This File

1. Read the concept first, do not jump to code.
2. Run the small example for that section.
3. At the end of each chapter, build the mini-project without copying blindly.
4. Keep this as your GitHub notes / revision file.

### Roadmap

```mermaid
flowchart LR
    A[LLM] --> B[AI Assistant]
    B --> C[AI Agent]
    C --> D[ReAct + Planning]
    D --> E[Multi-Agent System]
    E --> F[RAG]
    F --> G[Advanced RAG]
    G --> H[Enterprise Retrieval System]
```

| Phase | Chapters | You Learn To Build |
|---|---|---|
| Phase 4 | 13, 14, 15 | Agents that think, act, and collaborate |
| Phase 5 | 16, 17 | Apps that answer from private documents |

---

# Chapter 13 — Introduction to AI Agents

## 13.1 What Is an AI Agent?

An **AI Agent** is a system where an LLM does not just reply once. It pursues a **goal** over multiple steps, decides what to do next, uses **tools**, observes results, and continues until the goal is done or it needs help.

**Simple definition:**

> Agent = LLM (Brain) + Goal + Tools + Memory + Loop

**Example goal:** "Research the top 3 competitors of my rug store, compare prices, and make a summary table."

A normal chatbot gives text. An agent will:

1. Break the goal into tasks
2. Search the web using a tool
3. Read pages
4. Compare data
5. Create the table
6. Check if anything is missing

### Key Properties of an Agent

- **Autonomy:** Works without step-by-step human instructions
- **Perception:** Receives input from user, tools, files, APIs, environment
- **Reasoning:** Decides the next best action
- **Action:** Calls tools, writes files, sends requests, runs code
- **Persistence:** Keeps working across multiple steps toward a goal

### Levels of Autonomy

| Level | Name | Example |
|---|---|---|
| 0 | LLM | Answers one prompt |
| 1 | Assistant | Chat with history, no tools |
| 2 | Tool-using Assistant | Calls calculator/search when asked |
| 3 | Agent | Plans and executes multi-step goal |
| 4 | Multi-Agent | Team of agents delegates work |
| 5 | Fully Autonomous | Runs long-term with minimal supervision |

Most real products today are Level 2 to 4. Level 5 is risky without guardrails.

---

## 13.2 LLM vs AI Assistant vs AI Agent

This is the most important distinction in this phase.

| Feature | LLM | AI Assistant | AI Agent |
|---|---|---|---|
| Core job | Predict / generate text | Help user in conversation | Complete a goal |
| Input | One prompt | Conversation | Goal |
| Output | Text | Text / answer | Actions + final result |
| Tools | No | Sometimes | Yes, core part |
| Planning | No | Very little | Yes |
| Memory | Context window only | Chat history | Short + long-term memory |
| Loop | Single call | Turn by turn with human | Self-loop until done |
| Example | Gemini, GPT, Claude model itself | ChatGPT chat, Gemini chat | Research agent, coding agent, support agent that checks order and refunds |

**Analogy:**

- **LLM** = Brain in a jar
- **Assistant** = Brain + mouth, talks to you
- **Agent** = Brain + mouth + hands + notebook + to-do list

> Remember: The LLM is not the agent. The LLM is *inside* the agent.

---

## 13.3 Agent Architecture

```mermaid
flowchart TD
    U[User Goal] --> P[Planner]
    P --> B[LLM Brain - Reasoning]
    B --> D{Decision: Tool or Answer?}
    D -->|Tool| T[Tools: Search, Code, DB, API, Files]
    T --> O[Observation / Result]
    O --> B
    D -->|Done| A[Final Answer]
    B <--> M[Memory: History, State, Vector DB]
```

### Components Explained

**1. LLM Brain**
Reasons, plans, decides tool, writes final answer. It does not execute anything itself.

**2. System Prompt / Instructions**
Defines role, rules, personality, output format, when to stop, when to ask human.

Example: `You are a research agent. Always cite sources. Never guess prices.`

**3. Tools**
Functions the agent can call: `search_web()`, `read_pdf()`, `query_database()`, `send_email()`, `run_python()`.

Tools are how agents affect the real world. Without tools, an agent is just thinking in circles.

**4. Memory**
- Conversation history
- Current task state
- Long-term facts in a database / vector store

**5. Planner**
Breaks a big goal into smaller steps. Sometimes the LLM itself is the planner.

**6. Executor**
Actually runs the tool call safely and returns the result.

**7. Observation**
Tool result fed back to LLM: "Search returned 5 results..." The LLM then decides next step.

---

## 13.4 Goals, Planning and Execution

Agents work on **goals**, not just questions.

| Type | Example |
|---|---|
| Question | "What is RAG?" |
| Task | "Summarize this PDF" |
| Goal | "Create a study plan for RAG and make daily notes for 7 days" |

### Planning

Planning means creating steps before or during execution.

**Example Goal:** "Plan a 3-day trip to Goa under ₹20,000"

Plan:
1. Find transport options
2. Find hotels under budget
3. Find places to visit
4. Calculate total cost
5. If over budget, adjust hotel
6. Produce itinerary

### Execution

Execution is doing each step, observing result, and **re-planning if needed**.

Good agents do not follow a plan blindly. If a tool fails or data changes, they adapt.

> **Rule:** Plan is a guide, not a script.

---

## 13.5 Agent Decision-Making

At every step, the agent must decide:

- Should I think more?
- Should I call a tool? Which one? With what arguments?
- Should I ask the human?
- Am I done?

### How Decisions Are Made

**1. LLM Reasoning**
The model reads goal + history + observations and predicts next action. This is flexible but can be unpredictable.

**2. Rules / Policies (Guardrails)**
Hard rules in code:
- Never spend more than ₹X without approval
- Max 10 tool calls
- Never delete files
- Only use allowed tools

**3. Scoring / Routing**
For simple decisions, use code, not LLM. Example: If user asks about order status, route to Order Agent. Faster and cheaper.

### Good Decision Design

- Give clear tool descriptions. Bad description = wrong tool selection.
- Give few, focused tools. 5 good tools > 50 confusing tools.
- Force structured output for decisions: JSON with `action`, `tool`, `args`, `reason`.
- Always have a stop condition.

---

## 13.6 Agent Execution Loop

This loop is the heart of every agent framework: LangGraph, CrewAI, AutoGen, or your own code.

```python
while not done and steps < max_steps:
    thought = llm.think(goal, history, observations)
    action = llm.decide(thought)          # tool call or final answer
    if action.type == "final":
        break
    observation = execute_tool(action)     # real function runs
    history.append((action, observation))
    steps += 1
```

### Step by Step

1. **Observe:** What is the goal? What happened so far?
2. **Think:** What is missing? What should I do next?
3. **Act:** Call a tool or answer
4. **Observe Result:** Did it work? What did I learn?
5. **Repeat** until done, failed, or limit reached

### Safety Limits You Must Always Add

- `max_steps` e.g. 10 or 20, prevents infinite loop and bill shock
- Timeout per tool
- Retry limit for failed tools
- Human approval for dangerous actions

---

## 13.7 Building Your First AI Agent

We will build a simple agent with 2 tools: calculator and a fake weather tool. In real life, replace weather with a real API.

```python
# pip install google-genai
from google import genai
from google.genai import types
import os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# 1. Define tools as normal Python functions
def calculator(expression: str) -> str:
    """Evaluate a simple math expression. Example: 245 * 18"""
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"Error: {e}"

def get_weather(city: str) -> str:
    """Get current weather for a city."""
    fake_data = {"Mumbai": "32C, humid", "Delhi": "28C, clear", "Bangalore": "24C, cloudy"}
    return fake_data.get(city, "Weather data not available")

# 2. Create chat with tools - Gemini will decide when to call them
chat = client.chats.create(
    model="gemini-2.5-flash",
    config=types.GenerateContentConfig(
        tools=[calculator, get_weather],
        system_instruction="You are a helpful agent. Use tools when needed. Think step by step."
    )
)

response = chat.send_message(
    "What is the weather in Mumbai, and if I travel 245 km at 18 km per litre, how much fuel do I need? Calculate 245/18"
)
print(response.text)
```

**What happened inside?**

1. LLM read goal
2. Decided it needs weather + calculator
3. SDK called your Python functions
4. Results went back to LLM as observations
5. LLM produced final answer

That is an agent loop, even if the SDK hides it.

**Your Practice Task:**
Add a third tool `get_time(city)` or `search_notes(query)` and test when the agent chooses it.

---

# Chapter 14 — Advanced Agentic Workflows

## 14.1 ReAct Architecture

**ReAct = Reasoning + Acting**

Paper idea: Interleave thinking and tool use, instead of thinking all at once or acting blindly.

Format:

```text
Thought: I need current price, I should search.
Action: search_web("iPhone 16 price India")
Observation: Price is ₹79,900 on store X.
Thought: Now I can compare with budget.
Action: calculator("79900 - 70000")
Observation: 9900
Thought: It is over budget, I should suggest alternative.
Final Answer: ...
```

### Why ReAct Works

- Reasoning helps choose correct tool
- Observation grounds the agent in real data, reduces hallucination
- Trace is debuggable: you can see where it went wrong

Almost every modern agent is ReAct or a variation of it.

---

## 14.2 Reasoning and Acting

| Only Reasoning (Chain-of-Thought) | Only Acting | ReAct |
|---|---|---|
| Thinks, but may hallucinate facts | Calls tools randomly | Thinks, acts, checks, thinks again |
| No real data | No plan | Grounded and planned |
| Example: guesses price | Example: searches everything | Example: searches only what is needed |

**Important:** Do not expose raw internal reasoning to end users in production if it contains sensitive logic. Show a summary like "Searching..." / "Comparing prices..." instead.

### Designing Good Reasoning Prompts

```text
For each step:
1. State what you know
2. State what is missing
3. Choose ONE tool to get it
4. After observation, update your knowledge
Stop when goal is complete.
```

---

## 14.3 Planning and Task Decomposition

Complex goals fail if you try in one step. Break them.

**Goal:** "Build a research report on EV market in India"

**Decomposition:**
- Subtask 1: Market size and growth
- Subtask 2: Top companies
- Subtask 3: Government policy
- Subtask 4: Challenges
- Subtask 5: Future outlook
- Subtask 6: Write report with citations

### Two Main Planning Styles

**1. ReAct (Step-by-Step Planning)**
Plan one step, do it, plan next. Flexible, good for unknown tasks.

**2. Plan-and-Execute**
Create full plan first, then execute each step, re-plan if needed. Better for predictable, long tasks, cheaper because planner LLM is called less.

```mermaid
flowchart LR
    G[Goal] --> P[Planner: Create Steps]
    P --> E1[Execute Step 1]
    E1 --> E2[Execute Step 2]
    E2 --> C{Plan still valid?}
    C -->|No| P
    C -->|Yes| F[Final Result]
```

**Tip:** Use a stronger model for planning, a faster/cheaper model for execution steps.

---

## 14.4 Autonomous Task Execution

Autonomous does not mean uncontrolled. It means the agent continues without human pushing each step.

### Requirements for Safe Autonomy

- Clear goal and definition of done
- Max steps, max time, max cost
- Tool allowlist
- Error handling: retry, fallback tool, or ask human
- Logging every thought, action, observation
- Checkpointing state so it can resume

### Common Failure Modes

| Failure | Cause | Fix |
|---|---|---|
| Infinite loop | No stop condition | Max steps + done check |
| Tool loop | Same call repeated | Detect duplicate calls |
| Hallucinated tool args | Vague tool schema | Strict types, examples |
| Cost explosion | Too many LLM calls | Smaller model, caching, limit |
| Wrong final answer | No verification step | Add reviewer / self-check step |

Add a **verification step**: "Before final answer, check: Did I answer all parts? Are numbers from tools, not guessed?"

---

## 14.5 Agent State Management

**State** is everything the agent needs to remember during a task.

```python
state = {
    "goal": "Research EV market",
    "plan": ["market size", "companies", "policy"],
    "completed_steps": ["market size"],
    "observations": {"market_size": "..."},
    "current_step": 1,
    "messages": [],
    "status": "running"  # running, waiting_human, done, failed
}
```

### Why State Matters

- Resume after crash / pause
- Human can inspect progress
- Multi-agent systems share state
- Debugging: replay what happened

In frameworks: LangGraph calls this graph state, CrewAI uses task outputs, your own code can use a dict + JSON file / database.

**Rule:** Never keep important state only inside LLM context. Store it in code.

---

## 14.6 Human-in-the-Loop (HITL)

Human approval at critical points.

**Use HITL when action is:**
- Irreversible: delete, send email, publish
- Expensive: payment, booking
- Sensitive: medical, legal, personal data
- Low confidence: agent is unsure

```mermaid
flowchart TD
    A[Agent proposes action] --> B{Risky?}
    B -->|No| C[Execute automatically]
    B -->|Yes| D[Ask Human: Approve / Edit / Reject]
    D -->|Approve| C
    D -->|Edit| A
    D -->|Reject| E[Stop / Re-plan]
```

**Good HITL design:** Show human a clear summary, not raw logs.
Example: "I will send this email to 50 customers. Preview: ... [Approve] [Edit]"

HITL is not failure. In enterprise products, it is a feature.

---

## 14.7 Agent Memory Integration

| Memory Type | What It Stores | Example | Storage |
|---|---|---|---|
| Short-term | Current conversation / task | Last 10 messages | RAM / context |
| Long-term Semantic | Facts about user/world | "User prefers Hindi, budget ₹20k" | Vector DB / SQL |
| Episodic | Past experiences | "Last trip agent booked hotel X, user liked it" | DB + embeddings |
| Procedural | How to do tasks | Instructions, skills, workflows | Prompt / files |

### Memory Workflow

1. **Write:** After task, extract important facts, save them
2. **Read:** At start of new task, retrieve relevant memories
3. **Update:** If fact changes, overwrite old one
4. **Forget:** Delete outdated / user-requested data

Do not save everything. Save only useful, non-sensitive facts with user consent.

This connects directly to RAG: long-term memory is often implemented as RAG over past conversations.

---

## 14.8 Building an Autonomous Research Agent

**Goal Input:** Topic
**Output:** Structured report with sources

### Architecture

```text
User Topic
  -> Planner: create 4-5 research questions
  -> For each question: Search tool -> Read -> Summarize
  -> Writer: combine summaries into report
  -> Reviewer: check missing points / unsupported claims
  -> Final Report (Markdown)
```

### Skeleton Code

```python
from google import genai
import os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-2.5-flash"

def ask(prompt: str) -> str:
    return client.models.generate_content(model=MODEL, contents=prompt).text

def search_web(query: str) -> str:
    # Replace with real search API: Tavily, Serper, Brave, Google Search grounding
    return f"[Search results for: {query}] ..."

def research_agent(topic: str):
    plan = ask(f"Create 4 research questions to write a report on: {topic}. Return numbered list only.")
    print("PLAN:\n", plan)

    questions = [line.strip() for line in plan.splitlines() if line.strip()]
    notes = []
    for q in questions[:4]:
        results = search_web(q)
        summary = ask(f"Summarize these results for question '{q}':\n{results}\nKeep facts and numbers.")
        notes.append(f"## {q}\n{summary}")

    report = ask("Write a clear report from these notes:\n\n" + "\n\n".join(notes))
    review = ask(f"Review this report. List missing points or unsupported claims:\n{report}")
    print("\nREVIEW:\n", review)
    return report

# print(research_agent("EV market in India 2026"))
```

**Upgrade ideas:** Real search API, save report to `.md`, add citations, add HITL before final publish.

---

# Chapter 15 — Multi-Agent Systems

## 15.1 Introduction to Multi-Agent Architecture

One agent doing everything becomes messy: huge prompt, too many tools, confused role.

**Multi-Agent System:** Multiple specialized agents, each with one clear job, working together.

**Analogy:** One person doing research, writing, design, and review vs a team: Researcher, Writer, Designer, Reviewer.

### When to Use Multi-Agent

- Task has clear separate roles
- Different tools per role
- Need parallel work
- Need review / debate for quality

### When NOT to Use

- Simple task, one agent is enough
- Adding agents only adds cost, latency, and failure points

> Start with one agent. Split only when prompt/tools become unmanageable.

---

## 15.2 Creating Specialized Agents

Each agent needs 4 things:

```python
agent = {
    "role": "Researcher",
    "goal": "Find accurate facts with sources",
    "system_prompt": "You are a researcher. Never write final article. Only return facts + sources.",
    "tools": ["search_web", "read_url"],
    "model": "gemini-2.5-flash"
}
```

### Examples

| Agent | Role | Tools | Output |
|---|---|---|---|
| Researcher | Find facts | Search, browser | Notes + sources |
| Analyst | Compare, calculate | Calculator, code, DB | Tables, insights |
| Writer | Write clearly | None / file write | Draft |
| Reviewer | Check quality | None | Feedback, corrections |
| Coder | Write code | Code execution, files | Code + tests |

**Design rule:** If you cannot describe agent job in one line, it is too broad.

---

## 15.3 Agent Communication

Agents need to pass information. Three patterns:

**1. Direct Message**
Agent A output becomes Agent B input.
`Researcher -> notes -> Writer`

**2. Shared State / Blackboard**
All agents read/write a common state dict / database.
Useful when many agents work in parallel.

**3. Supervisor Message**
Workers report only to supervisor, supervisor decides next.
Cleaner control, less chaos.

### Message Format

Use structured messages, not free chat between agents:

```json
{
  "from": "researcher",
  "to": "writer",
  "task": "write_intro",
  "content": "Key facts...",
  "sources": ["url1", "url2"],
  "status": "done"
}
```

Structured = predictable, debuggable, cheaper.

---

## 15.4 Agent Collaboration

| Pattern | Flow | Best For |
|---|---|---|
| Sequential / Pipeline | A -> B -> C | Research -> Write -> Review |
| Parallel | A, B, C at same time -> Combine | Research 3 topics at once |
| Hierarchical | Supervisor delegates to workers | Complex projects |
| Debate / Review | A proposes, B critiques, A improves | Quality, reasoning |
| Round-robin Chat | Agents discuss in turns | Brainstorming, simulation |

Most production systems use **Sequential + Hierarchical**. Debate is powerful but expensive.

---

## 15.5 Supervisor and Worker Agents

```mermaid
flowchart TD
    U[User Goal] --> S[Supervisor Agent]
    S --> W1[Researcher Worker]
    S --> W2[Analyst Worker]
    S --> W3[Writer Worker]
    W1 --> S
    W2 --> S
    W3 --> S
    S --> F[Final Answer]
```

**Supervisor jobs:**
- Understand goal
- Break into tasks
- Choose which worker for each task
- Check worker output
- Decide if more work needed
- Produce final answer

**Worker jobs:**
- Do only assigned task
- Return structured result
- Do not talk to user directly

This is the pattern behind many frameworks and enterprise systems because control stays in one place.

---

## 15.6 Task Delegation

Delegation is not just sending task. It needs clear contract.

**Bad delegation:** "Research this topic."
**Good delegation:**

```text
Task: Find top 5 EV companies in India by sales in 2025
Output format: Table with Company, Sales, Source
Limit: Use search tool max 3 times
Do not: Write opinion or conclusion
```

### Routing: Who Gets the Task?

- **Rule-based:** If task contains "code" -> Coder agent. Fast, predictable.
- **LLM-based:** Supervisor LLM reads task and chooses worker. Flexible.
- **Hybrid:** Rules first, LLM for unclear cases. Best in production.

Also handle failure: If worker fails or output is poor, supervisor can retry, assign another worker, or ask human.

---

## 15.7 Building a Multi-Agent Project

**Project:** Blog / Report Generator Team

```python
from google import genai
import os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-2.5-flash"

def run_agent(role_prompt: str, task: str) -> str:
    response = client.models.generate_content(
        model=MODEL,
        contents=task,
        config={"system_instruction": role_prompt}
    )
    return response.text

def multi_agent_project(topic: str):
    # 1. Researcher
    notes = run_agent(
        "You are a researcher. Return only facts, bullet points, and sources. No article writing.",
        f"Research this topic: {topic}"
    )
    print("\n--- RESEARCHER ---\n", notes)

    # 2. Writer
    draft = run_agent(
        "You are a writer. Write clear, simple article with headings. Use only given notes.",
        f"Write article on {topic} using notes:\n{notes}"
    )
    print("\n--- WRITER ---\n", draft)

    # 3. Reviewer
    review = run_agent(
        "You are a strict reviewer. Check facts, clarity, missing points. Give corrections list.",
        f"Review this draft:\n{draft}\n\nOriginal notes:\n{notes}"
    )
    print("\n--- REVIEWER ---\n", review)

    # 4. Writer revises
    final = run_agent(
        "You are a writer. Improve draft using reviewer feedback. Return final article only.",
        f"Draft:\n{draft}\n\nFeedback:\n{review}"
    )
    return final

# final_article = multi_agent_project("How RAG works for beginners")
# print(final_article)
```

**What you learned:** Specialization, sequential collaboration, structured handoff, review loop. This same pattern scales to coding teams, support teams, and data analysis teams.

---

# Phase 5 — Advanced AI Applications

# Chapter 16 — Retrieval-Augmented Generation (RAG)

## 16.1 What Is RAG?

**Problem:** LLM does not know your private documents, latest data, or company policies. It may hallucinate.

**RAG solution:** Before answering, **retrieve** relevant documents, then give them to LLM as context to **generate** answer.

> RAG = Open-book exam. LLM does not memorize book, it looks up relevant pages, then answers.

```mermaid
flowchart LR
    subgraph Indexing - Offline
        D[Documents] --> C[Chunking]
        C --> E[Embeddings]
        E --> V[(Vector DB)]
    end
    subgraph Query - Online
        Q[User Question] --> QE[Embed Question]
        QE --> S[Search Vector DB]
        V --> S
        S --> R[Top Relevant Chunks]
        R --> L[LLM + Question + Chunks]
        L --> A[Grounded Answer with Sources]
    end
```

### RAG vs Fine-Tuning

|  | RAG | Fine-Tuning |
|---|---|---|
| Teaches new facts | Yes, via retrieval | Hard, facts baked in weights |
| Update data | Easy, update DB | Retrain model |
| Private data | Stays in your DB | Goes into training |
| Citations | Yes, show source chunk | No |
| Best for | Knowledge, documents, support | Style, format, behaviour |

For most document Q&A products, start with RAG, not fine-tuning.

---

## 16.2 Embeddings

An **embedding** converts text into a list of numbers (vector) that captures meaning.

```text
"King"    -> [0.21, -0.54, 0.88, ...]
"Queen"   -> [0.19, -0.51, 0.85, ...]  # close to King
"Banana"  -> [-0.72, 0.10, -0.33, ...] # far
```

Similar meaning = vectors close in space, even if words are different.
"How to reset password?" is close to "Forgot password steps" — keyword search might miss, semantic search finds it.

### Key Concepts

- **Dimension:** Length of vector, e.g. 768, 1536, 3072. Higher can capture more, but storage/compute more.
- **Cosine Similarity:** Measures angle between vectors. 1 = same direction, 0 = unrelated.
- **Same model rule:** Documents and query must use same embedding model.

### Gemini Embedding Example

```python
from google import genai
import os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

result = client.models.embed_content(
    model="gemini-embedding-001",
    contents="What is Retrieval-Augmented Generation?"
)
vector = result.embeddings[0].values
print(len(vector))
print(vector[:5])
```

---

## 16.3 Vector Databases

Normal DB searches exact values. Vector DB searches **nearest vectors** fast, even with millions of chunks.

| Database | Type | Best For |
|---|---|---|
| ChromaDB | Local / open-source | Learning, prototypes |
| FAISS | Library, not full DB | Fast local search, research |
| Pinecone | Managed cloud | Production, scale, easy |
| pgvector | Postgres extension | Already using Postgres |
| Qdrant / Weaviate / Milvus | Open-source / cloud | Production, filtering, scale |

### How Search Works: ANN

Exact search over millions vectors is slow. Vector DBs use **Approximate Nearest Neighbor (ANN)**, commonly **HNSW** graph index, to find close vectors very fast with tiny accuracy trade-off.

Each record stored:

```json
{
  "id": "chunk_42",
  "vector": [0.12, -0.44, "..."],
  "text": "Original chunk text...",
  "metadata": {"source": "policy.pdf", "page": 5, "date": "2026-01-10"}
}
```

Metadata is critical for filtering in Chapter 17.

---

## 16.4 Document Processing

RAG quality starts before embeddings. Garbage in, garbage out.

### Pipeline

1. **Load:** PDF, DOCX, TXT, HTML, CSV, Notion, website
2. **Extract text:** Keep headings, page numbers
3. **Clean:** Remove headers/footers, duplicate spaces, broken lines
4. **Structure:** Keep metadata: source, page, section, author, date
5. **Chunk:** Split into pieces (next section)

### Common Tools

- `PyMuPDF` / `pypdf` for PDF
- `python-docx` for Word
- `BeautifulSoup` for HTML
- `Unstructured` / `LlamaIndex` loaders for many formats

**Watch out:** Scanned PDF needs OCR. Tables and images need special handling. A table split across chunks loses meaning.

---

## 16.5 Chunking and Retrieval

LLM context is limited, and embedding a whole 100-page PDF as one vector loses detail. So split into **chunks**.

### Basic Chunking Parameters

- **Chunk size:** e.g. 500-1000 characters / 200-400 tokens
- **Overlap:** e.g. 50-100 characters, so meaning at boundary is not lost

```text
Document: [AAAAAAAAAABBBBBBBBBBCCCCCCCCCC]
Chunk 1:  [AAAAAAAAAA BB]
Chunk 2:            [BBBBBBBBBB CC]
Chunk 3:                      [CCCCCCCCCC]
Overlap keeps context between chunks.
```

| Chunk Too Small | Chunk Too Large |
|---|---|
| Loses context, fragment answers | Irrelevant text, diluted embedding |
| Many chunks, noisy retrieval | Fewer chunks, less precise |

### Retrieval

At query time:
1. Embed question
2. Search vector DB for top-k closest chunks, e.g. k=4 or 5
3. Pass those chunks to LLM

Choosing k: Too small = missing info. Too large = noise, cost, confusion. Start k=4, test and tune.

---

## 16.6 Semantic Search

**Keyword Search:** Matches exact words. "car" does not match "automobile".
**Semantic Search:** Matches meaning. "car" matches "automobile", "vehicle".

| Query | Keyword Finds | Semantic Finds |
|---|---|---|
| "how to fix login issue" | Pages with exact words login, issue | "Troubleshooting authentication errors" |

Semantic search is powerful, but weak for exact codes, names, IDs: `ERR_4042`, `SKU-8821`. That is why hybrid search exists in Chapter 17.

---

## 16.7 RAG with Gemini

Full flow in code concept:

```python
# 1. Embed document chunks and store
# 2. Embed user question
# 3. Retrieve top chunks
# 4. Build prompt
prompt = f"""
Answer only using the context below.
If answer is not in context, say "I don't know based on documents."
Cite source name for each fact.

Context:
{retrieved_chunks}

Question: {user_question}
"""
# 5. Gemini generates grounded answer
```

**Prompt rules that reduce hallucination:**
- "Answer only from context"
- "Say I don't know if not present"
- "Cite sources"
- Keep temperature low for factual Q&A, e.g. 0.2

---

## 16.8 Building a Document Q&A Assistant

Complete beginner project with ChromaDB.

```python
# pip install google-genai chromadb
from google import genai
import chromadb, os

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
EMBED_MODEL = "gemini-embedding-001"
LLM_MODEL = "gemini-2.5-flash"

def embed(text: str):
    result = client.models.embed_content(model=EMBED_MODEL, contents=text)
    return result.embeddings[0].values

# 1. Sample documents - replace with your PDF chunks
documents = [
    "Our refund policy allows returns within 30 days with receipt.",
    "Shipping takes 3-5 business days in India. Express shipping is 1-2 days.",
    "Customer support is available Monday to Saturday, 9 AM to 6 PM IST.",
    "Rugs should be vacuumed weekly and professionally cleaned yearly."
]

# 2. Store in Chroma
chroma = chromadb.Client()
collection = chroma.create_collection("docs")
for i, doc in enumerate(documents):
    collection.add(ids=[str(i)], embeddings=[embed(doc)], documents=[doc],
                   metadatas=[{"source": f"doc_{i}"}])

# 3. Ask question
def ask(question: str):
    results = collection.query(query_embeddings=[embed(question)], n_results=2)
    chunks = results["documents"][0]
    context = "\n".join(chunks)
    prompt = f"Answer only from context. If not found, say I don't know.\n\nContext:\n{context}\n\nQuestion: {question}"
    answer = client.models.generate_content(model=LLM_MODEL, contents=prompt)
    return answer.text, chunks

answer, sources = ask("How many days do I have to return a product?")
print(answer)
print("\nSources used:", sources)
```

**Next upgrades:** Load real PDF, chunk properly, add chat history, build UI with Streamlit/FastAPI, show citations.

---

# Chapter 17 — Advanced RAG

Basic RAG works for demo. Production RAG fails in predictable ways. This chapter fixes them.

## 17.1 Limitations of Basic RAG

| Problem | Example | Root Cause |
|---|---|---|
| Wrong chunk retrieved | Answer exists but not in top-k | Bad chunking / embedding |
| Chunk lacks context | "It is 30 days" - what is it? | Chunk split from heading |
| Exact term missed | Search `SKU-8821` fails | Semantic only |
| Too much noise | 5 chunks, 4 irrelevant | No reranking / filtering |
| Vague query | "Tell me about policy" | Query too short |
| Hallucination | LLM adds facts not in context | Weak prompt / no grounding check |
| Stale data | Old policy retrieved | No date metadata filter |

Advanced RAG is mostly about **better retrieval**, not bigger LLM.

> In RAG, retrieval quality decides answer quality.

---

## 17.2 Advanced Chunking Strategies

**1. Recursive Chunking**
Split by paragraph, then sentence, then character, respecting structure. Good default. LangChain `RecursiveCharacterTextSplitter`.

**2. Semantic Chunking**
Split where meaning changes, using embedding similarity between sentences. Chunks are topic-coherent.

**3. Parent-Child / Small-to-Big**
Store small chunks for precise search, but return larger parent chunk to LLM for context.

```text
Search: small child chunk "refund within 30 days"
Return to LLM: full parent section "Refund Policy ... conditions, exceptions..."
```

Best of both: precision + context.

**4. Structure-Aware Chunking**
Split by headings, sections, markdown headers. Keep heading inside chunk text:
`[Refund Policy > Time Limit] Returns allowed within 30 days...`

**5. Proposition / Sentence Chunking**
Break into atomic facts. Very precise, but more storage and processing.

**Practical recommendation:** Start recursive + heading-aware, then try parent-child.

---

## 17.3 Metadata Filtering

Filter before / during vector search using metadata.

Examples:
- Only documents from 2026
- Only `department = HR`
- Only `source = policy.pdf`
- User can only access their company documents, **security filter**

```python
results = collection.query(
    query_embeddings=[embed(question)],
    n_results=5,
    where={"department": "HR", "year": 2026}
)
```

**Critical for enterprise:** Access control must be in retrieval filter, not just prompt. Never retrieve documents user is not allowed to see and hope LLM hides them.

Design metadata schema on day one: `source, page, section, date, author, department, access_level, doc_type`.

---

## 17.4 Hybrid Search (Keyword + Semantic)

Combine:
- **BM25 keyword search:** Great for exact names, codes, rare terms
- **Vector semantic search:** Great for meaning

```mermaid
flowchart LR
    Q[Query] --> K[BM25 Keyword Search]
    Q --> V[Vector Search]
    K --> F[Fusion: Reciprocal Rank Fusion]
    V --> F
    F --> R[Top Combined Results]
```

**Reciprocal Rank Fusion (RRF):** Combine ranked lists by rank position, not raw scores, because BM25 and cosine scores are on different scales.

```text
RRF score = 1/(60 + rank_in_list1) + 1/(60 + rank_in_list2)
```

Hybrid search is one of the highest-impact upgrades for real documents with names, IDs, and technical terms.

---

## 17.5 Reranking Retrieved Documents

First retrieval is fast but approximate: get top 20-50 candidates.
Then **reranker** reads query + each chunk together and scores relevance accurately. Keep top 4-5 for LLM.

|  | Embedding Search | Reranker (Cross-Encoder) |
|---|---|---|
| How | Compare vectors separately | Read query + chunk together |
| Speed | Very fast, millions docs | Slower, only for candidates |
| Accuracy | Good | Much better |

Models/services: Cohere Rerank, BGE Reranker, Jina Reranker, cross-encoder models.

**Flow:** Retrieve 30 -> Rerank -> Top 5 -> LLM

This reduces noise and improves answer a lot with small cost.

---

## 17.6 Query Transformation

User query is often bad for search. Transform it before retrieval.

**1. Query Rewriting**
`"that refund thing?"` -> `"What is the refund policy time limit and conditions?"`
Use chat history to make standalone query.

**2. Multi-Query**
Generate 3 versions of query, search all, combine results. Increases recall.

**3. Query Decomposition**
`"Compare refund and shipping policy"` -> Search refund separately + shipping separately.

**4. HyDE (Hypothetical Document Embeddings)**
LLM writes a hypothetical answer, embed that answer for search. Hypothetical answer is closer in style to real documents than short question.

**5. Step-Back Prompting**
Ask broader question first to get background, then specific.

Use transformation when queries are vague, conversational, or multi-part. It adds LLM cost/latency, so measure benefit.

---

## 17.7 Contextual Retrieval

Problem: Chunk alone loses context.
Example chunk: `"It increased by 15% in Q3."` Increased what? Which company?

**Contextual Retrieval (popularized by Anthropic):**
Before embedding, use LLM to add short context prefix to each chunk explaining where it belongs.

```text
Original chunk:
"It increased by 15% in Q3."

Contextualized chunk:
"[From Acme Corp 2025 Q3 Report, Revenue section]
Acme revenue increased by 15% in Q3."
```

Then embed contextualized chunk, and also use it for BM25 hybrid search.

Result: Much better retrieval for chunks that depend on document context. Cost: One LLM call per chunk during indexing, can use small/cheap model and prompt caching.

Simpler version you can do today: Prepend document title + heading path to every chunk.

---

## 17.8 RAG Evaluation

You cannot improve RAG by guessing. Measure it.

### Create Test Set
50-100 real questions with expected answer and expected source chunk. This is your gold dataset.

### Key Metrics (RAGAS Framework)

| Metric | Question It Answers |
|---|---|
| **Faithfulness** | Is answer supported by retrieved context? No hallucination? |
| **Answer Relevancy** | Does answer actually address question? |
| **Context Precision** | Are retrieved chunks relevant, or noisy? |
| **Context Recall** | Did retrieval find all needed info? |

### Evaluate Retrieval and Generation Separately

- If correct chunk not retrieved -> Fix chunking, hybrid, reranking, query transform
- If chunk retrieved but answer wrong -> Fix prompt, LLM, context size

Track metrics every time you change chunk size, embedding model, or k. Otherwise you are tuning blind.

Tools: RAGAS, TruLens, LangSmith, Phoenix, or simple LLM-as-judge with your test set.

---

## 17.9 Building an Advanced RAG System

Combine everything into production pipeline:

```mermaid
flowchart TD
    subgraph Indexing
        D[Docs] --> P[Parse + Clean + Metadata]
        P --> CH[Structure-Aware Chunking]
        CH --> CX[Add Context Prefix]
        CX --> EM[Embeddings]
        EM --> V[(Vector DB)]
        CX --> BM[BM25 Index]
    end
    subgraph Query
        Q[User Query] --> QT[Rewrite / Multi-Query]
        QT --> HS[Hybrid Search]
        V --> HS
        BM --> HS
        HS --> MF[Metadata / Access Filter]
        MF --> RR[Rerank Top 30 to Top 5]
        RR --> LLM[Gemini with Citations Prompt]
        LLM --> A[Answer + Sources]
        A --> EV[Log + Evaluate]
    end
```

### Build Order (Do Not Build All at Once)

1. Basic RAG working end-to-end
2. Add metadata + citations
3. Add evaluation test set
4. Try hybrid search, measure
5. Add reranking, measure
6. Improve chunking / contextual retrieval, measure
7. Add query rewriting for chat history

Each step must improve metric, otherwise remove it. Complexity without measurement is just cost.

---

## Project: Advanced Enterprise Document Retrieval System

### Problem Statement
Employees ask questions across policies, SOPs, contracts, manuals. System must answer only from allowed documents, with citations, fast, and measurable quality.

### Requirements

- Upload PDF/DOCX/HTML, auto-index
- Role-based access: HR docs only for HR, etc.
- Hybrid search + reranking
- Answer with source, page, section citation
- "I don't know" when not found, never hallucinate
- Admin dashboard: documents, failed indexing, popular questions
- Evaluation set and quality metrics
- Logging, feedback thumbs up/down from users

### Suggested Architecture

```text
Frontend (Next.js / Streamlit)
        |
API (FastAPI)
        |
  +-----+------+--------+
  |            |        |
Auth      RAG Service  Document Service
                |        |
         Vector DB    Object Storage
         + BM25       + Parsing Queue
                |
             Gemini LLM
```

### Suggested Folder Structure

```text
enterprise-rag/
├── README.md
├── app/
│   ├── main.py
│   ├── api/
│   ├── rag/
│   │   ├── chunking.py
│   │   ├── embeddings.py
│   │   ├── retrieval.py      # hybrid + rerank
│   │   ├── generation.py
│   │   └── evaluation.py
│   ├── documents/
│   │   ├── parser.py
│   │   └── indexer.py
│   └── auth/
├── data/
├── tests/
│   └── eval_dataset.json
└── requirements.txt
```

### Milestones

| Week | Milestone |
|---|---|
| 1 | Basic RAG: upload PDF, chunk, embed, Q&A with citations |
| 2 | Metadata, access filter, chat history query rewrite |
| 3 | Hybrid search + reranking + evaluation set |
| 4 | Contextual chunking, UI polish, logging, feedback, deploy |

### Success Criteria

- Faithfulness > 0.90 on test set
- Correct source cited in > 90% answers
- Response time < 5 seconds
- No document leakage across roles

---

# Final Cheat Sheet

| Concept | One Line |
|---|---|
| LLM | Brain that generates text |
| Assistant | LLM + conversation |
| Agent | LLM + goal + tools + loop |
| ReAct | Think -> Act -> Observe -> Repeat |
| Planning | Break goal into steps |
| HITL | Human approves risky actions |
| Multi-Agent | Team of specialized agents |
| Supervisor | Manager agent delegating to workers |
| Embedding | Text as meaning vector |
| Vector DB | Fast nearest-vector search |
| Chunking | Split docs into searchable pieces |
| RAG | Retrieve relevant chunks, then generate |
| Hybrid Search | Keyword BM25 + Semantic vector |
| Reranking | Re-score top candidates accurately |
| Contextual Retrieval | Add context prefix to chunk before embedding |
| RAG Evaluation | Measure faithfulness, relevancy, precision, recall |

---

# Revision Checklist

- [ ] I can explain LLM vs Assistant vs Agent with example
- [ ] I can draw agent architecture and execution loop
- [ ] I built a tool-using agent with Gemini
- [ ] I can explain ReAct trace step by step
- [ ] I built research agent with planning
- [ ] I can design supervisor + workers for a use case
- [ ] I built multi-agent researcher-writer-reviewer
- [ ] I can explain embeddings and cosine similarity
- [ ] I built basic RAG Document Q&A
- [ ] I know why basic RAG fails in production
- [ ] I can implement hybrid search and reranking conceptually
- [ ] I can evaluate RAG with test set and metrics
- [ ] I have a plan for enterprise retrieval project

---

> **Next Step After Chapter 17:** Connect Agents + RAG together. That is an **Agentic RAG** system: Agent decides when to search documents, which collection to search, reformulates query, checks if retrieved info is enough, and searches again if needed. That is where Phase 4 and Phase 5 meet.

*End of Chapters 13 to 17 Guide*
