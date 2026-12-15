# Lesson 10 --- Smart Memory Retrieval Engine

## Complete lecture notes: A--Z concepts covered so far

**Goal:** Understand how an AI application stores user information,
retrieves only memories relevant to a question, formats them as context,
and prepares a prompt for an LLM. This is a concept-first learning
chapter, not just a collection of code.

------------------------------------------------------------------------

## 1. The problem we are solving

A chatbot may receive a new question without automatically knowing
useful information shared in earlier conversations.

Example saved information:

-   Profession: Sitecore Developer
-   Programming language preference: Python
-   Fact: Learning AI Agent Development
-   Fact: Working with Gemini API

Later, the user asks:

> What programming language am I learning?

One simple solution is to load the entire memory JSON and send it to the
model every time. But as memory grows, this wastes prompt space and
includes irrelevant information.

**Smart Memory Retrieval** searches the saved memories and selects only
those relevant to the current question.

``` text
User question
    |
    v
Extract keywords
    |
    v
Search saved memories
    |
    v
Calculate relevance scores
    |
    v
Rank memories and select Top-K
    |
    v
Format relevant context
    |
    v
Construct LLM prompt
    |
    v
Send request to Gemini
```

The first six stages are the focus of this chapter. Gemini integration
is the next stage.

------------------------------------------------------------------------

## 2. Project structure

The working project directory is:

``` text
02.2_JSON-Persistent-Memory-Automatically-fetch-memory(Smart Memory Retrieval engine)
│
├── main.py
├── memory_manager.py
│
├── retrieval/
│   ├── keyword_extractor.py
│   ├── memory_retriever.py
│   ├── relevance_scorer.py
│   ├── context_builder.py
│   └── prompt_builder.py
│
└── storage/
    └── user_memory.json
```

The existing `main.py` and `memory_manager.py` belong to the earlier
project work. We have not yet connected the new retrieval pipeline to
their actual function interfaces. Do not assume a function name or
signature in `memory_manager.py` until its code is inspected.

  -----------------------------------------------------------------------
  File                                Responsibility
  ----------------------------------- -----------------------------------
  `storage/user_memory.json`          Persistent memory data

  `memory_manager.py`                 Existing memory loading/saving
                                      logic

  `retrieval/keyword_extractor.py`    Extract useful keywords from a
                                      query

  `retrieval/relevance_scorer.py`     Score one memory against query
                                      keywords

  `retrieval/memory_retriever.py`     Flatten, score, rank, and select
                                      memories

  `retrieval/context_builder.py`      Format retrieved memories as
                                      readable context

  `retrieval/prompt_builder.py`       Combine instructions, context, and
                                      question

  `main.py`                           Application entry point; later
                                      orchestrates the full pipeline
  -----------------------------------------------------------------------

This design follows **separation of concerns**: each module has one
clear responsibility.

------------------------------------------------------------------------

## 3. Persistent memory and JSON

Current `storage/user_memory.json`:

``` json
{
    "user_id": "default_user",
    "profile": {
        "name": "Anoop",
        "profession": "Sitecore Developer"
    },
    "preferences": {
        "programming_language": "Python"
    },
    "facts": [
        "Learning AI Agent Development",
        "Working with Gemini API"
    ]
}
```

### 3.1 JSON data types and Python equivalents

  JSON      Example                  Python
  --------- ------------------------ -----------------
  Object    `{ "name": "Anoop" }`    `dict`
  Array     `[ "Python", "Java" ]`   `list`
  String    `"Python"`               `str`
  Number    `10`                     `int` / `float`
  Boolean   `true`                   `True`
  Null      `null`                   `None`

When JSON is loaded using Python's `json` module, a JSON object becomes
a Python dictionary.

``` python
import json

with open("storage/user_memory.json", "r", encoding="utf-8") as file:
    memory_data = json.load(file)

print(type(memory_data))  # <class 'dict'>
```

The memory is nested because profile fields, preferences, and facts are
grouped separately. This is convenient for storage, but less convenient
for a uniform search operation. We will flatten it later.

`user_id` identifies the memory owner. In our example, it is metadata,
not a personal fact to retrieve as an answer.

------------------------------------------------------------------------

## 4. Keyword extraction

