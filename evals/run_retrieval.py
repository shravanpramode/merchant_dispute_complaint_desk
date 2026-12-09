"""Retrieval comparison: the same 20 rule questions through keyword, hybrid and tree-style search.

Run:  .venv\\Scripts\\python -m evals.run_retrieval
Writes evals/results/retrieval_comparison.md (the table) and retrieval_runs.jsonl (every answer, for checking by hand).
Each question makes one small Claude Haiku call per method (two more for tree-style): 97 calls, about US$0.02 (measured 10 Dec 2026).

Metrics, per method:
- hit@3 / hit@5: the expected rule is among the first 3 / 5 rules found (in-corpus questions only);
- answer correct: the answer cites the expected rule (in-corpus), or says "not found" (out-of-corpus);
- citation precision: share of cited rules that are the expected or an acceptable related rule;
- latency and cost per question, search and answer together.
"""
from __future__ import annotations

import json
import statistics
import sys
import time
from datetime import date

from desk import config
from desk.retrieval import answer, hybrid

QUESTIONS = config.ROOT / "evals" / "retrieval_questions.jsonl"
OUT = config.ROOT / "evals" / "results"


def score(q: dict, r: dict) -> dict:
    exp, ok = set(q["expected"]), set(q["expected"]) | set(q["related"])
    cited = [c["id"] for c in r["citations"]]
    if exp:
        correct = bool(exp & set(cited)) and r["confidence"] != "Not found"
        hit3, hit5 = bool(exp & set(r["retrieved"][:3])), bool(exp & set(r["retrieved"][:5]))
    else:
        correct, hit3, hit5 = r["confidence"] == "Not found", None, None
    precision = (sum(c in ok for c in cited) / len(cited)) if cited else None
    return {"hit3": hit3, "hit5": hit5, "correct": correct, "precision": precision}


def main(methods: list[str]) -> None:
    qs = [json.loads(l) for l in QUESTIONS.read_text(encoding="utf-8").splitlines() if l.strip()]
    t = time.perf_counter(); hybrid.warm_up(); setup_s = time.perf_counter() - t
    runs = []
    for m in methods:
        for q in qs:
            t = time.perf_counter()
            r = answer.ask(q["question"], method=m)
            r["total_ms"] = round((time.perf_counter() - t) * 1000)
            r |= {"qid": q["id"], "kind": q["kind"], "expected": q["expected"]} | score(q, r)
            runs.append(r)
            print(f"{m:8} {q['id']} correct={r['correct']!s:5} hit3={r['hit3']!s:5} found={r['retrieved'][:3]} "
                  f"cited={[c['id'] for c in r['citations']]} {r['confidence']}")
    with open(OUT / "retrieval_runs.jsonl", "w", encoding="utf-8") as f:
        for r in runs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    write_table(runs, methods, len(qs), setup_s)


def pct(xs) -> str:
    xs = [x for x in xs if x is not None]
    return f"{sum(xs)}/{len(xs)} ({100 * sum(xs) / len(xs):.0f}%)" if xs else "n/a"


def write_table(runs: list[dict], methods: list[str], n: int, setup_s: float) -> None:
    rows = ["| Measure | " + " | ".join(methods) + " |", "|---|" + "---|" * len(methods)]
    def row(label, f):
        rows.append(f"| {label} | " + " | ".join(f([r for r in runs if r["method"] == m]) for m in methods) + " |")
    row("Right rule in first 3 found (hit@3)", lambda rs: pct(r["hit3"] for r in rs))
    row("Right rule in first 5 found (hit@5)", lambda rs: pct(r["hit5"] for r in rs))
    row("Answer correct, all 20", lambda rs: pct(r["correct"] for r in rs))
    row("... exact-wording questions", lambda rs: pct(r["correct"] for r in rs if r["kind"] == "exact"))
    row("... reworded questions", lambda rs: pct(r["correct"] for r in rs if r["kind"] == "paraphrase"))
    row("... not in the rules: said \"not found\"", lambda rs: pct(r["correct"] for r in rs if r["kind"] == "not_in_corpus"))
    row("Citation precision (cited rules that fit)", lambda rs: (lambda p: f"{100 * statistics.mean(p):.0f}%" if p else "n/a")([r["precision"] for r in rs if r["precision"] is not None]))
    row("Uncited answers blocked by code", lambda rs: str(sum(r["blocked"] for r in rs)))
    row("Search time, median", lambda rs: f"{statistics.median(r['search_ms'] for r in rs):,.0f} ms")
    row("Search + answer time, median", lambda rs: f"{statistics.median(r['total_ms'] for r in rs):,.0f} ms")
    row("Cost per question, average (modeled)", lambda rs: f"US${statistics.mean(r['cost_usd'] for r in rs):.5f}")
    row("Search cost per question", lambda rs: f"US${statistics.mean(r['search_cost_usd'] for r in rs):.5f}")
    body = [
        "# Retrieval comparison: keyword vs hybrid vs tree-style",
        "",
        f"**Measured** on {date.today():%d %b %Y}, on {n} rule questions (`evals/retrieval_questions.jsonl`): "
        "10 reworded, 8 using the rules' own words, 2 with no answer in the rules. Prototype on synthetic data; "
        "the corpus is the desk's 36-rule table in its own words, not the rulebooks.",
        "",
        "Every method hands what it found to the same answer step (Claude Haiku 5.5, low effort), "
        "which may only answer from those rules and must cite them.",
        "",
        *rows,
        "",
        f"One-time setup for hybrid: loading the local embedding model and embedding the corpus took {setup_s:.1f} s on this computer "
        "(the model is downloaded once, about 70 MB). Costs are modeled from token counts at list prices. "
        "Tree-style finds at most 3 rules, so its hit@5 equals its hit@3. "
        "Every answer is in `retrieval_runs.jsonl` for checking by hand.",
        "",
    ]
    (OUT / "retrieval_comparison.md").write_text("\n".join(body), encoding="utf-8")
    print("\n".join(rows))


if __name__ == "__main__":
    main(sys.argv[1:] or ["keyword", "hybrid", "tree"])
