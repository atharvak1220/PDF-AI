"""Generate docs/PROJECT_GUIDE.pdf - a beginner-friendly guide to PDF-AI.

Run from the project root:
    .venv/bin/python docs/generate_guide.py

Requires fpdf2 (see requirements-dev.txt). This script is only for creating
the documentation PDF; the application itself never imports it.
"""

from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos
from fpdf.fonts import FontFace

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = Path(__file__).resolve().parent / "PROJECT_GUIDE.pdf"

MARGIN = 18
CONTENT_W = 210 - 2 * MARGIN  # A4 width in mm

INK = (33, 37, 41)
MUTED = (110, 117, 125)
ACCENT = (37, 99, 235)
CODE_BG = (244, 246, 248)
NOTE_BG = (239, 246, 255)
NOTE_INK = (30, 64, 120)
HEAD_BG = (226, 232, 240)

_REPLACEMENTS = {
    "\u2019": "'",
    "\u2018": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2013": "-",
    "\u2014": "-",
    "\u2192": "->",
    "\u2022": "-",
    "\u00d7": "x",
    "\u2713": "ok",
}


def ascii_safe(text):
    """Keep the text inside Latin-1 so the built-in PDF fonts can render it."""
    for old, new in _REPLACEMENTS.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1")


def source(relative_path):
    """Read a project file so code listings always match the real code."""
    return (ROOT / relative_path).read_text(encoding="utf-8").strip("\n")


class Guide(FPDF):
    def __init__(self):
        super().__init__(format="A4")
        self.set_auto_page_break(True, margin=18)
        self.set_margins(MARGIN, 18, MARGIN)
        self.set_title("PDF-AI - A Beginner's Guide to the Code")
        self.set_author("PDF-AI project")

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*MUTED)
        self.cell(
            0,
            8,
            "PDF-AI - A Beginner's Guide to the Code",
            align="R",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        self.set_text_color(*INK)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")
        self.set_text_color(*INK)


# --------------------------------------------------------------------------
# Layout helpers
# --------------------------------------------------------------------------

def h1(pdf, text):
    pdf.set_x(pdf.l_margin)
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 17)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(0, 9, ascii_safe(text))
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(0.6)
    pdf.line(
        pdf.l_margin, pdf.get_y() + 0.5,
        pdf.w - pdf.r_margin, pdf.get_y() + 0.5,
    )
    pdf.set_line_width(0.2)
    pdf.set_draw_color(200, 200, 200)
    pdf.ln(4)
    pdf.set_text_color(*INK)


def h2(pdf, text):
    pdf.set_x(pdf.l_margin)
    if pdf.get_y() > 250:
        pdf.add_page()
    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(*INK)
    pdf.multi_cell(0, 7, ascii_safe(text))
    pdf.ln(1.5)


def h3(pdf, text):
    pdf.set_x(pdf.l_margin)
    if pdf.get_y() > 255:
        pdf.add_page()
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(55, 65, 81)
    pdf.multi_cell(0, 6, ascii_safe(text))
    pdf.ln(1)
    pdf.set_text_color(*INK)


def para(pdf, text):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 9.8)
    pdf.set_text_color(*INK)
    pdf.multi_cell(0, 5.3, ascii_safe(text))
    pdf.ln(2.2)


def bullets(pdf, items, numbered=False):
    pdf.set_font("Helvetica", "", 9.8)
    pdf.set_text_color(*INK)
    for number, item in enumerate(items, start=1):
        marker = f"{number}." if numbered else "-"
        pdf.set_x(pdf.l_margin + 2)
        pdf.cell(6, 5.3, marker)
        pdf.multi_cell(CONTENT_W - 8, 5.3, ascii_safe(item))
        pdf.ln(0.8)
    pdf.set_x(pdf.l_margin)
    pdf.ln(1.6)


def note(pdf, text):
    pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(*NOTE_BG)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*NOTE_INK)
    pdf.multi_cell(CONTENT_W, 5, ascii_safe(f"Note: {text}"), fill=True)
    pdf.set_text_color(*INK)
    pdf.ln(2.5)


def code_block(pdf, code, caption=None, size=7.8, line_h=4.1):
    pdf.set_x(pdf.l_margin)
    if caption:
        pdf.set_font("Helvetica", "I", 8.2)
        pdf.set_text_color(*MUTED)
        pdf.multi_cell(0, 4.6, ascii_safe(caption))
        pdf.set_text_color(*INK)
        pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(*CODE_BG)
    pdf.set_font("Courier", "", size)
    pdf.multi_cell(CONTENT_W, line_h, ascii_safe(code.strip("\n")), fill=True)
    pdf.ln(2.5)


def table(pdf, headers, rows, widths):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 8.6)
    with pdf.table(
        col_widths=widths,
        text_align="LEFT",
        line_height=4.2,
        padding=0.8,
        headings_style=FontFace(emphasis="BOLD", fill_color=HEAD_BG),
    ) as tbl:
        row = tbl.row()
        for head in headers:
            row.cell(ascii_safe(head))
        for cells in rows:
            row = tbl.row()
            for cell in cells:
                row.cell(ascii_safe(cell))
    pdf.set_x(pdf.l_margin)
    pdf.ln(3)


def table_2col(pdf, headers, rows, widths=(48, 126)):
    table(pdf, headers, rows, widths)


def flow_box(pdf, title, subtitle):
    if pdf.get_y() > 245:
        pdf.add_page()
    x = (pdf.w - 130) / 2
    y = pdf.get_y()
    pdf.set_fill_color(239, 246, 255)
    pdf.set_draw_color(96, 165, 250)
    pdf.rect(x, y, 130, 15, style="DF")
    pdf.set_xy(x, y + 1.2)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(*INK)
    pdf.cell(130, 6, ascii_safe(title), align="C")
    pdf.set_xy(x, y + 7.2)
    pdf.set_font("Helvetica", "", 7.2)
    pdf.set_text_color(*MUTED)
    pdf.cell(130, 6, ascii_safe(subtitle), align="C")
    pdf.set_text_color(*INK)
    pdf.set_y(y + 16)


def arrow(pdf):
    x = pdf.w / 2
    y = pdf.get_y()
    pdf.set_draw_color(96, 165, 250)
    pdf.set_line_width(0.5)
    pdf.line(x, y, x, y + 3.5)
    pdf.line(x, y + 3.5, x - 1.4, y + 2.1)
    pdf.line(x, y + 3.5, x + 1.4, y + 2.1)
    pdf.set_line_width(0.2)
    pdf.set_y(y + 5)