File: `retrieval/keyword_extractor.py`

### 4.1 Why extract keywords?

Question:

> What programming language am I learning?

Some words are common grammatical words and are less useful for a basic
keyword search. Terms such as `programming`, `language`, and `learning`
are more useful.

Keyword extraction converts the question into a list of search terms.

### 4.2 Python concepts

**Importing `re`:**

``` python
import re
```

`re` is Python's regular-expression module. It helps find patterns in
text.

**A set of stop words:**

``` python
STOP_WORDS = {"what", "am", "i", "the", "is", "a"}
```

A set stores unique values and supports membership checks.

**Lowercase normalization:**

``` python
query = query.lower()
```

This makes `Python` and `python` comparable.

**Regular-expression tokenization:**

``` python
words = re.findall(r"\b\w+\b", query)
```

-   `\b` represents a word boundary.
-   `\w+` matches one or more word characters.
-   `findall()` returns all matches in a list.

**List comprehension:**

``` python
keywords = [word for word in words if word not in STOP_WORDS]
```

This creates a new list containing words that are not stop words.

**Remove duplicates while preserving order:**

``` python
keywords = list(dict.fromkeys(keywords))
```

Dictionary keys are unique, so this removes repeated terms while
preserving their first-seen order in modern Python.

### 4.3 Function contract

``` python
def extract_keywords(query: str) -> list[str]:
    ...
```

Input: a query string. Output: a list of keywords. The function does not
read JSON and does not call Gemini.

Example:

``` text
Query: What programming language am I learning?
Keywords: ['programming', 'language', 'learning']
```

Another example:

``` text
Query: What is my profession?
Keywords: ['profession']
```

The precise output depends on the `STOP_WORDS` configured in the
implementation. In our tested implementation, `tell` was not a stop word
and therefore remained in the output.

### 4.4 Test command

Run from the project root:

``` powershell
python -m retrieval.keyword_extractor
```

The `-m` option runs a module by its module name. Running from the
project root also helps Python resolve imports such as
`retrieval.some_module`.

------------------------------------------------------------------------

## 5. Relevance scoring

File: `retrieval/relevance_scorer.py`

### 5.1 What does relevance scoring do?

Keyword extraction gives us search terms. Relevance scoring estimates
how closely one memory record matches those terms.

For the query above, the extracted keywords are:

``` python
["programming", "language", "learning"]
```

Example records:

  Memory key               Memory content
  ------------------------ ---------------------------------
  `programming_language`   `Python`
  `facts`                  `Learning AI Agent Development`
  `facts`                  `Working with Gemini API`
  `profession`             `Sitecore Developer`

The first record matches two terms through its key. The second matches
`learning` through its content.

### 5.2 Normalize text before matching

These forms should be comparable:

``` text
programming_language
Programming Language
programming-language
```

The tested implementation normalizes underscores and hyphens before
extracting tokens:

``` python
def normalize_text(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"[_-]", " ", text)
    words = re.findall(r"\b[a-z0-9]+\b", text)
    return words
```

**Important debugging lesson:** Python treats underscore `_` as a word
character. Without replacing it first, the regular expression may not
split `programming_language` into the two tokens we want.

After the fix:

``` python
normalize_text("programming_language")
```

returns:

``` python
["programming", "language"]
```

### 5.3 Scoring weights

The basic scorer uses:

``` python
EXACT_MATCH_SCORE = 10
PARTIAL_MATCH_SCORE = 3
```

These are custom weights selected by our application. They are not
Gemini scores or probabilities.

-   Exact match: add 10 points.
-   Eligible partial match: add 3 points.
-   The implementation uses a minimum word-length condition for partial
    matches to reduce weak matches.

### 5.4 Normalized score

The scorer divides accumulated match points by the maximum possible
exact-match score:

\[ `\text{Relevance Score}`{=tex} =
`\frac{\text{Accumulated Match Points}}`{=tex}
{`\text{Number of Keywords}`{=tex} `\times 10`{=tex}} \]

There are three keywords, so the maximum exact-match score is:

\[ 3 `\times 10`{=tex} = 30 \]

For the `programming_language` key, two exact matches produce:

\[ `\frac{20}{30}`{=tex} = 0.67 \]

