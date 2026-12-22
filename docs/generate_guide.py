"""Generate docs/PROJECT_GUIDE.pdf - a beginner-friendly guide to PDF-AI.

Run:  .venv/bin/python docs/generate_guide.py
"""

from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos
from fpdf.fonts import FontFace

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


def code_block(pdf, code, caption=None):
    pdf.set_x(pdf.l_margin)
    if caption:
        pdf.set_font("Helvetica", "I", 8.2)
        pdf.set_text_color(*MUTED)
        pdf.multi_cell(0, 4.6, ascii_safe(caption))
        pdf.set_text_color(*INK)
        pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(*CODE_BG)
    pdf.set_font("Courier", "", 7.8)
    pdf.multi_cell(CONTENT_W, 4.1, ascii_safe(code.strip("\n")), fill=True)
    pdf.ln(2.5)


def table_2col(pdf, headers, rows, widths=(48, 126)):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 8.8)
    with pdf.table(
        col_widths=widths,
        text_align="LEFT",
        headings_style=FontFace(emphasis="BOLD", fill_color=HEAD_BG),
    ) as table:
        row = table.row()
        for head in headers:
            row.cell(ascii_safe(head))
        for left, right in rows:
            row = table.row()
            row.cell(ascii_safe(left))
            row.cell(ascii_safe(right))
    pdf.set_x(pdf.l_margin)
    pdf.ln(3)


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
            "every file, every connection, and the logic behind it."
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
        "pypdf  -  tiktoken  -  sentence-transformers  -  BM25  -  Google Gemini",
        align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(
        0, 5, "December 2026", align="C",
        new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )


def toc(pdf):
    pdf.add_page()
    h1(pdf, "Contents")
    bullets(pdf, [
        "1. What This App Does",
        "2. The Big Picture",
        "3. Files at a Glance",
        "4. Setup and Running",
        "5. Concepts for Beginners",
        "6. Code Walkthrough",
        "7. One Question, End to End",
        "8. Tuning and Troubleshooting",
        "9. Glossary",
    ])
    para(
        pdf,
        "Read chapters 1-4 first, then chapters 5-6 in order. Chapter 7 ties "
        "everything together with a real example. This PDF is generated by "
        "docs/generate_guide.py, so it can be rebuilt whenever the code "
        "changes.",
    )


