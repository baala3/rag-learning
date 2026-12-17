# rag-learning

A small RAG system in Python for learning and local testing. It uses the standard library plus a local Ollama server, so it needs no API key and keeps your text on your machine.

You ask a question. The program finds the passages in your files that match it, hands them to a language model, and prints the model's answer.

## Architecture

The system runs in two phases. `ingest` prepares your documents once. `ask` runs on every question.

    ingest:  data/*.txt --> chunk --> embed --> index.json
    ask:     question --> embed --> find top 3 chunks --> prompt --> LLM --> answer [1] + sources

![Architecture: documents are cut, stamped with numbers, and saved to index.json once; each question pulls the three closest chunks out and sends them to the LLM for an answer](docs/images/architecture.png)

## Quickstart

    brew install ollama
    ollama serve &                  # skip if the Ollama app is already running
    ollama pull nomic-embed-text    # embedding model
    ollama pull llama3.2            # chat model

    python3 rag.py ingest
    python3 rag.py ask "How long does an espresso shot take?"
    python3 rag.py ask "Who won the 2010 World Cup?"    # expect "I don't know"
    python3 test_rag.py                                 # no Ollama needed

## The four components

| File | Job |
|---|---|
| `ollama_client.py` | Calls Ollama to embed text and to generate answers |
| `chunking.py` | Cuts a document into chunks |
| `vector_store.py` | Saves chunks with their vectors and finds the closest ones |
| `rag.py` | Wires the other three into `ingest` and `ask` |

`data/` holds the sample documents. Put your own `.txt` files there.

## Documentation

Read the guides in order, or jump to the one you need.

1. [What is RAG](docs/01-what-is-rag.md): the problem RAG solves and the idea behind it
2. [Key concepts](docs/02-key-concepts.md): embeddings, vectors, similarity, chunks
3. [Project tour](docs/03-project-tour.md): follow one document and one question through the code
4. [Components](docs/04-components.md): reference for each file and how to swap it out
5. [Experiments](docs/05-experiments.md): change one setting at a time and watch the result
6. [Next steps](docs/06-next-steps.md): what production systems add, and when you need it