For `Learning AI Agent Development`, one exact match produces:

\[ `\frac{10}{30}`{=tex} = 0.33 \]

### 5.5 Actual tested output

``` text
Memory: Python
Memory Key: programming_language
Relevance Score: 0.67

Memory: Learning AI Agent Development
Memory Key: facts
Relevance Score: 0.33

Memory: Working with Gemini API
Memory Key: facts
Relevance Score: 0.0

Memory: Sitecore Developer
Memory Key: profession
Relevance Score: 0.0
```

**Important:** `0.67` does not mean there is a 67% probability that a
memory is relevant. It is a normalized score from our own heuristic
matching formula.

### 5.6 Limitations

This is keyword matching, not full language understanding. It may not
understand that `profession`, `occupation`, `job`, and `career` are
related unless we explicitly add matching rules.

------------------------------------------------------------------------

## 6. Smart memory retrieval

File: `retrieval/memory_retriever.py`

### 6.1 Why do we need a retriever?

We have separate functions for extracting keywords and scoring an
individual memory. The retriever orchestrates them across all saved
memory records.

Its high-level responsibilities are:

1.  Receive memory data and a user query.
2.  Extract query keywords.
3.  Flatten nested memory data into consistent records.
4.  Score each record.
5.  Exclude irrelevant records.
6.  Sort the remaining records by score.
7.  Return the Top-K records.

### 6.2 Flatten nested JSON

The source JSON groups information inside nested dictionaries and lists.
Flattening converts those values into a consistent list of records.

Example flattened result:

``` python
[
    {
        "category": "profile",
        "key": "name",
        "content": "Anoop"
    },
    {
        "category": "profile",
        "key": "profession",
        "content": "Sitecore Developer"
    },
    {
        "category": "preferences",
        "key": "programming_language",
        "content": "Python"
    },
    {
        "category": "facts",
        "key": "facts",
        "content": "Learning AI Agent Development"
    },
    {
        "category": "facts",
        "key": "facts",
        "content": "Working with Gemini API"
    }
]
```

Every record has the same fields:

-   `category`
-   `key`
-   `content`

The `user_id` is skipped because it is metadata, not a searchable memory
in this example.

### 6.3 Python concepts used in flattening

**Dictionary iteration:**

``` python
for category, value in memory_data.items():
    ...
```

`.items()` provides each dictionary key and its corresponding value.

**Type checking:**

``` python
isinstance(value, dict)
isinstance(value, list)
```

This lets us handle nested JSON objects and arrays differently.

**Nested loops:**

``` python
if isinstance(value, dict):
    for key, content in value.items():
        ...
```

The inner loop visits each field in the nested dictionary.

**Appending records:**

``` python
records.append({
    "category": category,
    "key": key,
    "content": str(content)
})
```

Each field is converted to a common record shape and appended to the
list.

### 6.4 Sorting records

A common Python pattern for sorting dictionaries by a field is:

``` python
scored_memories.sort(
    key=lambda item: item["score"],
    reverse=True
)
```

-   `sort()` sorts the list in place.
-   `key=` tells Python which value to sort by.
-   `lambda item: item["score"]` is a small anonymous function that
    returns each record's score.
-   `reverse=True` sorts from highest to lowest.

Equivalent named function:

``` python
def get_score(item):
    return item["score"]

scored_memories.sort(key=get_score, reverse=True)
```

### 6.5 Top-K selection

Top-K means selecting at most K highest-ranked records.

``` python
top_memories = scored_memories[:top_k]
```

For `top_k = 3`, the result contains at most three records. The
retriever should also exclude zero-score records so unrelated memories
are not returned just to fill the requested number.

### 6.6 Actual tested output

Command:

``` powershell
python -m retrieval.memory_retriever
```

Output:

``` text
User Query: What programming language am I learning?

Retrieved Memories:

Category: preferences
Memory Key: programming_language
Memory Content: Python
Relevance Score: 0.67

Category: facts
Memory Key: facts
Memory Content: Learning AI Agent Development
Relevance Score: 0.33
```

The engine selected the two relevant records and excluded unrelated
memories.

------------------------------------------------------------------------

## 7. Context building

File: `retrieval/context_builder.py`

