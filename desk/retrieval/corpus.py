"""The rules corpus: the text that retrieval searches, built from data/rules.csv.

The rulebooks themselves are copyrighted, so the corpus is the rules table's own words (title, value,
plain summary, citation and notes), not rulebook text. Each rule keeps its ID, source and verify status,
so every answer can cite the rule it came from.

Two shapes are built from the same text:
- chunks (500 characters, 100 overlapping) for keyword and hybrid search;
- a tree (source family -> source document -> rule) for tree-style search.
`python -m desk.retrieval.corpus` also writes data/corpus/*.md, one readable file per source family.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from functools import lru_cache

from desk import config

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# Top level of the tree: each rule's source falls into one family (checked in this order).
FAMILIES = [
    ("rbi", "RBI rules: failed-payment reversal deadlines (TAT) for UPI, IMPS, ATM, online cards, wallets and NACH; e-mandates (AutoPay); customer liability for fraud",
     lambda r: r["source_name"].startswith("RBI") or r["id"] in {"R-NACH-REVOKED"}),
    ("upi", "NPCI and UPI: UDIR complaints, UPI chargebacks, Reserve Pay, UPI Circle and eNACH",
     lambda r: any(k in r["source_name"] for k in ("UDIR", "Angel One", "Reserve Pay", "NPCI NACH", "UPI Circle", "NPCI press"))),
    ("visa", "Visa rules: reason codes 10.4, 13.2, 13.3, day counting, AI-agent payments and Compelling Evidence",
     lambda r: r["source_name"].startswith("Visa")),
    ("mastercard", "Mastercard Chargeback Guide: reason codes 4837 and 4853",
     lambda r: r["source_name"].startswith("Mastercard")),
    ("policy", "Desk and merchant policy: fraud routing, refund promises, card EMI cancellation, net banking working deadline",
     lambda r: any(k in r["source_name"].lower() for k in ("policy", "working assumption"))),
    ("cards_other", "Other card rules: RuPay chargebacks, PSP respond-by dates, pre-dispute alerts, dispute-ratio monitoring (Visa VAMP, Mastercard ECM), Amex agent protection",
     lambda r: True),
]


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    status: str          # checked | verify | policy
    source_name: str
    source_url: str
    citation: str
    family: str
    text: str            # the searchable text of the rule

    @property
    def one_line(self) -> str:
        return self.title


@dataclass(frozen=True)
class Chunk:
    rule_id: str
    n: int
    text: str


def _rule_text(r: dict) -> str:
    parts = [f"[{r['id']}] {r['title']}.", f"Rule: {r['value']}", f"In plain words: {r['plain_summary']}"]
    if r.get("reason_codes"):
        parts.append(f"Reason codes: {r['reason_codes'].replace('|', ', ')}.")
    if r.get("rails"):
        parts.append(f"Payment types: {r['rails'].replace('|', ', ')}.")
    parts.append(f"Source: {r['source_name']}. Citation: {r['citation']}")
    if r.get("notes"):
        parts.append(f"Notes: {r['notes']}")
    return " ".join(p.strip() for p in parts if p.strip())


def _family(r: dict) -> str:
    for fid, _, match in FAMILIES:
        if match(r):
            return fid
    return "policy"


@lru_cache(maxsize=1)
def load_rules() -> tuple[Rule, ...]:
    with open(config.ROOT / "data" / "rules.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return tuple(Rule(id=r["id"], title=r["title"], status=r["status"], source_name=r["source_name"],
                      source_url=r["source_url"], citation=r["citation"], family=_family(r), text=_rule_text(r))
                 for r in rows)


def rules_by_id() -> dict[str, Rule]:
    return {r.id: r for r in load_rules()}


def _split(text: str) -> list[str]:
    """500-character windows with 100 characters of overlap, cut at a space where possible."""
    out, start = [], 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            space = text.rfind(" ", start + CHUNK_SIZE - 80, end)
            end = space if space > start else end
        out.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - CHUNK_OVERLAP, start + 1)
    return out


@lru_cache(maxsize=1)
def load_chunks() -> tuple[Chunk, ...]:
    """Chunks per rule. Each chunk after the first repeats the rule's ID and title, so it still says what it is."""
    chunks = []
    for r in load_rules():
        for i, piece in enumerate(_split(r.text)):
            text = piece if i == 0 else f"[{r.id}] {r.title}. ... {piece}"
            chunks.append(Chunk(rule_id=r.id, n=i, text=text))
    return tuple(chunks)


def tree() -> list[dict]:
    """family -> source document -> rules, each with a one-line label."""
    out = []
    for fid, label, _ in FAMILIES:
        docs: dict[str, list[Rule]] = {}
        for r in load_rules():
            if r.family == fid:
                docs.setdefault(r.source_name, []).append(r)
        if docs:
            out.append({"id": fid, "label": label,
                        "documents": [{"name": name, "rules": rules} for name, rules in docs.items()]})
    return out


TOKEN = re.compile(r"[a-z0-9]+(?:[.+][a-z0-9]+)*")
STOP = set("a an the of to for and or in on at by is are was be it its this that with as from if when what which who how "
           "do does did can my our we i you they their there than then not no".split())


def tokens(text: str) -> list[str]:
    """Lowercase words; keeps '10.4', 't+5' and '4837' whole so exact rule words still match."""
    return [t for t in TOKEN.findall(text.lower()) if t not in STOP]


def write_corpus_files() -> list[str]:
    """data/corpus/<family>.md: the corpus in readable form (generated; edit data/rules.csv instead)."""
    folder = config.ROOT / "data" / "corpus"
    folder.mkdir(exist_ok=True)
    written = []
    for fam in tree():
        lines = [f"# {fam['label']}", "", "_Generated from data/rules.csv by desk/retrieval/corpus.py. Do not edit by hand._", ""]
        for doc in fam["documents"]:
            lines += [f"## {doc['name']}", ""]
            for r in doc["rules"]:
                flag = " ⚠ verify" if r.status == "verify" else ""
                lines += [f"### {r.id}: {r.title}{flag}", "", r.text, ""]
        path = folder / f"{fam['id']}.md"
        path.write_text("\n".join(lines), encoding="utf-8")
        written.append(path.name)
    return written


if __name__ == "__main__":
    print("rules:", len(load_rules()), "chunks:", len(load_chunks()))
    for fam in tree():
        print(f"  {fam['id']}: {sum(len(d['rules']) for d in fam['documents'])} rules in {len(fam['documents'])} source documents")
    print("wrote", ", ".join(write_corpus_files()))
