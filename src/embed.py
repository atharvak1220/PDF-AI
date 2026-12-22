"""Embed chunks with sentence-transformers and search by cosine similarity."""

from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
CACHE_PATH = Path(__file__).resolve().parents[1] / "data" / "embeddings.npz"

_model = None


def _get_model():
    """Load the sentence-transformers model once per run."""
    global _model
    if _model is None:
        try:
            _model = SentenceTransformer(MODEL_NAME)
        except Exception as error:
            raise RuntimeError(
                f"Could not load embedding model: {error}"
            ) from error
    return _model


def embed_chunks(chunks, cache_path=CACHE_PATH):
    """Embed every chunk and cache the vectors on disk.

    The cache is reused only if the model and chunk IDs match.
    """
    if not chunks:
        raise ValueError("No chunks to embed.")

    chunk_ids = [chunk["chunk_id"] for chunk in chunks]
    cache_path = Path(cache_path)

    try:
        with np.load(cache_path, allow_pickle=False) as data:
            if (
                str(data["model"]) == MODEL_NAME
                and data["chunk_ids"].tolist() == chunk_ids
            ):
                return data["embeddings"]
    except Exception:
        pass  # missing or invalid cache -> compute below

    embeddings = np.asarray(
        _get_model().encode([chunk["text"] for chunk in chunks]),
        dtype=np.float32,
    )
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        cache_path,
        embeddings=embeddings,
        chunk_ids=np.array(chunk_ids),
        model=np.array(MODEL_NAME),
    )
    return embeddings


def embed_text(text):
    """Embed a single string, e.g. a question."""
    if not text.strip():
        raise ValueError("Text to embed must not be empty.")
    return _get_model().encode(text)


def cosine_similarity(a, b):
    """Cosine similarity computed manually in NumPy (no library function)."""
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def search(question, chunks, embeddings, k=5):
    """Brute-force search: score every chunk and return the top k."""
    if not question.strip():
        raise ValueError("A question is required.")
    if not chunks:
        raise ValueError("No chunks available for search.")
    if k <= 0:
        raise ValueError("k must be greater than 0.")
    if len(embeddings) != len(chunks):
        raise ValueError("Embeddings do not match the number of chunks.")

    question_vector = embed_text(question)

    # Compute similarity against all chunks, then sort high-to-low.
    scores = [
        cosine_similarity(question_vector, vector) for vector in embeddings
    ]
    order = np.argsort(scores)[::-1][:k]
    return [(scores[index], chunks[index]) for index in order]