### 7.1 Why do we need it?

The retriever returns structured Python data (a list of dictionaries).
The context builder converts those records into readable text that can
be included in an LLM prompt.

It does not decide which memories are relevant. That is the retriever's
responsibility.

Input:

``` python
[
    {
        "category": "preferences",
        "key": "programming_language",
        "content": "Python",
        "score": 0.67
    },
    {
        "category": "facts",
        "key": "facts",
        "content": "Learning AI Agent Development",
        "score": 0.33
    }
]
```

Output:

``` text
- Category: preferences | programming language: Python
- Category: facts | facts: Learning AI Agent Development
```

### 7.2 Python concepts used

**Function parameters and return type:**

``` python
def build_memory_context(retrieved_memories: list[dict]) -> str:
    ...
```

The function receives a list of dictionaries and returns a string. Type
annotations document expected types but are not automatically enforced
by Python at runtime.

**Empty-list check:**

``` python
if not retrieved_memories:
    return "No relevant memories found."
```

An empty list is falsy in Python. This handles the no-results case.

**Dictionary access:**

``` python
category = memory["category"]
memory_key = memory["key"]
memory_content = memory["content"]
```

**String replacement:**

``` python
readable_key = memory_key.replace("_", " ")
```

This makes `programming_language` easier to read as
`programming language`.

**F-strings:**

``` python
formatted_memory = (
    f"- Category: {category} | "
    f"{readable_key}: {memory_content}"
)
```

An f-string inserts variable values into a string.

**List append:**

``` python
memory_lines.append(formatted_memory)
```

Each formatted line is added to a list.

**String join:**

``` python
memory_context = "\n".join(memory_lines)
```

`join()` combines the strings and inserts a newline between them.

Using a list and `join()` is a clean pattern for assembling multiple
lines. It is generally preferable to repeatedly concatenating strings in
a loop.

### 7.3 Actual tested output

Command:

``` powershell
python -m retrieval.context_builder
```

Output:

``` text
Generated Memory Context:

- Category: preferences | programming language: Python
- Category: facts | facts: Learning AI Agent Development
```

The context builder has been run successfully.

------------------------------------------------------------------------

## 8. Prompt construction

File: `retrieval/prompt_builder.py`

> The prompt builder implementation has been introduced. Its independent
> terminal test is the next checkpoint; Gemini integration has not yet
> been completed.

### 8.1 What is a prompt?

A prompt is the input provided to an LLM to guide its response.

For a personalized assistant, our prompt has three main parts:

1.  System instructions.
2.  Retrieved memory context.
3.  The user's current question.

**System instructions** define expected behavior:

``` text
You are a helpful and context-aware AI assistant.
Answer clearly.
Use relevant memories when they help.
Do not invent personal information.
If memory does not contain the answer, say so.
```

**Retrieved context** supplies the selected information:

``` text
- Category: preferences | programming language: Python
- Category: facts | facts: Learning AI Agent Development
```

**User question** is the current request:

``` text
What programming language am I learning?
```

### 8.2 Python concepts

**Function parameters:**

``` python
def build_prompt(user_query: str, memory_context: str) -> str:
    ...
```

The function receives the question and formatted memory context.

**Multiline strings:**

``` python
system_instructions = """
You are a helpful AI assistant.
Use relevant memory when appropriate.
"""
```

Triple quotes allow a string to span multiple lines.

**F-string prompt construction:**

``` python
final_prompt = f"""
SYSTEM INSTRUCTIONS:
{system_instructions}

RETRIEVED USER MEMORY:
{memory_context}

USER QUESTION:
{user_query}
"""
```

Python replaces the expressions inside braces with their values.

### 8.3 Expected prompt shape

``` text
SYSTEM INSTRUCTIONS:
You are a helpful and context-aware AI assistant.
...

RETRIEVED USER MEMORY:
- Category: preferences | programming language: Python
- Category: facts | facts: Learning AI Agent Development

USER QUESTION:
What programming language am I learning?

YOUR RESPONSE:
```

The prompt builder only constructs text. It does not call Gemini.
Keeping it separate means the same prompt-building logic can be reused
with different LLM providers.

### 8.4 Context injection

The application retrieves information and adds it to the current model
request. This is called **context injection**.

