"""One reason-code list across networks and PSPs.

Each card network and each PSP labels the same problem differently (Visa 10.4, Mastercard 4837, and a PSP's own text).
The desk maps them all to one short "unified code" in plain words, and keeps each original label beside it, so an ops
person sees one language and the PSP's own words at the same time.

PSP labels are fictional. Network codes for Visa and Mastercard are checked; RuPay codes and the UPI complaint categories
are flagged verify (UPI categories here are the synthetic data's labels until NPCI's list is checked).
Prototype on synthetic data; no production users.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from functools import lru_cache

from desk import config

PATH = config.DATA_DIR / "reason_codes.csv"


@lru_cache(maxsize=1)
def table() -> list[dict]:
    with PATH.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def lookup(rail: str | None, network: str | None = None, code: str | None = None, complaint_type: str | None = None,
           reason_label: str | None = None, case_type: str | None = None) -> dict | None:
    rows = table()
    if rail == "CARD":
        hits = [r for r in rows if r["network"] == (network or "") and code and r["code"] == code]
        if not hits and network == "RUPAY":  # RuPay codes not yet checked: match on the PSP's label and the case type
            word = "fraud" if "fraud" in (reason_label or "").lower() else "described" if "described" in (reason_label or "").lower() else None
            hits = [r for r in rows if r["network"] == "RUPAY" and word and word in r["plain_words"].lower() + r["unified_code"].lower()]
            if not hits and word == "described":
                hits = [r for r in rows if r["network"] == "RUPAY" and r["unified_code"] == "NOT_AS_DESCRIBED"]
        if len(hits) > 1 and case_type:
            hits = [r for r in hits if case_type in r["case_types"].split("|")] or hits
    else:
        hits = [r for r in rows if complaint_type and r["code"] == complaint_type]
    return dict(hits[0]) if hits else None


def for_case(conn: sqlite3.Connection, case_id: str) -> dict | None:
    case = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    if case is None:
        return None
    intake = json.loads(case["intake_json"])
    txn = conn.execute("SELECT rail, network FROM transactions WHERE id=?", (case["txn_id"],)).fetchone() if case["txn_id"] else None
    ctype = case["case_type"] or json.loads(case["presort_json"] or "{}").get("case_type")
    row = lookup(txn["rail"] if txn else None, intake.get("network") or (txn["network"] if txn else None), intake.get("reason_code"),
                 intake.get("complaint_type"), intake.get("reason_label"), ctype)
    if row is None:
        return None
    psp_label = row.get(f"{case['psp_id']}_label") if case["psp_id"] else None
    return {"unified_code": row["unified_code"], "plain_words": row["plain_words"], "network": row["network"] or None,
            "network_code": row["code"] or None, "psp_label": psp_label, "status": row["status"]}
