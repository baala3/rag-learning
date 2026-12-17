# 4. Components

Reference for each file: what it does, its public functions, and how to replace it. Every component stays small enough to read in one sitting.

## Component 1: `ollama_client.py`

**Job:** talk to the local Ollama server over HTTP.

| Function | Input | Output |
|---|---|---|
| `embed(texts)` | a list of strings | a list of vectors, one per string, in the same order |
| `generate(prompt)` | one string | the model's answer as a string |

`_post()` is a private helper that sends JSON to Ollama and decodes the JSON reply. It uses `urllib` from the standard library, so nothing needs installing.

**Settings:** `OLLAMA` (server address), `EMBED_MODEL`, `CHAT_MODEL`.

**Ollama endpoints used:**

- `POST /api/embed` with `{"model", "input"}` returns `{"embeddings": [[...], ...]}`
- `POST /api/generate` with `{"model", "prompt", "stream": false}` returns `{"response": "..."}`

**How to swap it:** keep the two function names and signatures, and change what happens inside. To use a hosted API, replace the body of `embed()` and `generate()` with calls to that provider. Nothing else in the project changes. If your data is sensitive, check who may receive it before you send text to a hosted service.

## Component 2: `chunking.py`

**Job:** cut one document into chunks.

| Function | Input | Output |
|---|---|---|
| `chunk(text, max_chars=500)` | a string, a size target | a list of strings |

`rag.py` passes its own `CHUNK_CHARS` (200), so the default of 500 applies only when you call `chunk()` without a size.

**Algorithm:**

1. Split the text on blank lines to get paragraphs.
2. Drop empty paragraphs and trim whitespace.
3. Add paragraphs to the current chunk until the next one would push it past `max_chars`.
4. Close the chunk and start a new one.

**Behaviour to know:**

- A single paragraph longer than `max_chars` stays whole. The limit is a target, not a hard cap.
- The function never splits inside a paragraph, so a chunk always reads as complete text.
- Text without blank lines becomes one chunk, however long.

**How to swap it:** keep the signature and return a list of strings. Better strategies are in [Next steps](06-next-steps.md): overlapping chunks, sentence-based splitting, and heading-aware splitting for Markdown.

## Component 3: `vector_store.py`

**Job:** remember chunks with their vectors, and find the ones closest to a query.

| Function | Input | Output |
|---|---|---|
| `cosine(a, b)` | two vectors | a similarity score, 1 means identical direction |
| `save(path, records)` | a file path, a list of records | nothing, writes JSON |
| `load(path)` | a file path | the list of records |
| `search(records, query_vec, k)` | records, a query vector, a count | the k best `(score, record)` pairs, best first |

A **record** is a dictionary with three keys: `source` (file name), `text` (the chunk), and `vec` (its vector).

**Limits:**

- `search()` compares the query against every record. That takes milliseconds for thousands of chunks and gets slow past a few hundred thousand.
- `save()` rewrites the whole file, and `load()` reads all of it into memory.

**How to swap it:** replace `save`, `load`, and `search` with calls to a vector database such as Chroma, Qdrant, or pgvector. The records and the `(score, record)` return shape can stay the same, so `rag.py` barely changes.

## Component 4: `rag.py`

**Job:** connect the other components and expose two commands.

| Function | What it does |
|---|---|
| `ingest()` | reads `data/*.txt`, chunks, embeds, and saves `index.json` |
| `ask(question)` | retrieves the top chunks, prints them, builds the prompt, and prints the answer |

The bottom of the file reads the command line. `ingest` takes no arguments. `ask` joins every remaining argument into the question, so quotes are optional for simple questions.

**Why the pipeline sits apart from the components:** each component answers one question. Where does text go to become numbers? How do we cut text? How do we search? `rag.py` decides in what order to ask them. When you want a new behaviour, such as printing sources next to the answer, you change `rag.py`. When you want a better search, you change `vector_store.py`.

## The records format

Every record in `index.json` looks like this:

    {
      "source": "go-tips.txt",
      "text": "Goroutines are lightweight threads...",
      "vec": [0.021, -0.013, 0.048, ...]
    }

The file holds a JSON list of these. If you add fields such as `page` or `date`, they pass through `save` and `load` unchanged, and `search` can filter on them once you add that logic.

## What the tests cover

`test_rag.py` covers `chunk()`, `cosine()`, and `search()`. Those three hold the logic. `embed()` and `generate()` need a running Ollama server, and `ingest()` and `ask()` call them, so you check those by hand with the quickstart commands.