# --------------------------------------------------------------------------
# Cover and contents
# --------------------------------------------------------------------------

def cover(pdf):
    pdf.add_page()
    pdf.set_y(62)
    pdf.set_font("Helvetica", "B", 30)
    pdf.set_text_color(*ACCENT)
    pdf.cell(0, 14, "PDF-AI", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "B", 17)
    pdf.set_text_color(*INK)
    pdf.cell(
        0, 10, "A Beginner's Guide to the Code",
        align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(
        0, 6,
        ascii_safe(
            "How a question travels from a PDF to a grounded answer:\n"
            "every Python file, every connection, and the logic behind it."
        ),
        align="C",
    )
    pdf.ln(18)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(*INK)
    pdf.cell(
        0, 6, "Built with", align="C",
        new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*MUTED)
    pdf.cell(
        0, 6,
        "pypdf  -  tiktoken  -  sentence-transformers  -  NumPy  -  Google Gemini",
        align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(
        0, 5, "Day 2 edition - December 2026", align="C",
        new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )


def toc(pdf):
    pdf.add_page()
    h1(pdf, "Contents")
    bullets(pdf, [
        "1. What This App Does",
        "2. The Big Picture",
        "3. Files at a Glance and How They Connect",
        "4. Setup and Running",
        "5. Concepts for Beginners",
        "6. Code Walkthrough: Every Python File",
        "7. One Question, End to End",
        "8. Tuning and Troubleshooting",
        "9. Glossary",
        "10. Day 2 Checklist",
    ])
    para(
        pdf,
        "Read chapters 1-4 first, then chapters 5-6 in order. Chapter 7 ties "
        "everything together with a real example. This PDF is generated by "
        "docs/generate_guide.py and all code listings are read from the real "
        "files when it is built, so the guide always matches the code.",
    )
    note(
        pdf,
        "This guide describes the Day 2 version of the project: extract, "
        "chunk, embed, brute-force top-5 retrieval, and a grounded Gemini "
        "answer. There is no vector database or BM25 keyword search yet.",
    )


# --------------------------------------------------------------------------
# Chapters 1-5
# --------------------------------------------------------------------------

def chapter_what(pdf):
    pdf.add_page()
    h1(pdf, "1. What This App Does")
    para(
        pdf,
        "PDF-AI is a small 'chat with your documents' application. You give "
        "it a PDF (data/Project.pdf by default). You type questions in the "
        "terminal. The app finds the parts of the PDF that are relevant to "
        "your question and asks Google's Gemini model to answer using only "
        "those parts, with page references.",
    )
    para(
        pdf,
        "The pattern is called RAG: Retrieval-Augmented Generation. Retrieve "
        "the relevant text first, then let the language model generate the "
        "answer from it. Retrieval is the 'find the right pages' half; "
        "generation is the 'write the answer' half.",
    )
    note(
        pdf,
        "Think of an open-book exam. You would not hand the model the entire "
        "book - too long, expensive, and full of distractions. Instead the "
        "app acts like a research assistant: it finds the few pages that "
        "matter and hands those to the model together with the question.",
    )
    h2(pdf, "Why not send the whole PDF?")
    bullets(pdf, [
        "Prompt limits: every model accepts only a limited number of tokens.",
        "Cost and speed: larger prompts cost more and take longer to answer.",
        "Focus: models answer better when the context is short and relevant "
        "instead of long and noisy.",
    ])
    h2(pdf, "What happens today (Day 2)")
    bullets(pdf, [
        "extract.py reads each page of the PDF and keeps the page number.",
        "chunk.py splits pages into ~500-token chunks with 12% overlap. "
        "Project.pdf has 9 short pages, so this produces 9 chunks.",
        "embed.py turns chunks and questions into 384-number vectors and "
        "caches the chunk vectors in data/embeddings.npz.",
        "Brute-force search computes cosine similarity between the question "
        "vector and every chunk vector, then keeps the top 5 chunks.",
        "ask_naive.py sends those 5 excerpts to Gemini and prints the answer.",
    ])
    h2(pdf, "What you can expect")
    bullets(pdf, [
        "Answers that stay grounded in the document and mention page numbers.",
        "A clear 'the document does not contain this' answer when the "
        "excerpts do not cover the question.",
        "Fast repeated runs: embeddings are cached after the first run.",
    ])


def chapter_big_picture(pdf):
    pdf.add_page()
    h1(pdf, "2. The Big Picture")
    para(
        pdf,
        "The app has two phases. Startup happens once when you launch "
        "main.py; the question loop repeats for every question you type.",
    )

    h2(pdf, "Startup (once)")
    flow_box(pdf, "1. Extract   src/extract.py",
              "pypdf reads data/Project.pdf page by page, keeping page numbers")
    arrow(pdf)
    flow_box(pdf, "2. Chunk   src/chunk.py",
              "tiktoken splits each page into ~500-token chunks with 12% overlap")
    arrow(pdf)
    flow_box(pdf, "3. Embed and cache   src/embed.py",
              "sentence-transformers turns every chunk into 384 numbers; "
              "saves data/embeddings.npz")

    h2(pdf, "Every question")
    flow_box(pdf, "4. Embed the question   src/embed.py",
              "the same model turns your question into one 384-number vector")
    arrow(pdf)
    flow_box(pdf, "5. Brute-force search   src/embed.py",
              "cosine similarity against every chunk; keep the top 5 scores")
    arrow(pdf)
    flow_box(pdf, "6. Build the prompt   main.py + src/ask_naive.py",
              "label each excerpt with file, page, and chunk ID")
    arrow(pdf)
    flow_box(pdf, "7. Answer   src/ask_naive.py",
              "Gemini answers using only the excerpts and cites page numbers")

    para(
        pdf,
        "Each step lives in its own file for one reason: small files are "
        "easier to understand, test, and change. main.py is the conductor; "
        "it calls the other modules and passes plain Python dictionaries "
        "between them.",
    )


def chapter_files(pdf):
    pdf.add_page()
    h1(pdf, "3. Files at a Glance and How They Connect")
    para(
        pdf,
        "Every file has one clear job. Keeping them separate makes the "
        "pipeline easy to follow.",
    )
    table_2col(pdf, ("File", "Responsibility"), [
        ("main.py",
         "Entry point: runs extract -> chunk -> embed once, then the "
         "question loop and format_context()"),
        ("src/extract.py",
         "Reads the PDF with pypdf; returns text + page number per page"),
        ("src/chunk.py",
         "Splits each page into ~500-token chunks with 12% overlap and "
         "metadata (source file, page number, chunk ID)"),
        ("src/embed.py",
         "Loads all-MiniLM-L6-v2, embeds and caches chunks, computes cosine "
         "similarity manually, and runs brute-force top-k search"),
        ("src/ask_naive.py",
         "Builds the grounded prompt, calls Gemini, returns the answer text"),
        ("tests/test_extract.py",
         "Empty placeholder for pytest tests (from the Day 1 setup)"),
        ("cosine_similarity.ipynb",
         "Day 2 notebook: manual cosine similarity check + 5-question "
         "retrieval test with hit rate"),
        ("docs/generate_guide.py",
         "Generates this PDF with fpdf2; not used by the app at runtime"),
        ("docs/PROJECT_GUIDE.pdf",
         "This beginner guide"),
        ("requirements.txt",
         "Packages needed to run the app"),
        ("requirements-dev.txt",
         "Developer-only tools: fpdf2, used to generate this guide"),
        (".env.example",
         "Template showing GEMINI_API_KEY=; copy it to .env"),
        (".env",
         "Your real API key; ignored by Git, never committed"),
        ("data/",
         "Sample PDFs: Project.pdf and Tax.pdf. Also stores embeddings.npz "
         "(generated cache, ignored by Git)"),
    ])

    h2(pdf, "How they connect")
    code_block(pdf, """
                       main.py
              /           |           \\            \\
     src/extract.py  src/chunk.py  src/embed.py  src/ask_naive.py
                                                     |
                                         Gemini API (key in .env)

 main.py imports one function or constant from each file:
   from src.extract import extract_pdf
   from src.chunk import chunk_pages
   from src.embed import embed_chunks, search
   from src.ask_naive import ask_question
""".strip(), "Import map: only main.py talks to all four modules")

    para(
        pdf,
        "The four helper modules do not import each other. That is the whole "
        "architecture: extract.py knows about PDFs, chunk.py knows about "
        "tokens, embed.py knows about vectors and search, and ask_naive.py "
        "knows about Gemini. main.py wires them together.",
    )

    pdf.add_page()
    h2(pdf, "What is passed between files")
    table_2col(pdf, ("Function", "What it returns"), [
        ("extract_pdf(pdf_path)",
         "list of page dicts, one per non-empty page: text, source_file, "
         "page_number"),
        ("chunk_pages(pages)",
         "list of chunk dicts: same keys plus chunk_id, e.g. "
         "Project.pdf:p1:c1"),
        ("embed_chunks(chunks)",
         "NumPy array of shape (number of chunks, 384), dtype float32; "
         "also saved to data/embeddings.npz"),
        ("search(question, chunks, embeddings, k=5)",
         "list of (score, chunk) pairs sorted best-first, length 5"),
        ("format_context(chunks)",
         "one string; each chunk labelled with source file, page number, "
         "and chunk ID"),
        ("ask_question(question, context_text)",
         "Gemini's answer as a string"),
    ])

    note(
        pdf,
        "Only plain Python data moves between files: lists, dictionaries, "
        "tuples, strings, and NumPy arrays. There is no hidden global state "
        "except the loaded embedding model and the API key.",
    )


def chapter_setup(pdf):
    pdf.add_page()
    h1(pdf, "4. Setup and Running")
    h2(pdf, "One-time setup")
    code_block(pdf, """
cd PDF-AI
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
# open .env in an editor and set:  GEMINI_API_KEY=your-key-here
""".strip())
    para(
        pdf,
        "Get an API key from Google AI Studio (aistudio.google.com). The key "
        "lives only in .env, which .gitignore excludes, so it never reaches "
        "Git. The .env.example file is safe to commit because it has no key.",
    )
    h2(pdf, "Run the app")
    code_block(pdf, ".venv/bin/python main.py")
    para(
        pdf,
        "Run it from the project root so Python can find the src package and "
        "the data folder. On the first run the embedding model "
        "(all-MiniLM-L6-v2, about 90 MB) downloads once to "
        "~/.cache/huggingface, and the chunk embeddings are computed and "
        "saved to data/embeddings.npz. Later runs reuse both.",
    )
    h2(pdf, "A session looks like this")
    code_block(pdf, """
$ .venv/bin/python main.py

PDF loaded successfully: 9 page(s), 9 chunk(s)
Ask questions about your document.
Press Ctrl+C or Ctrl+D to exit.

You: What temperature should the judge prompt use?

Top chunks:
  1. 0.394 | Project.pdf:p7:c1 | page 7 | 2. Write eval/judge.py : a judge prompt ...
  2. 0.114 | Project.pdf:p6:c1 | page 6 | 1. Write 50 questions in eval/questions.jsonl ...
  3. 0.111 | Project.pdf:p4:c1 | page 4 | 2. Define a Pydantic model Answer with fields...
  4. 0.092 | Project.pdf:p9:c1 | page 9 | 1. Add a Results section to your README ...
  5. 0.014 | Project.pdf:p8:c1 | page 8 | 1. Add BM25 keyword search with rank_bm25 ...

Gemini: The judge prompt should use temperature 0 (page 7).
""".strip())
    note(
        pdf,
        "The score and page lines above are real output from this machine "
        "(snippets shortened to fit the page). The Gemini line is "
        "illustrative: a live answer requires your own GEMINI_API_KEY and "
        "its wording will vary.",
    )
    para(pdf, "Exit with Ctrl+C or Ctrl+D.")

    h2(pdf, "Rebuild this guide")
    code_block(pdf, """
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python docs/generate_guide.py
# writes docs/PROJECT_GUIDE.pdf
""".strip())
    para(
        pdf,
        "requirements-dev.txt only contains fpdf2, the library used to draw "
        "this PDF. Regenerate the guide whenever you change the code so the "
        "listings stay accurate.",
    )


def chapter_concepts(pdf):
    pdf.add_page()
    h1(pdf, "5. Concepts for Beginners")

    h2(pdf, "Token and tokenizer")
    para(
        pdf,
        "A token is a small piece of text - roughly 3 to 4 characters of "
        "English. Language models read and write tokens, not letters. A "
        "tokenizer is the tool that splits text into token IDs. "
        "src/chunk.py uses tiktoken's cl100k_base tokenizer, which is the "
        "same style of tokenizer used by modern chat models.",
    )

    h2(pdf, "Chunks and overlap")
    para(
        pdf,
        "Embedding a whole page mixes all of its topics into one vector. "
        "Splitting pages into smaller chunks gives sharper matches. "
        "chunk.py uses CHUNK_TOKENS = 500 and OVERLAP_PERCENT = 12, which "
        "means 60 tokens of overlap between neighboring chunks.",
    )
    code_block(pdf, """
A page with 1000 tokens:
  chunk 1: tokens   0 .. 500
  chunk 2: tokens 440 .. 940   (starts 60 tokens before chunk 1 ends)
  chunk 3: tokens 880 .. 1000  (reaches the end of the page)
""".strip())
    para(
        pdf,
        "The overlap protects a sentence that sits across a boundary: it "
        "appears whole in at least one chunk. Each chunk keeps metadata: "
        "source_file, page_number, and chunk_id. Because every page of "
        "Project.pdf is shorter than 500 tokens, the current run creates "
        "9 chunks: one per page, with IDs like Project.pdf:p1:c1.",
    )

    h2(pdf, "Embeddings and vectors")
    para(
        pdf,
        "An embedding is a fixed-length list of numbers (a vector) that "
        "represents the meaning of a piece of text. This project uses the "
        "sentence-transformers model all-MiniLM-L6-v2, which runs locally "
        "and turns any text into 384 numbers (dimension = 384). Texts with "
        "similar meaning get vectors pointing in similar directions. The "
        "model is not a database and stores no answers; it only produces "
        "these number patterns.",
    )

    h2(pdf, "Cosine similarity in plain math")
    para(
        pdf,
        "To compare a question with a chunk, the app measures the angle "
        "between their vectors. src/embed.py computes this manually with "
        "NumPy - no library cosine function:",
    )
    code_block(pdf, """
dot(a, b)    = a[0]*b[0] + a[1]*b[1] + ... + a[383]*b[383]
norm(a)      = sqrt(a[0]^2 + a[1]^2 + ... + a[383]^2)
cosine(a, b) = dot(a, b) / (norm(a) * norm(b))
""".strip())
    bullets(pdf, [
        "Cosine close to 1 means the vectors point the same way (very "
        "related). Close to 0 means unrelated; negative means opposite.",
        "Cosine ignores vector length. It only cares about direction, so a "
        "short question can match a long paragraph.",
        "Dot product alone is the same sum without dividing by lengths; it "
        "grows when vectors get longer, so it is not comparable across "
        "texts of different lengths.",
        "Euclidean distance is the straight-line distance between vector "
        "tips. For unit-length vectors, squared distance = 2 - 2*cosine, "
        "so smaller distance means higher similarity.",
    ])
    para(
        pdf,
        "In the notebook, related sentence pairs scored 0.461 to 0.654 "
        "while the best unrelated score was between 0.063 and 0.219. "
        "That confirms similar sentences score higher than unrelated ones.",
    )

    h2(pdf, "Brute-force search and top-k")
    para(
        pdf,
        "Brute force means comparing the question against every single "
        "chunk. search() embeds the question, calls cosine_similarity() in "
        "a loop over all chunk vectors, sorts the scores from high to low, "
        "and returns the top k = 5 (score, chunk) pairs. For 9 chunks this "
        "is instant. For millions of chunks this loop would be far too "
        "slow, which is why Day 3 introduces a vector database with "
        "approximate nearest-neighbor search.",
    )
    table_2col(pdf, ("Term", "Meaning"), [
        ("Top-k",
         "The k best results of a search, here the 5 highest-scoring chunks"),
        ("Brute-force / exact search",
         "Score every item and sort; guaranteed exact but O(N) per question"),
        ("Approximate search",
         "Scan an index (e.g. HNSW in Chroma) for near-best matches much "
         "faster; may occasionally miss the exact best"),
    ])

    h2(pdf, "Caching embeddings")
    para(
        pdf,
        "Embedding is the slow part. embed_chunks() saves the vectors to "
        "data/embeddings.npz, a NumPy zip file containing embeddings, "
        "chunk_ids, and model name. On the next run it loads the file and "
        "reuses the vectors if the model name and the ordered chunk_ids "
        "both match. A cache hit takes about 1 millisecond; computing from "
        "scratch takes about 5.6 seconds.",
    )
    note(
        pdf,
        "The cache checks the model name and chunk IDs, not the chunk text. "
        "If you edit the PDF without changing page/chunk IDs, delete "
        "data/embeddings.npz to force a fresh embedding. The file is "
        "gitignored because it is generated data.",
    )

    h2(pdf, "Grounding: making the model use the excerpts")
    para(
        pdf,
        "Before calling Gemini, main.py's format_context() labels every "
        "chunk with its source file, page number, and chunk ID. "
        "ask_naive.py puts those excerpts inside a prompt with strict "
        "rules: answer only from the excerpts, say clearly if the answer "
        "is not present, and mention the page number. This is what keeps "
        "the model grounded instead of inventing an answer from memory.",
    )

    h2(pdf, "API key, .env, and python-dotenv")
    para(
        pdf,
        "Gemini is a remote service, so requests need a secret API key. "
        "The key is stored in a local .env file and loaded by "
        "python-dotenv. ask_naive.py checks that GEMINI_API_KEY exists "
        "before making a request. Never paste the key into code or commit "
        ".env to Git.",
    )

    h2(pdf, "Metadata: the page and chunk dictionaries")
    table_2col(pdf, ("Key", "Example value and meaning"), [
        ("text",
         "'Weeks 1 and 2: Day-by-Day Build Plan ...' - extracted text"),
        ("source_file", "'Project.pdf' - file name of the PDF"),
        ("page_number", "1 - 1-based page number from the PDF"),
        ("chunk_id",
         "'Project.pdf:p1:c1' - unique ID: file, page p, chunk c"),
    ], widths=(36, 138))


# --------------------------------------------------------------------------
# Chapter 6: code walkthrough
# --------------------------------------------------------------------------

def chapter_code(pdf):
    pdf.add_page()
    h1(pdf, "6. Code Walkthrough: Every Python File")
    para(
        pdf,
        "This chapter explains each Python file in the order you should "
        "read it: main.py first (it shows the whole flow), then the four "
        "helper modules it imports, then the supporting files (tests "
        "placeholder, notebook, and this guide's generator). The code "
        "blocks below are read straight from the files at build time.",
    )

    # ---- main.py ----
    h2(pdf, "6.1 main.py - the orchestrator")
    para(
        pdf,
        "main.py is the only file that knows about all the others. It has "
        "no retrieval or AI logic of its own; it just coordinates the steps.",
    )
    bullets(pdf, [
        "Imports: Path (file paths), ask_question (Gemini), chunk_pages, "
        "embed_chunks and search, and extract_pdf. The import block at the "
        "top shows the whole architecture.",
        "TOP_K = 5: how many chunks are retrieved and sent to Gemini. "
        "Change this one constant to retrieve more or fewer excerpts.",
        "format_context(chunks): turns a list of chunk dictionaries into one "
        "text block. Each excerpt gets a label "
        "'[Project.pdf | page 7 | Project.pdf:p7:c1]' so Gemini can cite "
        "the page. Excerpts are separated by blank lines.",
        "main() startup: finds data/Project.pdf relative to the script, then "
        "calls extract_pdf -> chunk_pages -> embed_chunks inside one "
        "try/except. Any file or model error prints 'PDF processing error' "
        "and exits cleanly.",
        "Question loop: input('You: '), ignore blank lines, call search() "
        "with k=TOP_K, print rank, score, chunk ID, page, and an 80-char "
        "snippet for the top 5, build context with format_context(), call "
        "ask_question(), and print 'Gemini: ...'.",
        "Shutdown and errors: Ctrl+C or Ctrl+D prints 'Conversation ended.' "
        "and breaks the loop. ValueError/RuntimeError from search or Gemini "
        "prints 'Error: ...' and keeps the loop running.",
        "if __name__ == '__main__': main() means main() runs only when the "
        "file is executed directly, not when it is imported.",
    ])
    code_block(pdf, source("main.py"), "Full source: main.py",
               size=7.0, line_h=3.45)

    # ---- extract.py ----
    pdf.add_page()
    h2(pdf, "6.2 src/extract.py - turn a PDF into pages")
    para(
        pdf,
        "This file is the only one that touches pypdf. It reads a PDF and "
        "returns a list of dictionaries, one for each page that has text.",
    )
    bullets(pdf, [
        "extract_pdf(pdf_path) converts the argument to a Path and checks "
        "that the file exists; otherwise it raises FileNotFoundError.",
        "PdfReader(pdf_path) opens the PDF. enumerate(reader.pages, start=1) "
        "gives each page a human-friendly 1-based page number.",
        "page.extract_text() returns the text layer. Scanned/image-only "
        "pages may return empty or whitespace, so they are skipped.",
        "Each record is a dictionary: text (stripped), source_file "
        "(pdf_path.name), page_number.",
        "If no page has text, it raises ValueError. Otherwise it returns the "
        "list used by chunk_pages().",
    ])
    code_block(pdf, """
[
  {"text": "Weeks 1 and 2: Day-by-Day Build Plan ...",
   "source_file": "Project.pdf",
   "page_number": 1},
  ...
]
""".strip(), "Example output: one dictionary per page")
    code_block(pdf, source("src/extract.py"), "Full source: src/extract.py",
               size=7.0, line_h=3.45)

    # ---- chunk.py ----
    pdf.add_page()
    h2(pdf, "6.3 src/chunk.py - split pages into overlapping chunks")
    para(
        pdf,
        "Chunking makes retrieval sharper and adds IDs so answers can point "
        "back to a specific piece of a specific page.",
    )
    bullets(pdf, [
        "ENCODER = tiktoken.get_encoding('cl100k_base') is the tokenizer. "
        "CHUNK_TOKENS = 500 and OVERLAP_PERCENT = 12 define the window; "
        "OVERLAP_TOKENS = int(500 * 12 / 100) = 60.",
        "chunk_pages(pages) loops over each page dictionary from extract.py "
        "and encodes page['text'] into a list of token IDs.",
        "The while loop decodes tokens[start:end] back into text and appends "
        "a chunk dict. chunk_id is built as "
        "f\"{source_file}:p{page_number}:c{chunk_number}\".",
        "If end >= len(tokens), the end of the page is reached, so break. "
        "Otherwise start moves to end - 60, repeating 60 tokens in the next "
        "chunk, and chunk_number increases.",
        "Pages shorter than 500 tokens produce exactly one chunk; this is "
        "why Project.pdf (9 short pages) gives 9 chunks. The overlap only "
        "matters on longer pages.",
        "Metadata is copied from the page dict, so every chunk still knows "
        "its source file and page number.",
    ])
    code_block(pdf, source("src/chunk.py"), "Full source: src/chunk.py",
               size=7.0, line_h=3.45)

    # ---- embed.py ----
    pdf.add_page()
    h2(pdf, "6.4 src/embed.py - embeddings, cache, cosine, search")
    para(
        pdf,
        "This is the core retrieval module. It has five parts: model loading, "
        "chunk embedding with cache, single-text embedding, manual cosine "
        "similarity, and brute-force top-k search.",
    )
    h3(pdf, "Model loading and constants")
    bullets(pdf, [
        "MODEL_NAME = 'all-MiniLM-L6-v2' is the sentence-transformers model; "
        "CACHE_PATH points to data/embeddings.npz.",
        "_model = None stores one loaded model per Python process. "
        "_get_model() loads SentenceTransformer(MODEL_NAME) the first time "
        "and reuses it afterwards, raising RuntimeError if loading fails.",
    ])
    h3(pdf, "embed_chunks(chunks, cache_path)")
    bullets(pdf, [
        "Rejects an empty chunk list. Collects chunk_ids in order and loads "
        "the .npz file if it exists.",
        "A cache is valid only if data['model'] equals MODEL_NAME and "
        "data['chunk_ids'] equals the current ordered chunk_ids. Row i of "
        "the embeddings belongs to chunk i, so order matters.",
        "On a cache hit it returns the stored (N, 384) float32 array. On a "
        "miss it encodes all chunk texts, converts to float32, creates the "
        "data/ folder if needed, saves embeddings + chunk_ids + model with "
        "np.savez(), and returns the array.",
    ])
    h3(pdf, "embed_text(text), cosine_similarity(a, b), search(...)")
    bullets(pdf, [
        "embed_text(text) validates non-empty input and encodes one string "
        "(a question) into a 384-number vector using the same model.",
        "cosine_similarity(a, b) is written by hand in NumPy: "
        "np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)), returning "
        "0.0 if either vector has zero length. No library cosine function.",
        "search(question, chunks, embeddings, k=5) validates inputs, embeds "
        "the question, scores every chunk with cosine_similarity() (brute "
        "force), sorts scores with np.argsort(scores)[::-1], takes the first "
        "k, and returns [(score, chunk), ...].",
    ])
    code_block(pdf, source("src/embed.py"), "Full source: src/embed.py",
               size=7.0, line_h=3.45)

    # ---- ask_naive.py ----
    pdf.add_page()
    h2(pdf, "6.5 src/ask_naive.py - call Gemini with the excerpts")
    para(
        pdf,
        "This is the generation half of RAG. It takes the user's question "
        "and the retrieved text, builds a careful prompt, calls the Gemini "
        "HTTP API, and returns the answer text.",
    )
    bullets(pdf, [
        "The module calls load_dotenv() at import time, which reads .env "
        "into environment variables. GEMINI_URL is the endpoint for the "
        "configured model (gemini-3.5-flash-lite). API_KEY reads "
        "GEMINI_API_KEY once when the module is imported (restart the app "
        "after editing .env).",
        "ask_question(user_prompt, context_text) rejects an empty question, "
        "empty context, or missing API key before any network call.",
        "The prompt is a multi-line f-string with explicit rules: use only "
        "the excerpts, say clearly if the answer is not in them, and "
        "mention the page number from the excerpt label. Then it inserts "
        "the user's question and the context block.",
        "requests.post() sends JSON {'contents': [{'parts': [{'text': "
        "prompt}]}]} with the key in the x-goog-api-key header and a "
        "(10, 60) second timeout.",
        "response.raise_for_status() turns HTTP errors into exceptions; "
        "network failures are wrapped in RuntimeError('Gemini request "
        "failed: ...').",
        "The answer text is read from "
        "result['candidates'][0]['content']['parts'][0]['text']. Missing or "
        "unexpected shapes raise RuntimeError('Unexpected Gemini response: "
        "...'), keeping the rest of the app safe.",
        "The name 'naive' reflects that this is the simple Day 2 version: no "
        "structured output, citations, or retries yet.",
    ])
    code_block(pdf, source("src/ask_naive.py"),
               "Full source: src/ask_naive.py", size=7.0, line_h=3.45)

    # ---- tests, notebook, generator ----
    h2(pdf, "6.6 tests/test_extract.py - test placeholder")
    para(
        pdf,
        "This file exists from the Day 1 project skeleton but is currently "
        "empty (0 lines). pytest finds files named test_*.py and runs "
        "functions named test_*. A future test could check that "
        "extract_pdf('data/Project.pdf') returns a non-empty list of page "
        "dictionaries. pytest is not listed in requirements.txt, so install "
        "it separately when you write tests:",
    )
    code_block(pdf, """
.venv/bin/pip install pytest
.venv/bin/python -m pytest
""".strip())

    h2(pdf, "6.7 cosine_similarity.ipynb - Day 2 notebook")
    para(
        pdf,
        "A Jupyter notebook with 8 cells (3 markdown, 5 code). Open it with "
        "any Jupyter environment or read the saved outputs. Part 1 embeds "
        "10 sentences, builds a 10x10 similarity matrix with the manual "
        "cosine function, and asserts that each related pair scores higher "
        "than every unrelated sentence. Part 2 imports the real project "
        "modules, runs the 9-chunk pipeline on data/Project.pdf, and asks "
        "5 hand-written questions. The notebook records every top-5 result "
        "and the hit rate:",
    )
    table(pdf, ("Question", "Gold page", "Rank", "Hit?"), [
        ("What is the goal of the project?", "1", "3", "Top-5 hit"),
        ("How many tokens should each chunk be, and how much overlap?",
         "2", "not in top 5", "Miss"),
        ("What are the Pydantic Answer fields on Day 4?", "4", "1",
         "Hit (rank 1)"),
        ("What temperature should the judge prompt use?", "7", "1",
         "Hit (rank 1)"),
        ("What should I add to my README on Day 14?", "9", "5", "Top-5 hit"),
    ], widths=(74, 22, 32, 46))
    para(
        pdf,
        "Hit rate: top 5 = 4/5 (80%), top 1 = 2/5 (40%). The miss on page 2 "
        "is instructive: page 2 is one big chunk containing rules, Day 1, "
        "and only the start of Day 2, so the chunk-size sentence is diluted; "
        "page 3 mentions chunks, embeddings, and overlap repeatedly and "
        "ranks first. This is why evaluation and better chunking/retrieval "
        "come next in the plan.",
    )

    h2(pdf, "6.8 docs/generate_guide.py - this PDF generator")
    para(
        pdf,
        "This is a documentation tool, not part of the app pipeline. It uses "
        "fpdf2 to draw the cover, headings, tables, boxes, arrows, and code "
        "blocks, and it reads main.py and src/*.py with a helper so every "
        "listing matches the current code:",
    )
    code_block(pdf, """
def source(relative_path):
    \"\"\"Read a project file so code listings always match the real code.\"\"\"
    return (ROOT / relative_path).read_text(encoding="utf-8").strip("\\n")
""".strip(), "How the guide pulls code from the real files")
    para(
        pdf,
        "It is run manually after code changes: "
        ".venv/bin/python docs/generate_guide.py. fpdf2 lives in "
        "requirements-dev.txt because the app itself does not need it.",
    )


# --------------------------------------------------------------------------
# Chapter 7: trace
# --------------------------------------------------------------------------

def chapter_trace(pdf):
    pdf.add_page()
    h1(pdf, "7. One Question, End to End")
    para(
        pdf,
        "Let us follow a real question through the sample document: "
        "\"What temperature should the judge prompt use?\" The numbers "
        "below were measured on the 9-page data/Project.pdf.",
    )

    h2(pdf, "Startup (once when main.py starts)")
    bullets(pdf, [
        "extract_pdf() reads 9 pages in about 0.4 seconds.",
        "chunk_pages() makes 9 chunks in about 2 milliseconds (one per "
        "page, since all pages are under 500 tokens).",
        "embed_chunks() finds data/embeddings.npz with matching model and "
        "chunk IDs and returns a (9, 384) float32 array in about 0.5 ms. "
        "Without the cache it would load the model, embed 9 chunks, and "
        "save the file in about 5.6 seconds.",
        "The model is loaded on first use (about 5 seconds) and stays in "
        "memory for the rest of the session.",
    ], numbered=True)

    h2(pdf, "Retrieval (for the question)")
    para(
        pdf,
        "embed_text() encodes the question into a 384-number vector (about "
        "11 ms once the model is loaded). search() computes cosine "
        "similarity against all 9 chunk vectors and sorts them. Top 5:",
    )
    code_block(pdf, """
1. 0.394 | Project.pdf:p7:c1 | page 7 | 2. Write eval/judge.py : a judge prompt ...
2. 0.114 | Project.pdf:p6:c1 | page 6 | 1. Write 50 questions in eval/questions.jsonl ...
3. 0.111 | Project.pdf:p4:c1 | page 4 | 2. Define a Pydantic model Answer with fields...
4. 0.092 | Project.pdf:p9:c1 | page 9 | 1. Add a Results section to your README ...
5. 0.014 | Project.pdf:p8:c1 | page 8 | 1. Add BM25 keyword search with rank_bm25 ...
""".strip(), "Actual output of search(..., k=5) (snippets shortened to fit)")
    para(
        pdf,
        "Page 7 is a clear winner because the judge prompt and temperature 0 "
        "are stated there. Notice that score alone is not everything: pages "
        "6, 4, and 9 are still sent to Gemini as extra context, which is "
        "why the grounding rules in the prompt matter.",
    )

    h2(pdf, "Prompt and answer")
    para(
        pdf,
        "format_context() labels each of the 5 excerpts and joins them into "
        "one string (about 9,000 characters here):",
    )
    code_block(pdf, """
[Project.pdf | page 7 | Project.pdf:p7:c1]
2. Write eval/judge.py : a judge prompt that returns structured JSON
scores and a short reason. Use temperature 0.
... (rest of page 7 and 4 more labelled excerpts) ...
""".strip())
    para(
        pdf,
        "ask_naive.py puts that string and the question into the grounding "
        "prompt and POSTs it to Gemini. Gemini reads the excerpts and "
        "answers with temperature 0, citing page 7. If a question is not "
        "covered by the excerpts, the prompt tells Gemini to say the "
        "document does not contain the answer instead of guessing. If page "
        "7 had never been retrieved, even a perfect model could not answer "
        "from the document - this is why retrieval quality decides answer "
        "quality.",
    )


# --------------------------------------------------------------------------
# Chapter 8: tuning and troubleshooting
# --------------------------------------------------------------------------

def chapter_tuning(pdf):
    pdf.add_page()
    h1(pdf, "8. Tuning and Troubleshooting")
    h2(pdf, "Measured timings on this machine")
    table_2col(pdf, ("Step", "Measured time"), [
        ("extract_pdf (9 pages)", "~0.38 s"),
        ("chunk_pages (9 pages)", "~0.002 s"),
        ("embed_chunks with valid cache", "~0.5-1 ms"),
        ("embed_chunks cold (load model + embed + save)", "~5.6 s"),
        ("embed_text after model is loaded", "~11 ms"),
        ("search over 9 chunks (after warm-up)", "~11 ms"),
        ("format_context", "< 0.1 ms (about 9,000 characters)"),
        ("Gemini request", "Network-bound; typically 1-3 s"),
    ])
    h2(pdf, "Knobs you can turn")
    table_2col(pdf, ("Setting", "What it does"), [
        ("CHUNK_TOKENS = 500 (src/chunk.py)",
         "Target chunk size in tokens. Smaller chunks match more precisely "
         "but lose surrounding context; larger chunks keep context but blur "
         "topics."),
        ("OVERLAP_PERCENT = 12 (src/chunk.py)",
         "How many tokens neighboring chunks share (60 here). Raise it when "
         "answers seem cut off at chunk boundaries."),
        ("TOP_K = 5 (main.py)",
         "How many chunks are sent to Gemini. More chunks give more context "
         "but add noise, cost, and latency."),
        ("MODEL_NAME = all-MiniLM-L6-v2 (src/embed.py)",
         "Embedding model. Changing it changes vector size and quality; the "
         "cache rejects old vectors automatically because the name differs."),
        ("k = 5 (search default, src/embed.py)",
         "Default number of results returned by search(); main.py passes "
         "TOP_K explicitly."),
        ("GEMINI_URL (src/ask_naive.py)",
         "Which Gemini model endpoint to call. Update it if the current "
         "model name is unavailable for your API key."),
        ("CACHE_PATH = data/embeddings.npz",
         "Where cached chunk vectors are stored. Delete the file to force "
         "re-embedding."),
    ])
    note(
        pdf,
        "Whenever you edit the PDF or change chunking settings, chunk IDs "
        "may change and the cache rebuilds automatically. The cache checks "
        "only the model name and chunk IDs, not the chunk text, so after "
        "small text edits with identical IDs delete data/embeddings.npz.",
    )

    h2(pdf, "Troubleshooting")
    table_2col(pdf, ("Symptom / error", "What to do"), [
        ("ModuleNotFoundError (pypdf, tiktoken, ...)",
         "Use the project virtual environment: .venv/bin/python main.py and "
         ".venv/bin/pip install -r requirements.txt."),
        ("PDF processing error: PDF not found: ...",
         "Put the PDF at data/Project.pdf or edit pdf_path in main.py."),
        ("PDF processing error: No extractable text was found",
         "The PDF is likely scanned images with no text layer. Use a "
         "text-based PDF or run OCR first."),
        ("Could not load embedding model: ...",
         "Check internet access and disk space for the one-time model "
         "download; confirm sentence-transformers is installed in .venv."),
        ("Error: GEMINI_API_KEY is not set. Add it to your .env file.",
         "Copy .env.example to .env and add your real key; restart the app."),
        ("Error: Gemini request failed: ...",
         "Check network access, the API key, and the model name in "
         "GEMINI_URL; inspect the error text for timeout or HTTP status."),
        ("Error: Unexpected Gemini response: ...",
         "The API returned an unexpected shape (bad model name, blocked "
         "request, quota error). Read the printed JSON to see why."),
        ("First run takes 5-10 seconds",
         "Normal: the embedding model loads and chunk vectors are computed "
         "once. Later runs hit the cache."),
        ("Answers say the document does not contain it",
         "Retrieval probably missed the right chunk. Inspect the printed top "
         "5 chunks; try rephrasing. Smaller chunks and better retrieval "
         "come in later days."),
        ("Results did not change after editing the PDF",
         "Delete data/embeddings.npz and run again."),
    ])

    h2(pdf, "Debugging order: retrieval first, then generation")
    bullets(pdf, [
        "Step 1: look at the Top chunks printed for your question. If the "
        "correct page is NOT in the top 5, the problem is retrieval - "
        "Gemini never saw the answer. Check chunking/embedding first.",
        "Step 2: if the correct page IS in the top 5 but the answer is "
        "wrong, the problem is generation or the prompt. Check the "
        "excerpt labels and whether the prompt rules were followed.",
        "Step 3: use the notebook or a quick search() call to test a "
        "question without spending API quota.",
    ])


# --------------------------------------------------------------------------
# Chapter 9: glossary
# --------------------------------------------------------------------------

def chapter_glossary(pdf):
    pdf.add_page()
    h1(pdf, "9. Glossary")
    table_2col(pdf, ("Term", "Meaning"), [
        ("API key",
         "A secret string that authenticates requests to a service such as "
         "Gemini. Stored in .env, never committed."),
        ("Brute-force search",
         "Comparing the query with every stored vector and sorting; exact "
         "but grows linearly with the number of chunks."),
        ("Cache",
         "Saved results reused to avoid recomputing. Here: chunk vectors in "
         "data/embeddings.npz."),
        ("Chunk",
         "A short piece of a page (~500 tokens) used as a retrieval unit."),
        ("Chunk ID",
         "Unique label for a chunk, e.g. Project.pdf:p1:c1 (file, page, "
         "chunk number on that page)."),
        ("cl100k_base",
         "The tiktoken tokenizer encoding used to count and split tokens."),
        ("Cosine similarity",
         "Dot product divided by the product of vector lengths; measures "
         "the angle between vectors."),
        ("Dimension",
         "The number of coordinates in a vector. all-MiniLM-L6-v2 produces "
         "384-dimensional embeddings."),
        ("Dot product",
         "Sum of element-wise products of two vectors; the numerator of "
         "cosine similarity."),
        ("Embedding",
         "A list of numbers (vector) representing the meaning of a text."),
        ("Euclidean distance",
         "Straight-line distance between two vector tips; for unit vectors, "
         "closely related to cosine similarity."),
        ("float32",
         "32-bit floating point number; the compact numeric type used for "
         "the embedding matrix."),
        ("Gemini",
         "Google's family of language models; called over HTTPS by "
         "src/ask_naive.py."),
        ("Grounding",
         "Constraining the model to answer only from provided excerpts and "
         "say when the answer is absent."),
        ("Metadata",
         "Descriptive fields stored with a chunk: source_file, page_number, "
         "chunk_id."),
        ("Model (embedding)",
         "The local sentence-transformers network (all-MiniLM-L6-v2) that "
         "converts text into vectors."),
        (".npz",
         "NumPy's zipped archive format used by data/embeddings.npz."),
        ("NumPy",
         "Python library for arrays and maths; used for vectors, norms, dot "
         "products, and sorting."),
        ("Overlap",
         "Tokens repeated between consecutive chunks so boundary sentences "
         "stay intact (60 tokens here)."),
        ("Prompt",
         "The text sent to Gemini: instructions, excerpts, and the user's "
         "question."),
        ("pypdf",
         "Python library that reads text and page structure from PDF files."),
        ("RAG",
         "Retrieval-Augmented Generation: retrieve relevant text, then "
         "generate an answer from it."),
        ("sentence-transformers",
         "Python library that loads embedding models such as "
         "all-MiniLM-L6-v2 and encodes texts to vectors."),
        ("tiktoken",
         "Tokenizer library used by src/chunk.py to split pages into "
         "tokens."),
        ("Token",
         "A small unit of text (roughly 3-4 English characters) that "
         "tokenizers and models use."),
        ("Top-k",
         "The k best results returned by a search; here k = 5."),
        ("Vector",
         "An ordered list of numbers, such as a 384-number embedding."),
        ("Vector database",
         "A store built for fast similarity search over many vectors; the "
         "next step in Day 3."),
        ("Virtual environment (.venv)",
         "An isolated folder of Python packages for this project so its "
         "versions do not clash with other projects."),
    ], widths=(44, 130))


# --------------------------------------------------------------------------
# Chapter 10: checklist
# --------------------------------------------------------------------------

def chapter_checklist(pdf):
    pdf.add_page()
    h1(pdf, "10. Day 2 Checklist")
    para(
        pdf,
        "How each Day 2 requirement maps to the project. Everything here "
        "has been run and verified on this machine; only the live Gemini "
        "answer waits for an API key in .env.",
    )
    table(pdf, ("Day 2 requirement", "Where it lives / evidence", "Status"), [
        ("chunk.py: split text into 400-500 token chunks with 10-15% overlap "
         "and metadata (source file, page number, chunk ID)",
         "src/chunk.py: CHUNK_TOKENS = 500, OVERLAP_PERCENT = 12; "
         "chunk_pages() adds source_file, page_number, chunk_id",
         "Done"),
        ("embed.py: load sentence-transformers model, embed every chunk, "
         "cache vectors to disk",
         "src/embed.py: MODEL_NAME = all-MiniLM-L6-v2, embed_chunks() "
         "writes/reads data/embeddings.npz",
         "Done"),
        ("Notebook: manual cosine similarity in NumPy on 10 sentences; "
         "similar ones score higher",
         "cosine_similarity.ipynb Part 1: manual function, 10x10 matrix, "
         "assertion passes (related 0.461-0.654 vs unrelated <= 0.219)",
         "Done"),
        ("Brute-force search: embed question, score every chunk, print top "
         "5 with scores",
         "src/embed.py search() + main.py loop + notebook Part 2 (9 chunks "
         "scored against each question)",
         "Done"),
        ("5 self-written questions: read top 5, decide if right place was "
         "found, record hit rate in notebook",
         "cosine_similarity.ipynb results table: top-5 hit rate 4/5 (80%), "
         "top-1 2/5 (40%); page 2 miss explained",
         "Done"),
        ("Study: embeddings, vectors/dot products, cosine vs dot vs "
         "Euclidean, why overlap matters",
         "Chapter 5 of this guide and notebook notes",
         "Done"),
    ], widths=(56, 88, 30))
    para(
        pdf,
        "Next up (Day 3): replace the in-memory brute-force scan with a "
        "Chroma vector store, add retrieve()/answer(), and test the CLI on "
        "10 questions. This guide covers only the Day 2 code.",
    )


def main():
    pdf = Guide()
    cover(pdf)
    toc(pdf)
    chapter_what(pdf)
    chapter_big_picture(pdf)
    chapter_files(pdf)
    chapter_setup(pdf)
    chapter_concepts(pdf)
    chapter_code(pdf)
    chapter_trace(pdf)
    chapter_tuning(pdf)
    chapter_glossary(pdf)
    chapter_checklist(pdf)
    pdf.output(str(OUT_PATH))
    print(f"wrote {OUT_PATH} ({pdf.page_no()} pages)")


if __name__ == "__main__":
    main()
