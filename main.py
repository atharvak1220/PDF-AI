"""Interactive PDF Q&A: extract -> chunk -> embed -> top-5 search -> answer."""

from pathlib import Path

from src.ask_naive import ask_question
from src.chunk import chunk_pages
from src.embed import embed_chunks, search
from src.extract import extract_pdf

TOP_K = 5


def format_context(chunks):
    """Join retrieved chunks into one labeled context block."""
    return "\n\n".join(
        (
            f"[{chunk['source_file']} | page {chunk['page_number']} | "
            f"{chunk['chunk_id']}]"
            f"\n{chunk['text']}"
        )
        for chunk in chunks
    )


def main():
    project_root = Path(__file__).resolve().parent
    pdf_path = project_root / "data" / "Project.pdf"

    # Extract pages, split into chunks, and embed (cached) once at startup.
    try:
        pages = extract_pdf(pdf_path)
        chunks = chunk_pages(pages)
        embeddings = embed_chunks(chunks)
    except (FileNotFoundError, ValueError, OSError, RuntimeError) as error:
        print(f"PDF processing error: {error}")
        return

    print(
        f"\nPDF loaded successfully: {len(pages)} page(s), "
        f"{len(chunks)} chunk(s)"
    )
    print("Ask questions about your document.")
    print("Press Ctrl+C or Ctrl+D to exit.\n")

    while True:
        try:
            question = input("You: ")

            if not question.strip():
                continue

            # Brute-force search: print the top 5 chunks with their scores.
            results = search(question, chunks, embeddings, k=TOP_K)
            print("\nTop chunks:")
            for rank, (score, chunk) in enumerate(results, start=1):
                snippet = " ".join(chunk["text"].split())[:80]
                print(
                    f"  {rank}. {score:.3f} | {chunk['chunk_id']} | "
                    f"page {chunk['page_number']} | {snippet}..."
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
