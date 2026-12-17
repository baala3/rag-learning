"""Component 3: keep chunks with their vectors, and find the closest ones to a query."""
import json
import math
from pathlib import Path


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def save(path, records):
    Path(path).write_text(json.dumps(records))


def load(path):
    return json.loads(Path(path).read_text())


def search(records, query_vec, k):
    """Return the k best (score, record) pairs. shortcut: compares every record, switch to a vector DB past ~100k chunks."""
    scored = [(cosine(query_vec, r["vec"]), r) for r in records]
    return sorted(scored, key=lambda pair: pair[0], reverse=True)[:k]
