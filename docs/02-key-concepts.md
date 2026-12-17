# 2. Key concepts

Five ideas carry the whole system. Each section ends with the place in the code where it appears.

## Embeddings

An embedding is a list of numbers that represents the meaning of a piece of text. An embedding model reads text and returns that list. The model we use, `nomic-embed-text`, returns 768 numbers per text.

Texts with similar meaning get similar numbers. "Puppy" and "dog" land close together. "Invoice" lands far away.

A single number in the list means nothing on its own. The useful information sits in the distance between two lists.

Code: `embed()` in `ollama_client.py`.

## Vectors

A vector is a list of numbers viewed as a point or an arrow in space. Two numbers give you a point on a flat page. 768 numbers give you a point in 768 dimensions, which you cannot picture, but the arithmetic works the same way.

Code: each record in `index.json` has a `vec` field holding one vector.

## Cosine similarity

Cosine similarity measures how closely two vectors point in the same direction. It returns a score:

- `1.0` means the vectors point the same way (very similar meaning)
- `0.0` means they are unrelated
- negative scores mean opposite directions, which text embeddings rarely produce

Here is a worked example with made-up two-number vectors:

| Text | Vector |
|---|---|
| dog | [0.90, 0.10] |
| puppy | [0.85, 0.20] |
| invoice | [0.10, 0.95] |

The formula is `dot(a, b) / (length(a) * length(b))`.

- dog and puppy: `0.785 / (0.906 * 0.873)` = **0.99**
- dog and invoice: `0.185 / (0.906 * 0.955)` = **0.21**

The score for dog and puppy is high, so a search for "dog" would return "puppy" ahead of "invoice".

Code: `cosine()` in `vector_store.py`. It is four lines.

## Chunks

A chunk is one piece of a document. We cut documents into chunks for two reasons.

1. **Precision.** A vector for a whole book blurs hundreds of topics into one average. A vector for one paragraph stays focused, so a search can find the exact passage.
2. **Prompt size.** The prompt has to hold the retrieved text. Three short chunks fit easily. Three whole books do not.

Chunk size is a trade-off. Small chunks match precisely but lose surrounding context. Large chunks keep context but blur topics together. This project uses 200 characters because the sample files are tiny, so each paragraph becomes its own chunk. For real documents, start between 500 and 1000 characters, which is roughly one to three paragraphs of prose.

Code: `chunk()` in `chunking.py`.

## Top-k retrieval

Top-k means "keep the k best matches". After scoring every chunk against the question, we sort by score and keep the first k. This project sets `TOP_K = 3`.

A larger k gives the model more material and raises the chance that the answer is somewhere in it. It also adds noise and uses more of the prompt. A smaller k keeps the prompt tight and risks missing the answer.

Code: `search()` in `vector_store.py`, and `TOP_K` in `rag.py`.

## The prompt

The prompt is where retrieval meets generation. It has three parts:

1. An instruction: answer using only the context, cite the chunk number after each fact, and say "I don't know" if the context lacks the answer.
2. The context: the top-k chunks, each labelled with a number such as `[1]`.
3. The question.

The "only the context" instruction is what keeps the model grounded in your files. Without it, the model mixes in whatever it remembers from training.

The numbers make citations possible. The model writes `[2]` after a fact, and the program looks up which file chunk 2 came from. This lets you verify an answer against the source.

Code: the `prompt` variable in `ask()` in `rag.py`.

## How the pieces fit

    document --chunk--> chunks --embed--> vectors --save--> index.json
                                                                |
    question --embed--> query vector --compare (cosine)---------+
                                |
                       top-k chunks --> prompt --> model --> answer