# --------------------------------------------------------------------------
# Chapters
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
    h2(pdf, "What you can expect")
    bullets(pdf, [
        "Answers that stay grounded in the document and cite page numbers.",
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
              "pypdf reads data/Project.pdf page by page")
    arrow(pdf)
    flow_box(pdf, "2. Chunk   src/chunk.py",
              "tiktoken splits pages into ~500-token chunks with 12% overlap")
    arrow(pdf)
    flow_box(pdf, "3. Embed   src/embed.py",
              "sentence-transformers turns each chunk into a 384-number vector")
    arrow(pdf)
    flow_box(pdf, "4. Cache + index   src/embed.py",
              "vectors saved to data/embeddings.npz; BM25 keyword index built")

    h2(pdf, "Every question")
    flow_box(pdf, "5. Retrieve   src/embed.py",
              "embed the question, score all chunks, keep the top 5")
    arrow(pdf)
    flow_box(pdf, "6. Build prompt   main.py",
              "format the 5 chunks with [page N] labels")
    arrow(pdf)
    flow_box(pdf, "7. Answer   src/ask_naive.py",
              "Gemini answers using only the excerpts, citing pages")

    para(
        pdf,
        "Two indexes are built over the same chunks: a vector index for "
        "meaning (embeddings) and a keyword index for exact words (BM25). "
        "Search combines both scores. The next chapters explain why each "
        "piece exists and how the code implements it.",
    )


def chapter_files(pdf):
    pdf.add_page()
    h1(pdf, "3. Files at a Glance")
    para(
        pdf,
        "Each file has one job. Keeping them separate makes the pipeline "
        "easy to test and change.",
    )
    table_2col(pdf, ("File", "Responsibility"), [
        ("main.py",
         "Entry point: builds the index once, then runs the question loop"),
        ("src/extract.py",
         "Reads the PDF with pypdf; returns text + page number per page"),
        ("src/chunk.py",
         "Splits each page into ~500-token chunks with 12% overlap"),
        ("src/embed.py",
         "Embeddings + cache, BM25 index, hybrid top-k search"),
        ("src/ask_naive.py",
         "Sends the question and excerpts to Gemini, returns the answer"),
        ("requirements.txt",
         "Python packages needed to run the app"),
        ("requirements-dev.txt",
         "Extra tools for developers only (this PDF guide)"),
        (".env",
         "Secret GEMINI_API_KEY; copied from .env.example, never committed"),
        ("data/",
         "Source PDFs plus the generated embeddings.npz cache"),
    ])
    h2(pdf, "How they connect")
    para(
        pdf,
        "main.py imports one function or class from each module and passes "
        "plain Python dictionaries between them. A page is a dict with text, "
        "source_file, and page_number. A chunk is the same dict plus a "
        "chunk_id. No module knows about Gemini except ask_naive.py, and no "
        "module knows about PDFs except extract.py. That separation is the "
        "whole architecture.",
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
# then open .env and set:  GEMINI_API_KEY=your-key-here
""".strip())
    para(
        pdf,
        "Get an API key from Google AI Studio (aistudio.google.com). The key "
        "lives only in .env, which .gitignore excludes, so it never reaches "
        "git.",
    )
    h2(pdf, "Run")
    code_block(pdf, ".venv/bin/python main.py")
    para(
        pdf,
        "On the first run the embedding model (all-MiniLM-L6-v2, about 90 MB) "
        "is downloaded once to ~/.cache/huggingface, and the chunk embeddings "
        "are computed and saved to data/embeddings.npz. Later runs load both "
        "from cache and start in about a second.",
    )
    h2(pdf, "A session looks like this")
    code_block(pdf, """
$ .venv/bin/python main.py

PDF loaded successfully: 9 page(s), 9 chunk(s)
Ask questions about your document.
Press Ctrl+C or Ctrl+D to exit.

You: What does Week 3 cover?

Gemini: Week 3 covers agents, tool use, guardrails, Docker,
CI, deployment, and applying the project to real work (page 9).
""".strip())
    para(pdf, "Exit with Ctrl+C or Ctrl+D.")
    note(
        pdf,
        "To regenerate this guide after changing the code: "
        ".venv/bin/pip install -r requirements-dev.txt, then "
        ".venv/bin/python docs/generate_guide.py.",
    )


def chapter_concepts(pdf):
    pdf.add_page()
    h1(pdf, "5. Concepts for Beginners")
    para(
        pdf,
        "This chapter explains the ideas behind each stage. You do not need "
        "a machine-learning background: every concept is introduced with a "
        "plain-language analogy and then connected to the code.",
    )

    h2(pdf, "5.1 PDF text extraction")
    para(
        pdf,
        "A PDF does not store sentences; it stores drawing instructions "
        "(place this glyph at this position). pypdf reads those instructions "
        "and reconstructs the text of each page. Scanned documents are photos "
        "of paper, so they contain no text to extract - they would need OCR "
        "(optical character recognition) first.",
    )
    para(
        pdf,
        "extract_pdf() returns one dictionary per non-empty page: the text, "
        "the file name, and the page number. Blank pages are skipped because "
        "they would create useless chunks.",
    )

    h2(pdf, "5.2 Tokens and tiktoken")
    para(
        pdf,
        "Language models do not read characters or words; they read tokens. "
        "A token is a small piece of text - roughly 3-4 characters of "
        "English, or about three quarters of a word. 'chunking is useful' "
        "might be 4 tokens. tiktoken is the tokenizer library that turns "
        "text into tokens and back.",
    )
    code_block(pdf, """
import tiktoken

encoder = tiktoken.get_encoding("cl100k_base")
tokens = encoder.encode("chunking is useful")   # list of integer IDs
text = encoder.decode(tokens)                   # back to a string
""".strip())
    para(
        pdf,
        "Why tokens instead of characters? Because every model limit, price, "
        "and chunk size is measured in tokens. Sizing chunks in tokens means "
        "the numbers in the code mean the same thing the model sees.",
    )

    h2(pdf, "5.3 Chunks and overlap")
    para(
        pdf,
        "A chunk is a piece of a page, small enough to be a good search "
        "result. The project uses CHUNK_TOKENS = 500 (about 350-400 words). "
        "A question rarely needs more than that from any single passage.",
    )
    para(
        pdf,
        "Chunks overlap by OVERLAP_PERCENT = 12 (about 60 tokens). Without "
        "overlap, a sentence split at a boundary could appear in neither "
        "chunk in full. With overlap, the next chunk repeats the tail of the "
        "previous one, so every sentence is intact somewhere.",
    )
    para(
        pdf,
        "Each chunk keeps its page number and gets a stable ID such as "
        "Project.pdf:p2:c1 (file, page, chunk number). The ID and the text "
        "are used to validate the embedding cache.",
    )

    h2(pdf, "5.4 Embeddings")
    para(
        pdf,
        "An embedding turns text into a list of numbers - a vector - that "
        "represents meaning. The model all-MiniLM-L6-v2 produces 384 numbers "
        "per chunk. Texts with similar meaning end up with similar vectors, "
        "even when they use different words. 'How much does it cost?' and "
        "'What is the price?' land close together.",
    )
    para(
        pdf,
        "That is what makes semantic search work: we compare the question's "
        "vector with every chunk's vector instead of comparing words.",
    )
    note(
        pdf,
        "384 numbers per chunk is small: the 9-page sample document needs "
        "about 14 KB of storage. The cache file data/embeddings.npz is tiny "
        "because of this.",
    )

    h2(pdf, "5.5 Cosine similarity")
    para(
        pdf,
        "Cosine similarity measures the angle between two vectors, not their "
        "length. It ranges from -1 (opposite) through 0 (unrelated) to 1 "
        "(same direction). The formula is the dot product divided by the "
        "product of the lengths:",
    )
    code_block(pdf, "cosine(a, b) = (a . b) / (||a|| * ||b||)")
    para(
        pdf,
        "If we first scale every vector to length 1 (normalize it), the "
        "denominator becomes 1 and cosine similarity is just the dot "
        "product. That is the trick embed.py uses: chunk embeddings are "
        "normalized once when they are computed, the question is normalized "
        "once, and then one matrix-vector product scores all chunks.",
    )
    code_block(
        pdf,
        "semantic_scores = embeddings @ (question / ||question||)",
        caption="One line replaces a per-chunk Python loop.",
    )

    h2(pdf, "5.6 BM25 keyword scoring")
    para(
        pdf,
        "BM25 is the classic keyword-ranking algorithm used by search "
        "engines. It scores how well a chunk matches the words of the "
        "question, with three corrections:",
    )
    bullets(pdf, [
        "Term frequency (TF): a word that appears more often in a chunk "
        "counts more, but with diminishing returns.",
        "Inverse document frequency (IDF): rare words matter more. "
        "'Pydantic' is a stronger signal than 'the'.",
        "Length normalization: long chunks should not win just because they "
        "contain more words.",
    ])
    para(pdf, "In one formula, for each query term t:")
    code_block(pdf, """
score = sum over terms t of:
    idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len / avg_len))

idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5))
k1 = 1.5, b = 0.75
""".strip())
    para(
        pdf,
        "BM25 catches what embeddings can miss: exact names, numbers, and "
        "titles. In the sample document, the phrase 'Week 3' appears only on "
        "page 9; BM25 makes sure that page is found even if the embedding "
        "similarity is not the highest.",
    )

    h2(pdf, "5.7 Hybrid search")
    para(
        pdf,
        "Semantic and keyword scores live on different scales, so they are "
        "first rescaled to [0, 1] (min-max normalization). The final score "
        "is a weighted mix:",
    )
    code_block(
        pdf,
        "combined = ALPHA * semantic + (1 - ALPHA) * bm25",
        caption="ALPHA = 0.6 in main.py: 60% meaning, 40% exact words.",
    )
    para(
        pdf,
        "Raising ALPHA favors paraphrases; lowering it favors exact terms. "
        "0.6 is a good default for technical documents.",
    )

    h2(pdf, "5.8 Top-k selection")
    para(
        pdf,
        "We only need the best 5 chunks, not a fully sorted list. Sorting "
        "all n scores costs O(n log n); numpy's argpartition finds the top k "
        "in O(n). On 5,000 chunks the vectorized version is about 250 times "
        "faster than the original per-chunk loop (10.9 ms vs 0.04 ms in a "
        "benchmark on this machine).",
    )

    h2(pdf, "5.9 Grounded prompting")
    para(
        pdf,
        "The prompt tells Gemini to use only the excerpts, to say so when "
        "the answer is missing, and to mention page numbers. This keeps "
        "answers grounded in the document instead of the model's general "
        "knowledge, and it makes the answer verifiable: every claim should "
        "map to a labeled page.",
    )

    h2(pdf, "5.10 The embedding cache")
    para(
        pdf,
        "Computing embeddings takes about 5 seconds for the sample document "
        "and much longer for big files. data/embeddings.npz stores the "
        "vectors, the chunk IDs, a SHA-1 digest of the chunk text, the model "
        "name, and a cache version. The cache is reused only when all of "
        "these match; otherwise it is rebuilt automatically.",
    )
    para(
        pdf,
        "The digest is what makes edits safe: if you change CHUNK_TOKENS or "
        "the PDF itself, the text changes, the digest changes, and stale "
        "vectors are never used.",
    )


def chapter_code(pdf):
    pdf.add_page()
    h1(pdf, "6. Code Walkthrough")
    para(
        pdf,
        "This chapter walks through every file in the order the data flows. "
        "Code is shown exactly as it appears in the project, with the "
        "explanation right after each block.",
    )

    h2(pdf, "6.1 main.py - the entry point")
    para(
        pdf,
        "main.py owns the application flow: build the index once, then loop "
        "over questions.",
    )
    code_block(pdf, '''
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
'''.strip())
    para(
        pdf,
        "The imports mirror the pipeline. TOP_K and ALPHA are the two search "
        "knobs; they live here so you can tune behavior without touching the "
        "search code.",
    )
    code_block(pdf, '''
def format_context(chunks):
    """Join retrieved chunks into one labeled block for the prompt."""
    return "\\n\\n".join(
        f"[page {chunk['page_number']}]\\n{chunk['text']}"
        for chunk in chunks
    )
'''.strip())
    para(
        pdf,
        "Each excerpt is labeled with its page number. The model is told to "
        "mention those labels, which is how answers cite pages.",
    )
    code_block(pdf, '''
    # Build the searchable index once at startup.
    try:
        pages = extract_pdf(pdf_path)
        chunks = chunk_pages(pages)
        embeddings = embed_chunks(chunks)  # cached on disk after the first run
        bm25 = BM25Index(chunks)  # keyword index, built once
        warm_up()  # load the model before the prompt
'''.strip())
    para(
        pdf,
        "The try block is the whole startup pipeline. warm_up() pays the "
        "one-time model-loading cost (about 5 seconds) before you see the "
        "prompt, so the first question is as fast as the rest.",
    )
    code_block(pdf, '''
            results = search(
                question, chunks, embeddings, k=TOP_K, bm25=bm25, alpha=ALPHA
            )
            answer = ask_question(
                question,
                format_context([chunk for _, chunk in results]),
            )
'''.strip())
    para(
        pdf,
        "For each question: hybrid search returns (score, chunk) pairs, "
        "format_context keeps only the chunks, and ask_question sends "
        "question + excerpts to Gemini. Errors are caught per question so "
        "one failed request does not end the session.",
    )

    h2(pdf, "6.2 src/extract.py - PDF to page records")
    code_block(pdf, '''
def extract_pdf(pdf_path):
    """Return one record per non-empty page: text, file name, page number."""
    pdf_path = Path(pdf_path)

    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    reader = PdfReader(pdf_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        # Skip blank or image-only pages; they add nothing for retrieval.
        if not text or not text.strip():
            continue

        pages.append({
            "text": text.strip(),
            "source_file": pdf_path.name,
            "page_number": page_number,
        })

    if not pages:
        raise ValueError("No extractable text was found in the PDF.")

    return pages
'''.strip())
    para(
        pdf,
        "enumerate(..., start=1) makes page numbers human-friendly. If a "
        "PDF yields no text at all, the function raises a clear error "
        "instead of returning an empty list that would fail confusingly "
        "later.",
    )

    h2(pdf, "6.3 src/chunk.py - tokens to chunks")
    code_block(pdf, '''
ENCODER = tiktoken.get_encoding("cl100k_base")
CHUNK_TOKENS = 500
OVERLAP_PERCENT = 12
OVERLAP_TOKENS = int(CHUNK_TOKENS * OVERLAP_PERCENT / 100)
'''.strip())
    para(
        pdf,
        "One shared encoder is created at import time. OVERLAP_TOKENS is "
        "computed once so the loop below stays simple.",
    )
    code_block(pdf, '''
for page in pages:
    tokens = ENCODER.encode(page["text"])
    start = 0
    chunk_index = 1

    while start < len(tokens):
        end = min(start + CHUNK_TOKENS, len(tokens))
        chunks.append({
            "text": ENCODER.decode(tokens[start:end]),
            ...
            "chunk_id": f"{page['source_file']}:p{page['page_number']}:c{chunk_index}",
        })
        if end >= len(tokens):
            break
        start = end - OVERLAP_TOKENS   # repeat the tail for context
        chunk_index += 1
'''.strip())
    para(
        pdf,
        "The window advances by CHUNK_TOKENS minus the overlap, so "
        "consecutive chunks share about 60 tokens. The loop always makes "
        "progress, and the last chunk simply ends at the end of the page.",
    )

    h2(pdf, "6.4 src/embed.py - embeddings, BM25, and search")
    para(
        pdf,
        "This is the richest file, so it is explained in five pieces.",
    )

    h3(pdf, "a) Loading the model once")
    code_block(pdf, '''
_model = None

def _get_model():
    global _model
    if _model is None:
        try:
            _model = SentenceTransformer(MODEL_NAME)
        except Exception as error:
            raise RuntimeError(
                f"Could not load embedding model: {error}"
            ) from error
    return _model

def warm_up():
    """Load the embedding model now so the first question is fast."""
    _get_model()
'''.strip())
    para(
        pdf,
        "The model is created lazily and stored in a module-level variable, "
        "so importing the module is cheap and the model is loaded at most "
        "once per run. warm_up() exists so main.py can trigger that load at "
        "startup.",
    )

    h3(pdf, "b) Normalizing vectors")
    code_block(pdf, '''
def _normalize_rows(matrix):
    """Scale rows to unit length so a dot product equals cosine similarity."""
    matrix = np.asarray(matrix, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0  # avoid dividing by zero
    return matrix / norms
'''.strip())
    para(
        pdf,
        "All chunk vectors are scaled to length 1 once. After that, cosine "
        "similarity needs no division - a plain dot product is enough.",
    )

    h3(pdf, "c) The disk cache")
    code_block(pdf, '''
chunk_ids = [chunk["chunk_id"] for chunk in chunks]
chunk_digest = hashlib.sha1(
    "\\n".join(chunk["text"] for chunk in chunks).encode("utf-8")
).hexdigest()
'''.strip())
    para(
        pdf,
        "The digest fingerprints the actual chunk text. If the PDF or the "
        "chunking settings change, the digest changes.",
    )
    code_block(pdf, '''
with np.load(cache_path, allow_pickle=False) as data:
    if (
        int(data["cache_version"]) == CACHE_VERSION
        and str(data["model"]) == MODEL_NAME
        and str(data["chunk_digest"]) == chunk_digest
        and data["chunk_ids"].tolist() == chunk_ids
    ):
        return data["embeddings"]
'''.strip())
    para(
        pdf,
        "The cache is used only when every condition matches. Otherwise the "
        "function falls through, re-encodes the chunks, and overwrites the "
        "file. Any read error is treated the same as a missing cache.",
    )

    h3(pdf, "d) BM25")
    code_block(pdf, '''
class BM25Index:
    def __init__(self, chunks, k1=1.5, b=0.75):
        ...
        self.docs = [_tokenize(chunk["text"]) for chunk in chunks]
        self.avg_len = max(
            sum(map(len, self.docs)) / len(self.docs), 1.0
        )

        doc_freq = Counter(term for doc in self.docs for term in set(doc))
        n = len(self.docs)
        self.idf = {
            term: math.log(1 + (n - freq + 0.5) / (freq + 0.5))
            for term, freq in doc_freq.items()
        }

    def scores(self, question):
        query_terms = _tokenize(question)
        scores = np.zeros(len(self.docs), dtype=np.float32)
        for index, doc in enumerate(self.docs):
            counts = Counter(doc)
            length_norm = self.k1 * (
                1 - self.b + self.b * len(doc) / self.avg_len
            )
            for term in query_terms:
                tf = counts.get(term)
                if tf:
                    scores[index] += (
                        self.idf[term] * tf * (self.k1 + 1)
                        / (tf + length_norm)
                    )
        return scores
'''.strip())
    para(
        pdf,
        "The constructor tokenizes every chunk once and precomputes document "
        "frequencies. Each question only re-tokenizes the question, so "
        "per-query work is small. The scoring loop implements the BM25 "
        "formula from chapter 5.6.",
    )

    h3(pdf, "e) Hybrid search")
    code_block(pdf, '''
def search(question, chunks, embeddings, k=5, bm25=None, alpha=0.6):
    ...
    question_vector = np.asarray(embed_text(question), dtype=np.float32)
    question_norm = float(np.linalg.norm(question_vector)) or 1.0
    semantic = np.asarray(embeddings, dtype=np.float32) @ (
        question_vector / question_norm
    )

    if bm25 is not None:
        combined = (
            alpha * _minmax(semantic)
            + (1.0 - alpha) * _minmax(bm25.scores(question))
        )
    else:
        combined = semantic

    # argpartition selects the top-k in O(n) without sorting every score.
    k = min(k, len(combined))
    top = np.argpartition(-combined, k - 1)[:k]
    top = top[np.argsort(-combined[top])]
    return [(float(combined[index]), chunks[index]) for index in top]
'''.strip())
    para(
        pdf,
        "The matrix-vector product scores every chunk in one numpy call. "
        "min-max puts both signals on the same scale, alpha blends them, and "
        "argpartition keeps only the best k before the small final sort.",
    )

    h2(pdf, "6.5 src/ask_naive.py - the Gemini call")
    code_block(pdf, '''
prompt = f"""Use the document excerpts below to answer the user's question.
Answer using only the information in the excerpts.
If the answer is not in the excerpts, say clearly that the document does not contain it.
When possible, mention the page number from the excerpt label.

