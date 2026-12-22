"""Split extracted PDF pages into overlapping token chunks."""

import tiktoken

# cl100k_base is the tokenizer used to count tokens.
ENCODER = tiktoken.get_encoding("cl100k_base")
CHUNK_TOKENS = 500  # about 400-500 tokens per chunk
OVERLAP_PERCENT = 12  # overlap between chunks (target range: 10-15%)
OVERLAP_TOKENS = int(CHUNK_TOKENS * OVERLAP_PERCENT / 100)


def chunk_pages(pages):
    """Split pages into ~500-token chunks with 12% overlap.

    Each chunk keeps metadata: source file, page number, and chunk ID.
    """
    chunks = []

    for page in pages:
        tokens = ENCODER.encode(page["text"])
        start = 0
        chunk_number = 1

        while start < len(tokens):
            end = min(start + CHUNK_TOKENS, len(tokens))

            chunks.append(
                {
                    "text": ENCODER.decode(tokens[start:end]),
                    "source_file": page["source_file"],
                    "page_number": page["page_number"],
                    "chunk_id": (
                        f"{page['source_file']}:p{page['page_number']}:c{chunk_number}"
                    ),
                }
            )

            # We reached the end of the page.
            if end >= len(tokens):
                break

            # Move forward but repeat the overlap so context is not cut.
            start = end - OVERLAP_TOKENS
            chunk_number += 1

    return chunks