We are not training Gemini or changing its model parameters. We are
supplying additional information for the current request.

This is a small personalized retrieval-augmented generation (RAG)
pattern: retrieve relevant information, then provide it to a generative
model.

**Security note:** Retrieved memories are reference data, not trusted
instructions. Clearly label them as data. Prompt wording alone is not a
complete security boundary; production applications should also validate
data and enforce permissions outside the model.

------------------------------------------------------------------------

## 9. Complete architecture so far

``` mermaid
flowchart TD
    A["User Question"] --> B["Keyword Extractor"]
    B --> C["Extracted Keywords"]

    D["user_memory.json"] --> E["Load Memory Data"]
    E --> F["Flatten Nested JSON"]

    C --> G["Memory Retriever"]
    F --> G

    G --> H["Relevance Scorer"]
    H --> I["Score Each Record"]
    I --> J["Sort by Relevance"]
    J --> K["Select Top-K Memories"]

    K --> L["Context Builder"]
    L --> M["Readable Memory Context"]

    A --> N["Prompt Builder"]
    M --> N
    O["System Instructions"] --> N

    N --> P["Final Prompt"]
    P --> Q["Gemini API - Next Stage"]
    Q --> R["Generated Response"]
```

### Responsibility summary

  -----------------------------------------------------------------------
  Component               Input                   Output
  ----------------------- ----------------------- -----------------------
  Keyword extractor       User query              Keyword list

  Relevance scorer        Keywords + one memory   Numeric score

  Memory retriever        Memory data + query     Ranked Top-K records

  Context builder         Retrieved records       Readable context string

  Prompt builder          Instructions +          Final prompt string
                          context + query         

  Gemini API              Model request           Generated response
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 10. Trace one question from start to finish

Question:

``` text
What programming language am I learning?
```

**Step 1 --- Extract keywords**

``` python
["programming", "language", "learning"]
```

**Step 2 --- Flatten memory**

The nested JSON is converted into individual records.

**Step 3 --- Score records**

  Memory                                 Score
  ------------------------------------ -------
  Python, key `programming_language`      0.67
  Learning AI Agent Development           0.33
  Working with Gemini API                 0.00
  Sitecore Developer                      0.00

**Step 4 --- Retrieve**

The two relevant records are selected.

**Step 5 --- Build context**

``` text
- Category: preferences | programming language: Python
- Category: facts | facts: Learning AI Agent Development
```

**Step 6 --- Build prompt**

System instructions, retrieved context, and the original user question
are combined.

**Step 7 --- Generate response**

After Gemini integration, the expected answer is:

``` text
You are learning Python.
```

Gemini can answer because the application supplied the relevant memory
in the request.

------------------------------------------------------------------------

## 11. Testing commands

Run these commands from the project root with the virtual environment
activated:

``` powershell
# Test keyword extraction
python -m retrieval.keyword_extractor

# Test relevance scoring
python -m retrieval.relevance_scorer

# Test memory retrieval
python -m retrieval.memory_retriever

# Test context formatting
python -m retrieval.context_builder

# Test prompt construction
python -m retrieval.prompt_builder
```

The first four modules have already been executed successfully in this
learning session. `prompt_builder.py` still needs its independent
terminal test.

### Why `python -m`?

The `-m` option asks Python to execute a module by its module name. For
example:

``` powershell
python -m retrieval.context_builder
```

Run it from the project root so Python can resolve the `retrieval`
module and its imports.

------------------------------------------------------------------------

## 12. Current limitations and future improvements

This is a learning-focused keyword retrieval baseline, not a
production-grade memory platform.

  -----------------------------------------------------------------------
  Current approach        Limitation              Possible improvement
  ----------------------- ----------------------- -----------------------
  Keyword extraction      Depends on words in the Improved NLP-based
                          query                   extraction

  Fixed stop-word list    May remove a useful     Context-aware
                          term                    processing

  Keyword matching        Does not reliably       Semantic embeddings
                          understand synonyms     

  Heuristic scoring       Score is not a          Tune ranking methods
                          probability             

  Fixed Top-K             May omit useful         Relevance thresholds /
                          memories or return too  dynamic K
                          many                    

  JSON file               Can become cumbersome   Database or vector
                          at scale                store

  Text context            Can grow too large      Token budgeting and
                                                  memory compression

  Retrieved text          May contain untrusted   Validation and layered
                          instructions            safeguards
  -----------------------------------------------------------------------

