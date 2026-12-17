"""Component 2: cut a document into chunks."""


def chunk(text, max_chars=500):
    """Group paragraphs into chunks of about max_chars so each chunk keeps whole ideas."""
    chunks, current = [], ""
    for para in filter(None, (p.strip() for p in text.split("\n\n"))):
        if current and len(current) + len(para) > max_chars:
            chunks.append(current)
            current = para
        else:
            current = f"{current}\n\n{para}" if current else para
    return chunks + [current] if current else chunks
