# 3. Project tour

This chapter follows one document through `ingest` and one question through `ask`. Open the files next to this page and match each step to the code.

## File map

    rag-learning/
    ├── rag.py              pipeline and command line (component 4)
    ├── ollama_client.py    embed() and generate() (component 1)
    ├── chunking.py         chunk() (component 2)
    ├── vector_store.py     cosine(), save(), load(), search() (component 3)
    ├── test_rag.py         self-check for chunking and search
    ├── data/               your documents (.txt files)
    ├── index.json          created by ingest: chunks plus vectors
    └── docs/               these guides

## Dependencies between files

    rag.py ──> chunking.py
       │
       ├────> vector_store.py
       │
       └────> ollama_client.py

`rag.py` imports the other three. None of them import each other, so you can read, test, or replace each one alone.

## Following `ingest`

Run `python3 rag.py ingest`. The `ingest()` function in `rag.py` does this for every `.txt` file in `data/`:

**Step 1: read the file.** `file.read_text()` returns the file's text as one string.

**Step 2: cut it into chunks.** `chunk(text, 200)` splits on blank lines, then merges neighbouring paragraphs until a chunk would pass 200 characters. The three paragraphs in `data/coffee.txt` run 135, 169, and 118 characters. No two fit within 200 together, so you get three chunks, one per paragraph. The six paragraphs across both sample files give six chunks.

**Step 3: embed the chunks.** `embed(texts)` sends the whole list to Ollama in one request and gets one vector back per chunk. Sending a batch is faster than one request per chunk.

**Step 4: build records.** Each chunk becomes a dictionary:

    {"source": "coffee.txt", "text": "Espresso is made by...", "vec": [0.012, -0.034, ...]}

**Step 5: save.** After the loop, `vector_store.save()` writes all records to `index.json`, and the program prints how many it saved.

Open `index.json` after running `ingest`. You will see the text next to a long list of numbers.

## Following `ask`

Run `python3 rag.py ask "How long does an espresso shot take?"`. The `ask()` function does this:

**Step 1: load the index.** `vector_store.load("index.json")` reads every record into memory.

**Step 2: embed the question.** `embed([question])` returns a list holding one vector. The `[0]` takes that vector out. The same embedding model that processed the chunks must process the question, because vectors from different models do not compare.

**Step 3: search.** `vector_store.search(records, query_vec, 3)` scores every record with `cosine()`, sorts from best to worst, and returns the top three as `(score, record)` pairs.

**Step 4: print the evidence.** The loop prints a "Retrieved" section that numbers the hits `[1]`, `[2]`, `[3]`, with each score, source file, and a preview of about 50 characters cut at a word boundary. Read this section before you read the answer. If these lines point at the wrong text, the answer will be wrong too.

**Step 5: build the prompt.** The three chunk texts join with blank lines into `context`, each one labelled with its number. The prompt wraps the context and the question in the grounding instruction, and asks the model to cite the chunk number after each fact.

**Step 6: generate.** `generate(prompt)` sends the prompt to the chat model and returns its text. The program strips whitespace and prints it.

**Step 7: print the sources.** The full output has four labelled sections:

    Question: How long does an espresso shot take?

    Retrieved
      [1] 0.826  coffee.txt     Espresso is made by forcing hot water at about...
      [2] 0.574  coffee.txt     Cold brew is steeped in room temperature water...
      [3] 0.512  coffee.txt     A flat white is an espresso drink with steamed...

    Answer
      25 to 30 seconds [1].

The sources step works like this. `cited_numbers()` scans the answer for numbers in square brackets, such as `[2]`. It drops duplicates and any number that matches no chunk. The program then prints the source file for each cited number:

    Sources
      [1] coffee.txt

If the model cites nothing, the Sources section says "the model cited none". Small local models sometimes skip citations or misnumber them, so compare the citation against the retrieved lines in step 4 when an answer matters.

## The configuration

Four constants at the top of `rag.py` control behaviour:

| Constant | Default | Effect |
|---|---|---|
| `DATA_DIR` | `data` | Folder scanned for `.txt` files |
| `INDEX` | `index.json` | File where vectors are saved |
| `CHUNK_CHARS` | `200` | Target chunk size in characters. Small for the tiny sample files; use 500 to 1000 for real documents |
| `TOP_K` | `3` | Chunks handed to the model |

Two more live in `ollama_client.py`: `EMBED_MODEL` and `CHAT_MODEL`. If you change `EMBED_MODEL`, run `ingest` again, because old vectors no longer match the new model.

## Run the tests

    python3 test_rag.py

The test checks four things without touching Ollama: chunks merge up to the size limit, blank input yields no chunks, cosine similarity gives 1 for the same direction and 0 for unrelated vectors, and search returns the closest record first. It prints `ok` when everything passes.
