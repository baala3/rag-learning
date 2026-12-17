# 5. Experiments

Learning RAG goes fastest when you change one thing and look at the result. Each experiment below lists what to change, what to run, and what to look for. Change one setting at a time and put it back afterward.

Keep the retrieved-chunk lines in view. They tell you more than the final answer does.

## Experiment 1: read the scores

**Run:**

    python3 rag.py ask "How long does an espresso shot take?"
    python3 rag.py ask "What does defer do?"
    python3 rag.py ask "Who won the 2010 World Cup?"

**Look for:** the first two questions should rank a matching chunk first, with a higher score than the chunks about unrelated topics. The third question has no matching chunk, so all three scores sit close together and lower. The model should answer "I don't know".

**What it teaches:** scores show whether retrieval found something real. A low top score is a warning sign, even before you read the answer.

## Experiment 2: ask in different words

**Run:**

    python3 rag.py ask "how long is a coffee extraction?"
    python3 rag.py ask "What keyword makes a function run at the same time as the caller?"

**Look for:** the top chunk still comes from the right file, even though your words differ from the document's words. A keyword search would struggle here.

**What it teaches:** embeddings match meaning, not exact words.

## Experiment 3: change the chunk size

**Change:** in `rag.py`, set `CHUNK_CHARS = 5000`. Run `ingest`, then ask the espresso question.

**Look for:** each file becomes one chunk, so `ingest` reports 2 chunks instead of 6. The retrieved text now holds the whole coffee file, and the unrelated paragraphs about flat whites and cold brew arrive with the answer. Open `index.json` and count the records.

**Then try:** `CHUNK_CHARS = 1`. The chunker never splits inside a paragraph, so this gives one chunk per paragraph, the same 6 chunks as the default for these files. To get smaller pieces than a paragraph, you would need a chunker that splits on sentences (see [Next steps](06-next-steps.md)).

**What it teaches:** chunk size trades precision for context, and the chunker's rules set a floor on how small a chunk can get. Re-run `ingest` after every change, because old chunks stay in `index.json` until you rebuild it.

## Experiment 4: change TOP_K

**Change:** set `TOP_K = 1`, then `TOP_K = 6`. No need to re-ingest.

**Look for:** with `1`, the model sees one chunk and answers from it. With `6`, the model sees every chunk in the sample data, including irrelevant ones. Check whether the answer gets longer or less focused.

**What it teaches:** a larger k raises the chance of including the answer and adds noise.

## Experiment 5: add your own documents

**Do:** copy a few `.txt` files into `data/`. Plain notes, a README, or an article saved as text all work. Run `ingest`, then ask about something only those files contain.

**Look for:** the source name in the retrieved lines changes to your file. Ask a question your files do not cover and check that the model says it does not know.

**What it teaches:** the system works on any text. Quality depends on how your documents are written. Files with clear paragraphs chunk well. Files with one giant block of text do not.

## Experiment 6: break the grounding

**Change:** in the `prompt` in `rag.py`, delete the sentence that tells the model to use only the context. Run:

    python3 rag.py ask "Who won the 2010 World Cup?"

**Look for:** the model now answers from its training memory instead of saying "I don't know".

**What it teaches:** the instruction in the prompt keeps the model tied to your documents. Put the sentence back afterward.

## Experiment 7: swap the chat model

**Change:** run `ollama pull qwen2.5` (or any model you like), then set `CHAT_MODEL = "qwen2.5"` in `ollama_client.py`. No need to re-ingest, because the chat model does not touch the index.

**Look for:** differences in answer style and in how closely the model follows the "only the context" rule.

**What it teaches:** retrieval and generation are separate stages. You can improve either one on its own.

## Experiment 8: change the embedding model

**Change:** run `ollama pull mxbai-embed-large`, then set `EMBED_MODEL = "mxbai-embed-large"`. Before you run `ingest`, try `ask` with the old index.

**Look for:** the old index and new model disagree on vector length, so `ask` produces nonsense scores. After you run `ingest`, results work again.

**What it teaches:** one embedding model must handle both the chunks and the questions. Switching models means rebuilding the index.

## Experiment 9: check the citations

**Run:**

    python3 rag.py ask "How long does an espresso shot take, and what is a flat white?"

**Look for:** the answer carries numbers like `[1]` after its facts, and the Sources section names the files. Compare each number with the retrieved lines above the answer. The cited chunk should hold the fact.

**Then try:** ask the off-topic World Cup question. The model should say "I don't know" and cite nothing, so the program prints that the model cited no sources.

**What it teaches:** a citation is a claim the model makes, and it can be wrong. Checking it against the retrieved chunks takes seconds.

## A habit worth keeping

Write down five questions with known answers from your documents. After each change, run all five and check whether the right chunk ranks first. This is a small version of how production teams evaluate retrieval.
