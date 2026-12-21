"""Split extracted PDF pages into overlapping token chunks."""

import tiktoken

ENCODER = tiktoken.get_encoding("cl100k_base")
CHUNK_TOKENS = 500
OVERLAP_PERCENT = 12


def chunk_pages(pages):
    """Split pages into ~500-token chunks with 12% overlap."""
    chunks = []
    for page in pages:
        tokens = ENCODER.encode(page["text"])
        start = 0
        index = 1
        while start < len(tokens):
            end = min(start + CHUNK_TOKENS, len(tokens))
            chunks.append(
                {
                    "text": ENCODER.decode(tokens[start:end]),
                    "source_file": page["source_file"],
                    "page_number": page["page_number"],
                    "chunk_id": (
                        f"{page['source_file']}:p{page['page_number']}:c{index}"
                    ),
                }
            )
            if end >= len(tokens):
                break
            start = end - int((end - start) * OVERLAP_PERCENT / 100)
            index += 1
    return chunks
