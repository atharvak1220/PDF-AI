"""Embed chunks with sentence-transformers and search by hybrid scoring.

Embeddings are computed once and cached in data/embeddings.npz, so later
runs skip the expensive encoding step. Search combines two signals:

1. Semantic similarity (cosine between embeddings) - good for paraphrases.
2. BM25 keyword score - good for exact names, numbers, and section titles.
"""

import hashlib
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
CACHE_PATH = Path(__file__).resolve().parents[1] / "data" / "embeddings.npz"

# Bump this when the cache format or embedding normalization changes, so
# old cache files are rebuilt instead of silently misused.
CACHE_VERSION = 2

# Loaded lazily so importing this module stays cheap.
_model = None


def _get_model():
    """Return the shared SentenceTransformer, loading it on first use."""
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


def _normalize_rows(matrix):
    """Scale rows to unit length so a dot product equals cosine similarity."""
    matrix = np.asarray(matrix, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0  # avoid dividing by zero
    return matrix / norms


def embed_chunks(chunks, cache_path=CACHE_PATH):
    """Return normalized chunk embeddings, reusing the disk cache if valid."""
    if not chunks:
        raise ValueError("No chunks to embed.")

    chunk_ids = [chunk["chunk_id"] for chunk in chunks]
    chunk_digest = hashlib.sha1(
        "\n".join(chunk["text"] for chunk in chunks).encode("utf-8")
    ).hexdigest()
    cache_path = Path(cache_path)

    # Reuse cached vectors only if they were built with the same model,
    # the same cache format, and the exact same chunk text (order included).
    try:
        with np.load(cache_path, allow_pickle=False) as data:
            if (
                int(data["cache_version"]) == CACHE_VERSION
                and str(data["model"]) == MODEL_NAME
                and str(data["chunk_digest"]) == chunk_digest
                and data["chunk_ids"].tolist() == chunk_ids
            ):
                return data["embeddings"]
    except Exception:
        pass  # missing or corrupt cache -> recompute below

    embeddings = _normalize_rows(
        _get_model().encode([chunk["text"] for chunk in chunks])
    )
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        cache_path,
        embeddings=embeddings,
        chunk_ids=np.array(chunk_ids),
        chunk_digest=np.array(chunk_digest),
        model=np.array(MODEL_NAME),
        cache_version=np.array(CACHE_VERSION),
    )
    return embeddings


def embed_text(text):
    """Embed a single string, e.g. the user's question."""
    if not text.strip():
        raise ValueError("Text to embed must not be empty.")
    return _get_model().encode(text)


_WORD_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text):
    """Lowercase alphanumeric words; keeps numbers like '2026' and 'week3'."""
    return _WORD_RE.findall(text.lower())


class BM25Index:
    """BM25 keyword index over the chunks, built once at startup.

    BM25 rewards chunks containing the question's exact words, damped by
    how common each word is across chunks (IDF) and by chunk length.
    """

    def __init__(self, chunks, k1=1.5, b=0.75):
        if not chunks:
            raise ValueError("No chunks to index.")

        self.k1 = k1
        self.b = b
        self.docs = [_tokenize(chunk["text"]) for chunk in chunks]
        self.avg_len = max(sum(map(len, self.docs)) / len(self.docs), 1.0)

        # Document frequency per term, used by the IDF part of BM25.
        doc_freq = Counter(term for doc in self.docs for term in set(doc))
        n = len(self.docs)
        self.idf = {
            term: math.log(1 + (n - freq + 0.5) / (freq + 0.5))
            for term, freq in doc_freq.items()
        }

    def scores(self, question):
        """Return the BM25 score of every chunk for the question."""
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
                        self.idf[term] * tf * (self.k1 + 1) / (tf + length_norm)
                    )

        return scores


def _minmax(scores):
    """Scale scores to [0, 1] so semantic and lexical scores mix fairly."""
    low = float(scores.min())
    high = float(scores.max())
    if high - low < 1e-9:
        return np.zeros_like(scores)
    return (scores - low) / (high - low)


def search(question, chunks, embeddings, k=5, bm25=None, alpha=0.6):
    """Return the top-k chunks by hybrid semantic + keyword score.

    `embeddings` are unit-normalized by embed_chunks(), so the dot product
    with a normalized question vector equals cosine similarity.
    `alpha` weights the semantic score against the BM25 score (0..1).
    """
    if not question.strip():
        raise ValueError("A question is required.")
    if not chunks:
        raise ValueError("No chunks available for search.")
    if k <= 0:
        raise ValueError("k must be greater than 0.")
    if len(embeddings) != len(chunks):
        raise ValueError("Embeddings do not match the number of chunks.")
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be between 0 and 1.")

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
