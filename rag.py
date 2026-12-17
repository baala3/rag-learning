"""Component 4: the pipeline that wires the other three together.

    python3 rag.py ingest          embed data/*.txt into index.json
    python3 rag.py ask "question"  answer from the most similar chunks
"""
import re
import sys
from pathlib import Path
from textwrap import indent, shorten

import vector_store
from chunking import chunk
from ollama_client import embed, generate

DATA_DIR = Path("data")
INDEX = "index.json"
CHUNK_CHARS = 200  # small on purpose: the sample files are tiny; real documents work better at 500 to 1000
TOP_K = 3


def ingest():
    records = []
    for file in sorted(DATA_DIR.glob("*.txt")):
        texts = chunk(file.read_text(), CHUNK_CHARS)
        records += [{"source": file.name, "text": t, "vec": v} for t, v in zip(texts, embed(texts))]
    vector_store.save(INDEX, records)
    print(f"saved {len(records)} chunks to {INDEX}")


def cited_numbers(answer, max_n):
    """Chunk numbers the answer cites, like [2], sorted, ignoring numbers that match no chunk."""
    return sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer) if 1 <= int(n) <= max_n})


def ask(question):
    hits = vector_store.search(vector_store.load(INDEX), embed([question])[0], TOP_K)

    # Bad answers usually come from bad retrieval, so print what was retrieved.
    print(f"\nQuestion: {question}\n\nRetrieved")
    for i, (score, r) in enumerate(hits, 1):
        print(f"  [{i}] {score:.3f}  {r['source']:<14} {shorten(r['text'], 50, placeholder='...')}")

    context = "\n\n".join(f"[{i}] {r['text']}" for i, (_, r) in enumerate(hits, 1))
    prompt = (
        "Answer using ONLY the context below. "
        "After each fact, cite the chunk number it came from, like [1]. "
        'If the context lacks the answer, say "I don\'t know".\n\n'
        f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
    )
    answer = generate(prompt).strip()
    print("\nAnswer\n" + indent(answer, "  "))

    # shortcut: trusts the model to cite correctly, a small model sometimes skips or misnumbers
    cited = cited_numbers(answer, len(hits))
    lines = [f"  [{n}] {hits[n - 1][1]['source']}" for n in cited] or ["  the model cited none"]
    print("\nSources\n" + "\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "ingest":
        ingest()
    elif len(sys.argv) >= 3 and sys.argv[1] == "ask":
        ask(" ".join(sys.argv[2:]))
    else:
        sys.exit(__doc__)
