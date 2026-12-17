"""Component 1: talk to the local Ollama server. Two jobs: embed text, generate text."""
import json
from urllib.request import Request, urlopen

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.2"


def _post(path, **body):
    req = Request(OLLAMA + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urlopen(req) as resp:
        return json.load(resp)


def embed(texts):
    """Turn a list of texts into a list of vectors, one per text."""
    return _post("/api/embed", model=EMBED_MODEL, input=texts)["embeddings"]


def generate(prompt):
    """Ask the chat model to answer a prompt."""
    return _post("/api/generate", model=CHAT_MODEL, prompt=prompt, stream=False)["response"]
