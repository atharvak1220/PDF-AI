"""Interactive PDF Q&A: extract -> chunk -> embed -> retrieve -> ask Gemini."""

from pathlib import Path

from src.ask_naive import ask_question
from src.chunk import chunk_pages
from src.embed import BM25Index, embed_chunks, search, warm_up
from src.extract import extract_pdf

# How many chunks to retrieve and send to Gemini for each question.
TOP_K = 5

# Weight of the semantic score vs the BM25 keyword score (0..1).
ALPHA = 0.6


def format_context(chunks):
    """Join retrieved chunks into one labeled block for the prompt."""
    return "\n\n".join(
        f"[page {chunk['page_number']}]\n{chunk['text']}"
        for chunk in chunks
    )


def main():
    project_root = Path(__file__).resolve().parent
    pdf_path = project_root / "data" / "Project.pdf"

    # Build the searchable index once at startup.
    try:
        pages = extract_pdf(pdf_path)
        chunks = chunk_pages(pages)
        embeddings = embed_chunks(chunks)  # cached on disk after the first run
        bm25 = BM25Index(chunks)  # keyword index, built once
        warm_up()  # load the model before the prompt

    # OSError covers a missing PDF or an unreadable embedding cache.
    except (OSError, ValueError, RuntimeError) as error:
        print(f"PDF processing error: {error}")
        return

    print(
        f"\nPDF loaded successfully: {len(pages)} page(s), "
        f"{len(chunks)} chunk(s)"
    )
    print("Ask questions about your document.")
    print("Press Ctrl+C or Ctrl+D to exit.\n")

    # Same interactive loop as before; the only difference is that Gemini
    # now receives the top-k relevant chunks instead of the whole PDF.
    while True:
        try:
            question = input("You: ")

            if not question.strip():
                continue

            results = search(
                question, chunks, embeddings, k=TOP_K, bm25=bm25, alpha=ALPHA
            )
            answer = ask_question(
                question,
                format_context([chunk for _, chunk in results]),
            )
            print(f"\nGemini: {answer}\n")

        except (EOFError, KeyboardInterrupt):
            print("\nConversation ended.")
            break

        except (ValueError, RuntimeError) as error:
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()
