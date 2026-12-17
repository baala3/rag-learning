"""Self-check for the pure logic. Runs without Ollama: python3 test_rag.py"""
from chunking import chunk
from rag import cited_numbers
from vector_store import cosine, search

assert chunk("a\n\nb\n\nc", max_chars=3) == ["a\n\nb", "c"]  # merges until the limit
assert chunk("  \n\n ") == []                                 # blank input gives no chunks
assert abs(cosine([1, 0], [2, 0]) - 1) < 1e-9                  # same direction
assert abs(cosine([1, 0], [0, 1])) < 1e-9                      # unrelated

records = [{"text": "far", "vec": [0, 1]}, {"text": "near", "vec": [1, 0.1]}]
assert [r["text"] for _, r in search(records, [1, 0], k=1)] == ["near"]  # best match first
assert cited_numbers("Shots take 25 seconds [2]. Also [1][2] and [9].", 3) == [1, 2]  # dedupes, drops [9]
assert cited_numbers("I don't know", 3) == []                                          # no citations
print("ok")