User's question:
{user_prompt}

Document excerpts:
---
{context_text}
---
"""
'''.strip())
    para(
        pdf,
        "This prompt is the grounding contract. The model sees the question "
        "and only the retrieved excerpts, and it is told how to behave when "
        "the answer is missing.",
    )
    code_block(pdf, '''
response = requests.post(
    GEMINI_URL,
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY,
    },
    json={"contents": [{"parts": [{"text": prompt}]}]},
    timeout=(10, 60),
)
response.raise_for_status()
'''.strip())
    para(
        pdf,
        "A plain HTTPS request keeps the dependencies light - no SDK. The "
        "timeout is a (connect, read) pair: 10 seconds to connect, 60 "
        "seconds to finish reading. Request failures become RuntimeError "
        "with a readable message, and the response parser raises a clear "
        "error if Gemini's JSON shape is unexpected.",
    )


def chapter_trace(pdf):
    pdf.add_page()
    h1(pdf, "7. One Question, End to End")
    para(
        pdf,
        "Let us follow a real question through the sample document: 'What "
        "does Week 3 cover?' The numbers below were measured on the 9-page "
        "data/Project.pdf.",
    )

    h2(pdf, "Startup")
    bullets(pdf, [
        "extract_pdf() reads 9 pages.",
        "chunk_pages() creates 9 chunks (one per page, since each page is "
        "under 500 tokens).",
        "embed_chunks() finds a valid cache and returns a (9, 384) float32 "
        "matrix in under a millisecond.",
        "BM25Index(chunks) tokenizes the 9 chunks once.",
        "warm_up() loads the sentence-transformer model (about 5 seconds on "
        "a cold start, instant afterwards).",
    ], numbered=True)

    h2(pdf, "Retrieval")
    para(
        pdf,
        "The question is embedded (about 5 ms) and scored against all "
        "chunks. Pure semantic ranking puts page 1 first. The BM25 part "
        "notices that 'Week 3' appears only on page 9, so the hybrid score "
        "moves page 9 to the top:",
    )
    code_block(pdf, """