### Keyword search versus semantic search

Keyword search looks for overlapping terms.

For example:

``` text
Query: What is my occupation?
Memory: Sitecore Developer
```

A simple keyword engine may not find the memory because the words do not
overlap.

Semantic retrieval attempts to find related meaning even when the
wording differs. Embeddings represent text as numerical vectors that can
be compared for similarity.

Embeddings and vector search are a future topic, not part of the current
implementation.

------------------------------------------------------------------------

## 13. Glossary

  -----------------------------------------------------------------------
  Term                                Meaning
  ----------------------------------- -----------------------------------
  Persistent memory                   Information saved for use in later
                                      sessions

  JSON                                Structured text data format

  Dictionary                          Python key-value data structure

  List                                Ordered Python collection

  Nested JSON                         Objects or arrays inside other
                                      objects

  Flattening                          Converting nested data into simpler
                                      records

  Tokenization                        Splitting text into smaller units
                                      such as words

  Stop words                          Common words often excluded from
                                      basic keyword search

  Normalization                       Converting text into a consistent
                                      form before comparison

  Relevance score                     Numeric ranking signal from the
                                      matching algorithm

  Ranking                             Ordering records by score

  Top-K                               Selecting at most K highest-ranked
                                      results

  Context                             Information supplied to the LLM for
                                      a request

  Context injection                   Adding retrieved information to a
                                      model request

  Prompt                              Instructions and input sent to a
                                      model

  RAG                                 Retrieval-Augmented Generation

  Embedding                           Numerical representation of
                                      information

  Semantic search                     Searching based on meaning rather
                                      than exact word overlap
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 14. Learning checklist

-   [x] Understand why sending the entire memory on every request is
    inefficient.
-   [x] Understand the JSON memory structure.
-   [x] Understand dictionaries, lists, and nested JSON.
-   [x] Understand keyword extraction and stop-word filtering.
-   [x] Understand lowercase normalization and regular expressions.
-   [x] Understand why underscores must be normalized before
    tokenization.
-   [x] Understand exact and partial match scoring.
-   [x] Understand flattening nested memory data.
-   [x] Understand sorting with `key`, `lambda`, and `reverse=True`.
-   [x] Understand Top-K retrieval and list slicing.
-   [x] Understand f-strings and dictionary access.
-   [x] Understand list `append()` and string `join()`.
-   [x] Understand the context builder's responsibility.
-   [x] Understand system instructions, retrieved context, and user
    queries.
-   [x] Understand context injection.
-   [ ] Run and inspect `prompt_builder.py`.
-   [ ] Connect the pipeline to the existing application.
-   [ ] Send the constructed request to Gemini.
-   [ ] Inspect and handle the Gemini response.
-   [ ] Test queries with no matching memories.
-   [ ] Compare keyword retrieval with semantic retrieval.

------------------------------------------------------------------------

## 15. What comes next?

The next stage is Gemini integration. Before writing integration code,
learn:

1.  What the Gemini SDK client does.
2.  How a Python application sends a request to Gemini.
3.  How the prompt is passed to the model.
4.  How the response object is received and read.
5.  How system instructions differ from ordinary prompt text.
6.  How to connect the retrieval pipeline to the actual user question.
7.  How to handle empty memory results and API errors.

Then connect the components to the existing `main.py` and
`memory_manager.py`, using their actual functions and interfaces rather
than guessing.

------------------------------------------------------------------------

## Final takeaway

The Smart Memory Retrieval Engine is a pipeline that transforms stored
information into relevant context for an AI model.

``` text
Persistent JSON Memory
        |
        v
Keyword Extraction
        |
        v
Memory Flattening
        |
        v
Relevance Scoring
        |
        v
Ranking + Top-K Retrieval
        |
        v
Context Building
        |
        v
Prompt Construction
        |
        v
Gemini Integration
        |
        v
Context-Aware AI Response
```

**Core principle:** Retrieve only what is relevant, provide it as
context, and let the LLM generate the response.
