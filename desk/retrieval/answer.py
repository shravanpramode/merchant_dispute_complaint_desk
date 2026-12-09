"""The answer step, shared by all three search methods, so they are compared fairly.

Rules it must follow (decision D8):
- answer only from the rules that search found; nothing from the model's memory;
- cite a rule ID for every answer, and say "not found" when the rules do not answer the question;
- label confidence: Explicit (a rule says it), Implied (follows from a rule) or Not found.
Code double-checks the model: an answer with no valid citation is replaced by "not found", and any cited
rule still flagged verify is shown with its ⚠ verify warning.
"""
from __future__ import annotations

import time

from desk.retrieval import hybrid, keyword, llm, tree
from desk.retrieval.corpus import rules_by_id

METHODS = {"keyword": keyword.search, "hybrid": hybrid.search, "tree": tree.search}
DEFAULT_METHOD = "hybrid"  # set from the measured comparison; see docs/retrieval_decision.md
NOT_FOUND = "Not found in the rules library. Nothing in the desk's rules table answers this, so the desk will not guess."

SYSTEM = """You answer questions for a merchant's payment-operations team in India, using only the rule excerpts given.
- Use only the excerpts. Never add facts, numbers or deadlines from memory.
- List in cited_rule_ids every rule your answer relies on or mentions, and only those.
- confidence: "Explicit" if an excerpt states the answer; "Implied" if it follows from an excerpt without being stated;
  "Not found" if the excerpts do not answer the question. For "Not found", say so in one sentence and cite nothing.
- If a cited rule has status="verify", say that its value still needs checking against the primary source.
- Write two to four plain sentences in US English. Explain a payments term briefly the first time you use it."""


def _excerpts(ids: list[str]) -> str:
    rules = rules_by_id()
    return "\n".join(f'<rule id="{i}" status="{rules[i].status}">{rules[i].text}</rule>' for i in ids)


def ask(question: str, method: str = DEFAULT_METHOD, model: str = "haiku") -> dict:
    question = question.strip()[:500]
    t0 = time.perf_counter()
    if method == "hybrid" and not hybrid.available():
        method = "keyword"  # the embedding model is missing on this machine: fall back to the free keyword method
    found = METHODS[method](question)
    search_ms = round((time.perf_counter() - t0) * 1000)
    ids = found["rule_ids"]
    out = {"question": question, "method": method, "retrieved": ids, "path": found.get("path"),
           "search_ms": search_ms, "search_cost_usd": found["cost_usd"]}
    if not ids:
        return out | {"answer": NOT_FOUND, "confidence": "Not found", "citations": [], "answer_ms": 0,
                      "answer_cost_usd": 0.0, "cost_usd": found["cost_usd"], "blocked": False, "model": None}
    data, stats = llm.call(SYSTEM, f"Question: {question}\n\nRule excerpts:\n{_excerpts(ids)}", {
        "type": "object", "additionalProperties": False, "required": ["answer", "cited_rule_ids", "confidence"],
        "properties": {
            "answer": {"type": "string"},
            "cited_rule_ids": {"type": "array", "items": {"type": "string", "enum": ids}},
            "confidence": {"type": "string", "enum": ["Explicit", "Implied", "Not found"]},
        },
    }, model=model)
    data = data or {"answer": NOT_FOUND, "cited_rule_ids": [], "confidence": "Not found"}
    cited = [i for i in dict.fromkeys(data.get("cited_rule_ids") or []) if i in ids]
    blocked = data["confidence"] != "Not found" and not cited  # an uncited answer is never shown
    if blocked or data["confidence"] == "Not found":
        answer, confidence, cited = (NOT_FOUND if blocked else data["answer"]), "Not found", []
    else:
        answer, confidence = data["answer"], data["confidence"]
    rules = rules_by_id()
    citations = [{"id": i, "title": rules[i].title, "status": rules[i].status, "source_name": rules[i].source_name,
                  "source_url": rules[i].source_url, "citation": rules[i].citation} for i in cited]
    return out | {"answer": answer, "confidence": confidence, "citations": citations, "blocked": blocked,
                  "answer_ms": stats["ms"], "answer_cost_usd": stats["cost_usd"], "model": stats["model"],
                  "cost_usd": found["cost_usd"] + stats["cost_usd"]}
