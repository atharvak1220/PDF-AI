"""Split extracted PDF pages into overlapping token chunks.

Chunking keeps each Gemini prompt small: instead of sending the whole PDF,
main.py retrieves only the most relevant chunks for a question.
"""

import tiktoken

# cl100k_base is a widely used tokenizer. Sizing chunks in tokens (not
# characters) keeps them within model prompt limits.
ENCODER = tiktoken.get_encoding("cl100k_base")

# Roughly 500 tokens fits several chunks comfortably in one prompt.
CHUNK_TOKENS = 500

# Repeat this percentage of each chunk in the next one, so a sentence cut
# at a chunk boundary still appears in full in a neighbouring chunk.
OVERLAP_PERCENT = 12
OVERLAP_TOKENS = int(CHUNK_TOKENS * OVERLAP_PERCENT / 100)


def chunk_pages(pages):
    """Split page records from extract_pdf() into ~500-token chunks.

    Each chunk keeps its source metadata plus a stable chunk_id such as
    "Project.pdf:p2:c1" (file, page, chunk number). The chunk_id is used
    by the embedding cache to detect when chunks have changed.
    """
    chunks = []

    for page in pages:
        tokens = ENCODER.encode(page["text"])
        start = 0
        chunk_index = 1

        while start < len(tokens):
            end = min(start + CHUNK_TOKENS, len(tokens))

            chunks.append(
                {
                    "text": ENCODER.decode(tokens[start:end]),
                    "source_file": page["source_file"],
                    "page_number": page["page_number"],
                    "chunk_id": (
                        f"{page['source_file']}:p{page['page_number']}:c{chunk_index}"
                    ),
                }
            )

            if end >= len(tokens):
                break

            # Step back by the overlap so the next chunk repeats some text.
            start = end - OVERLAP_TOKENS
            chunk_index += 1

    return chunks
