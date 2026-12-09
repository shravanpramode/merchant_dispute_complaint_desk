"""Method 3, tree-style ("vectorless") search: the AI reads the rules library like a table of contents.

Step 1: it sees the six source families (one line each) and picks one or two.
Step 2: it sees the rules inside them (ID, title, source) and picks up to three, or none.
No embeddings and no keyword index; the path it took is kept, so the choice can be explained.
It costs two small AI calls per question, where the other two methods cost nothing to search.
"""
from __future__ import annotations

from desk.retrieval import llm
from desk.retrieval.corpus import tree

SYSTEM_1 = ("You help find rules in a payments rules library for a merchant's dispute desk in India. "
            "You see the library's top-level sections. Pick the one or two sections most likely to hold the rule "
            "that answers the question. If no section could hold it, pick none.")
SYSTEM_2 = ("You help find rules in a payments rules library for a merchant's dispute desk in India. "
            "You see the rules inside the sections chosen so far. Pick up to three rules that answer the question, "
            "most relevant first. If none of them answers it, pick none. Do not pick a rule just because it is related.")


def search(question: str, k: int = 3, model: str = "haiku") -> dict:
    fams = tree()
    toc = "\n".join(f"- {f['id']}: {f['label']}" for f in fams)
    pick1, s1 = llm.call(SYSTEM_1, f"Question: {question}\n\nSections:\n{toc}", {
        "type": "object", "additionalProperties": False, "required": ["section_ids"],
        "properties": {"section_ids": {"type": "array", "items": {"type": "string", "enum": [f["id"] for f in fams]}}},
    }, model=model)
    chosen = [f for f in fams if f["id"] in ((pick1 or {}).get("section_ids") or [])][:2]
    steps = [s1]
    rule_ids: list[str] = []
    if chosen:
        listing, shown = [], []
        for f in chosen:
            listing.append(f"Section {f['id']}: {f['label']}")
            for d in f["documents"]:
                for r in d["rules"]:
                    listing.append(f"  - {r.id}: {r.title} (source: {d['name']})")
                    shown.append(r.id)
        pick2, s2 = llm.call(SYSTEM_2, f"Question: {question}\n\nRules:\n" + "\n".join(listing), {
            "type": "object", "additionalProperties": False, "required": ["rule_ids"],
            "properties": {"rule_ids": {"type": "array", "items": {"type": "string", "enum": shown}}},
        }, model=model)
        steps.append(s2)
        rule_ids = list(dict.fromkeys((pick2 or {}).get("rule_ids") or []))[:k]
    return {"method": "tree", "rule_ids": rule_ids, "scores": None,
            "cost_usd": sum(s["cost_usd"] for s in steps), "llm_ms": sum(s["ms"] for s in steps),
            "path": [f["id"] for f in chosen]}
