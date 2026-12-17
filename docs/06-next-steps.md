# 6. Next steps

This project covers the core loop. Production systems add several layers on top. Each section below names one layer, the problem it solves, and the signal that tells you to add it. Skip any layer your questions do not need.

## 1. Chunk overlap

**Problem:** a fact that straddles two chunks gets cut in half. Neither half matches a question well.

**Fix:** repeat the last sentence or two of each chunk at the start of the next one. A common setting is 10 to 20 percent overlap.

**Add it when:** answers fail on facts that sit at paragraph boundaries.

**Where:** `chunking.py`.

## 2. Smarter chunking

**Problem:** splitting on blank lines suits plain prose. It handles code, tables, and long unbroken text poorly.

**Options:**

- Split on sentences and group them.
- Split Markdown on headings, and keep the heading text with each chunk so the chunk knows its topic.
- Split code on functions or classes.

**Add it when:** your documents are not plain paragraphs.

**Where:** `chunking.py`.

## 3. Metadata and filters

**Problem:** you want answers from one folder, one author, or one date range.

**Fix:** store extra fields on each record (`page`, `date`, `author`) and filter the records before scoring.

**Add it when:** your corpus mixes sources that should not mix in one answer.

**Where:** `rag.py` writes the fields, and `vector_store.py` filters on them.

## 4. Citations (done)

This project already numbers the chunks, asks the model to cite them, and prints the source file for each cited number. See step 7 in the [project tour](03-project-tour.md).

**Limit to know:** the program trusts the model's citations. A small model can cite the wrong number or skip citing.

**Upgrade when it matters:** print the cited chunk's text next to each source, so a reader can check the claim in one glance. Or add a check that every sentence in the answer carries a citation.

**Where:** `ask()` in `rag.py`.

## 5. Reranking

**Problem:** vector search is fast and rough. The best chunk sometimes lands at rank 4 of 10.

**Fix:** fetch a wider set, say the top 20, then score each against the question with a cross-encoder reranker, a model built to judge relevance pairs. Keep the top 3 from that second ranking.

**Add it when:** the right chunk appears in the retrieved list but not in the top few.

**Where:** a new function between `search()` and the prompt.

## 6. Hybrid search

**Problem:** embeddings sometimes miss exact terms, such as product codes, error numbers, or names.

**Fix:** run a keyword search (BM25) alongside the vector search and merge the two ranked lists.

**Add it when:** users search for identifiers and exact phrases.

**Where:** `vector_store.py`.

## 7. A real vector database

**Problem:** loading the whole index into memory and scoring every record stops scaling past a few hundred thousand chunks. Rebuilding everything for one edited file also gets tedious.

**Fix:** use Chroma, Qdrant, Weaviate, or pgvector. They store vectors on disk, search with approximate indexes that skip most records, and let you add, update, and delete single records.

**Add it when:** `ask` feels slow, or `ingest` takes too long for small edits.

**Where:** `vector_store.py`. Keep the same four function names.

## 8. Incremental ingest

**Problem:** `ingest` re-embeds every file every time.

**Fix:** record a hash of each file. On the next run, re-embed only files whose hash changed and remove records for deleted files.

**Add it when:** your corpus is large enough that a full rebuild annoys you.

**Where:** `rag.py` and `vector_store.py`.

## 9. Evaluation

**Problem:** you cannot tell whether a change improved the system.

**Fix:** collect 20 to 50 questions with known answers and the file that holds each one. After each change, measure how often the right file appears in the top k. That number is called recall at k.

**Add it when:** you start tuning settings. Without a measurement, you tune by feel.

**Where:** a new script that calls `embed()` and `search()` for each question.

## 10. Conversation memory

**Problem:** a follow-up like "and how long for cold brew?" has no meaning without the previous turn, so the search finds nothing useful.

**Fix:** before searching, ask the model to rewrite the follow-up as a standalone question using the chat history.

**Add it when:** you build a chat interface instead of a command line.

**Where:** a step at the start of `ask()`.

## A sensible order

1. Evaluation, so you can measure the rest.
2. Chunk overlap and better chunking.
3. Reranking or hybrid search, whichever your failures point to.
4. A vector database, once size demands it.

## Further reading

- The two articles you started with: [Building Production RAG Systems](https://dev.to/gautamvhavle/building-production-rag-systems-from-zero-to-hero-2f1i) and [Make your own RAG](https://huggingface.co/blog/ngxson/make-your-own-rag).
- The [Ollama documentation](https://github.com/ollama/ollama/blob/main/docs/api.md) for the API this project calls.
