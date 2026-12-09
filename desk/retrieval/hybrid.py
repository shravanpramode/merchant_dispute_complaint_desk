"""Method 2, the HelloPM hybrid: 0.7 x meaning match + 0.3 x keyword match.

The meaning match comes from embeddings: a small open model turns each chunk and the question into a list of
384 numbers, and chunks whose numbers point the same way as the question's are close in meaning, even with no
shared words. The model (BAAI/bge-small-en-v1.5, about 70 MB) runs on this computer: no account, no cost.
Both scores are rescaled to 0..1 for each question before they are mixed.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from desk import config
from desk.retrieval import keyword
from desk.retrieval.corpus import load_chunks

MODEL = "BAAI/bge-small-en-v1.5"
MEANING_WEIGHT, KEYWORD_WEIGHT = 0.7, 0.3


@lru_cache(maxsize=1)
def _model():
    from fastembed import TextEmbedding  # imported here so the rest of the desk runs without it
    return TextEmbedding(MODEL, cache_dir=str(config.ROOT / ".cache" / "fastembed"))


@lru_cache(maxsize=1)
def _chunk_vectors() -> np.ndarray:
    return np.array(list(_model().embed([c.text for c in load_chunks()])))


def _rescale(x: np.ndarray) -> np.ndarray:
    span = x.max() - x.min()
    return (x - x.min()) / span if span > 0 else np.zeros_like(x)


def available() -> bool:
    try:
        import fastembed  # noqa: F401
        return True
    except ImportError:
        return False


def warm_up() -> None:
    """Loads the model and embeds the corpus once, so timings measure searching, not start-up."""
    _chunk_vectors()


def search(question: str, k: int = 5) -> dict:
    q = np.array(list(_model().query_embed([question]))[0])
    vectors = _chunk_vectors()
    meaning = vectors @ q / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(q))
    words = np.array(keyword.chunk_scores(question))
    mixed = MEANING_WEIGHT * _rescale(meaning) + KEYWORD_WEIGHT * _rescale(words)
    hits = keyword.rank_rules(list(mixed), k)
    return {"method": "hybrid", "rule_ids": [r for r, _ in hits], "scores": [round(float(s), 3) for _, s in hits],
            "cost_usd": 0.0, "path": None}
