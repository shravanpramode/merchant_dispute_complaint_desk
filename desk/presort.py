"""Pre-sort: a free, code-only first guess at the case type, made from the structured fields alone.

Why it exists: the AI triage agent costs money per case, so before any AI runs, the queue would show no type and no
deadline. The pre-sort reads fields the PSP or bank already sends (source, channel, rail, reason code, complaint type,
mandate type) and picks a type, then the deadline engine computes the clock in code. When the AI triage runs later,
its answer replaces the pre-sort, and the two are compared (a disagreement is a signal for a person to look).

It is a baseline, not the product's brain: it cannot read free text well, so cases that arrive as plain messages
(an email, a chat) get a low-confidence guess or none. Prototype on synthetic data; no production users.
"""
from __future__ import annotations

import json
import re
import sqlite3

from desk import evidence, rules_engine

FRAUD_WORDS = re.compile(r"never made|someone (has )?used|unauthori[sz]ed|not me|fraud|hacked|stolen", re.I)
FRAUD_CODES = {"10.4", "4837"}
NAD_CODES = {"13.3"}


def _guess(conn: sqlite3.Connection, case: sqlite3.Row) -> tuple[str | None, str, str]:
    """Return (case_type, confidence, reason)."""
    intake = json.loads(case["intake_json"])
    txn = conn.execute("SELECT * FROM transactions WHERE id=?", (case["txn_id"],)).fetchone() if case["txn_id"] else None
    rail = txn["rail"] if txn else None
    mandate = None
    if txn and txn["mandate_id"]:
        mandate = conn.execute("SELECT * FROM mandates WHERE id=?", (txn["mandate_id"],)).fetchone()
    mtype = mandate["type"] if mandate else None
    src, ctype = case["source"], intake.get("complaint_type")
    code, label = intake.get("reason_code"), (intake.get("reason_label") or "").lower()
    text = intake.get("text") or intake.get("message") or ""

    if src == "pre_dispute_alert":
        return "N", "high", "Pre-dispute alert from the card bank"
    if mtype == "agent":
        if ctype == "DUPLICATE_DEBIT":
            return "I3", "high", "AI-agent payment, duplicate-debit complaint"
        chk = evidence.mandate_checks(conn, mandate, txn)
        outside = (chk.get("over_per_payment_cap") or chk.get("over_total_cap") or chk.get("merchant_on_allowlist") is False
                   or chk.get("guard_decision") == "BLOCK" or not chk.get("guard_check_logged", True)
                   or bool(chk.get("guard_checks_skipped")))
        if outside:
            return "I2", "high", "AI-agent payment that the code checks show was outside the mandate"
        return "I1", "medium", "AI-agent payment inside the mandate (whether the choice was poor needs reading)"
    if src == "chargeback_notice":
        if mtype == "card_emandate" or code == "13.2":
            return "G", "high", "Chargeback on a saved-card subscription (card e-mandate)"
        if code in FRAUD_CODES or "fraud" in label:
            return "E", "high", f"Chargeback with a card-absent fraud reason ({code or 'PSP label'})"
        if code in NAD_CODES or code == "4853" or "not as described" in label:
            return "F", "high", f"Chargeback with a not-as-described reason ({code or 'PSP label'})"
        return None, "low", "Chargeback with a reason the pre-sort doesn't know"
    if src == "mandate_complaint":
        return {"autopay": ("G", "high", "UPI AutoPay mandate complaint"), "reserve_pay": ("H", "high", "UPI Reserve Pay complaint"),
                "enach": ("M", "high", "eNACH debit dispute")}.get(mtype, (None, "low", "Mandate complaint without a mandate record"))
    if FRAUD_WORDS.search(text):
        return "D", "medium", "Customer's words suggest an unauthorized payment: goes to the fraud lane"
    if src == "psp_webhook" or (txn and txn["status"] == "DEBITED_NO_CONFIRMATION"):
        return {"NETBANKING": ("K", "high", "Net banking debit with no order"), "WALLET": ("L", "high", "Wallet debit with no order"),
                "UPI": ("A", "high", "UPI debit with no order")}.get(rail, (None, "low", "Failed-payment event on an unknown rail"))
    if txn and txn["status"] == "DEBITED_NOT_CREDITED" and txn["upi_flow"] == "P2P":
        return "B", "high", "UPI transfer debited but not credited"
    if txn and conn.execute("SELECT 1 FROM refunds WHERE txn_id=?", (txn["id"],)).fetchone():
        return "J", "medium", "A refund exists for this payment and the customer is chasing it"
    if src == "udir_complaint":
        return "C", "high", f"UPI complaint (UDIR): {ctype or 'type not given'}"
    return None, "low", "Not enough structured fields: needs the AI triage or a person"


def presort(conn: sqlite3.Connection, case_id: str, save: bool = False) -> dict:
    case = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    if case is None:
        return {"error": f"No case {case_id}"}
    ctype, conf, why = _guess(conn, case)
    out = {"case_type": ctype, "confidence": conf, "reason": why, "by": "code pre-sort (not AI)"}
    if ctype:
        clock = rules_engine.compute_clock(conn, case_id, ctype)
        out.update({"rule_id": clock.rule_id, "due_at": clock.due_at, "rule_status": clock.rule_status,
                    "needs_human": clock.needs_human, "flags": clock.flags})
    else:
        out.update({"rule_id": None, "due_at": None, "rule_status": None, "needs_human": True, "flags": ["presort_unknown"]})
    if save:
        conn.execute("UPDATE cases SET presort_json=? WHERE id=?", (json.dumps(out), case_id))
    return out


def presort_all(conn: sqlite3.Connection) -> dict:
    """Pre-sort every case that has not been triaged. Returns counts for the init script."""
    n = unknown = 0
    for r in conn.execute("SELECT id FROM cases").fetchall():
        out = presort(conn, r["id"], save=True)
        n += 1
        unknown += out["case_type"] is None
    return {"presorted": n, "unknown": unknown}