semantic only:  [(0.267, page 1), (0.192, page 9), (0.162, page 5)]
hybrid (0.6):   [(0.747, page 9), (0.741, page 1), (0.724, page 5)]
""".strip())
    para(
        pdf,
        "This is the payoff of hybrid search: the one page that literally "
        "mentions Week 3 wins, while semantic similarity still keeps the "
        "other relevant pages in the top set.",
    )

    h2(pdf, "Prompt and answer")
    para(
        pdf,
        "format_context() turns the top chunks into labeled excerpts like "
        "'[page 9] ...'. ask_naive.py sends them to Gemini with the grounding "
        "prompt. Gemini answers from page 9's text - Week 3 covers agents, "
        "tool use, guardrails, Docker, CI, deployment, and applying the "
        "project to real work - and cites the page. If the question were "
        "about a topic that is not in the excerpts, the prompt requires the "
        "model to say so instead of guessing.",
    )

    h2(pdf, "Timing summary")
    table_2col(pdf, ("Step", "Observed time"), [
        ("Startup with valid cache", "~0.1 s (plus model warm-up)"),
        ("Model warm-up (cold)", "~5 s, once per machine"),
        ("Question embedding + hybrid search", "~5 ms"),
        ("Gemini request", "network-bound, ~1-3 s"),
    ])


def chapter_tuning(pdf):
    pdf.add_page()
    h1(pdf, "8. Tuning and Troubleshooting")
    h2(pdf, "Knobs")
    table_2col(pdf, ("Setting", "What it does"), [
        ("CHUNK_TOKENS = 500 (chunk.py)",
         "Chunk size in tokens. Smaller = more precise matches but more "
         "chunks and requests. Larger = more context per chunk."),
        ("OVERLAP_PERCENT = 12 (chunk.py)",
         "How much text neighbouring chunks share. Raise it if answers seem "
         "cut off at chunk boundaries."),
        ("TOP_K = 5 (main.py)",
         "How many chunks are sent to Gemini. More chunks = more context, "
         "higher cost and latency."),
        ("ALPHA = 0.6 (main.py)",
         "Semantic vs keyword balance. Raise for paraphrases, lower for "
         "exact terms."),
        ("MODEL_NAME (embed.py)",
         "Embedding model. Changing it invalidates the cache automatically."),
        ("k1 = 1.5, b = 0.75 (BM25Index)",
         "BM25 tuning constants; the defaults are standard."),
    ])
    note(
        pdf,
        "Changing any chunking setting or editing the PDF invalidates the "
        "embedding cache automatically because the text digest changes. The "
        "next run simply re-embeds. To force a rebuild, delete "
        "data/embeddings.npz.",
    )
    h2(pdf, "Troubleshooting")
    table_2col(pdf, ("Symptom", "Fix"), [
        ('"GEMINI_API_KEY is not set"',
         "Copy .env.example to .env and add your key."),
        ('"PDF not found: ..."',
         "Put the PDF in data/ or edit pdf_path in main.py."),
        ('"No extractable text was found"',
         "The PDF is scanned images. Run OCR first, or use a text-based PDF."),
        ("First run takes 5-10 seconds",
         "The embedding model is loading/downloading. Later runs are fast."),
        ('"Could not load embedding model"',
         "Check the internet connection and disk space for the first "
         "download."),
        ('"Gemini request failed"',
         "Check the API key, network, and the model name in GEMINI_URL."),
        ("Answers say the document does not contain it",
         "Try rephrasing, raise TOP_K, or lower ALPHA to favor keywords."),
        ("Old answers after editing the PDF",
         "The cache rebuilds automatically; if in doubt, delete "
         "data/embeddings.npz."),
    ])


def chapter_glossary(pdf):
    pdf.add_page()
    h1(pdf, "9. Glossary")
    table_2col(pdf, ("Term", "Meaning"), [
        ("API key",
         "A secret string that authenticates requests to a service such as "
         "Gemini."),
        ("argpartition",
         "NumPy function that finds the k largest values in O(n) without a "
         "full sort."),
        ("BM25",
         "A keyword-ranking algorithm based on term frequency, rarity, and "
         "document length."),
        ("Chunk",
         "A short piece of a page (~500 tokens) used as a retrieval unit."),
        ("Cosine similarity",
         "The cosine of the angle between two vectors; 1 means same "
         "direction."),
        ("Embedding",
         "A vector of numbers representing the meaning of a text."),
        ("Gemini",
         "Google's family of language models used to generate answers."),
        ("IDF",
         "Inverse document frequency; rare words get more weight in BM25."),
        ("Min-max normalization",
         "Rescaling scores to the [0, 1] range before combining them."),
        ("OCR",
         "Optical character recognition; turns images of text into real "
         "text."),
        ("Overlap",
         "The number of tokens repeated between consecutive chunks."),
        ("Prompt",
         "The text sent to the model, containing instructions and context."),
        ("RAG",
         "Retrieval-Augmented Generation: retrieve relevant text, then "
         "generate an answer from it."),
        ("Sentence-transformers",
         "The library that produces the embeddings (all-MiniLM-L6-v2)."),
        ("tiktoken",
         "OpenAI's tokenizer library; the project uses its cl100k_base "
         "encoding."),
        ("Token",
         "The unit models read; roughly 3-4 characters of English."),
        ("Top-k", "The k best results of a search."),
        ("Vector",
         "An ordered list of numbers, e.g. a 384-dimensional embedding."),
        ("Warm-up",
         "Loading the model at startup so the first question is not slow."),
    ], widths=(44, 130))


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
    pdf.output(str(OUT_PATH))
    print(f"wrote {OUT_PATH} ({pdf.page_no()} pages)")


if __name__ == "__main__":
    main()
