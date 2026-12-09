"""Method 1, the baseline: BM25 keyword ranking over the chunks.

BM25 scores a chunk higher when it contains the question's words, especially rare ones ("4837", "T+5").
It is fast and free, but it misses a rule when the question uses different words ("money back" vs "refund").
"""
from __future__ import annotations

from functools import lru_cache

from rank_bm25 import BM25Okapi

from desk.retrieval.corpus import load_chunks, tokens


@lru_cache(maxsize=1)
def _index() -> BM25Okapi:
    return BM25Okapi([tokens(c.text) for c in load_chunks()])


def chunk_scores(question: str) -> list[float]:
    return list(_index().get_scores(tokens(question)))


def rank_rules(scores: list[float], k: int) -> list[tuple[str, float]]:
    """A rule's score is its best chunk's score; returns the top k rules."""
    best: dict[str, float] = {}
    for c, s in zip(load_chunks(), scores):
        best[c.rule_id] = max(best.get(c.rule_id, float("-inf")), s)
    return sorted(best.items(), key=lambda x: -x[1])[:k]


def search(question: str, k: int = 5) -> dict:
    hits = [(rid, s) for rid, s in rank_rules(chunk_scores(question), k) if s > 0]
    return {"method": "keyword", "rule_ids": [r for r, _ in hits], "scores": [round(s, 3) for _, s in hits],
            "cost_usd": 0.0, "path": None}
