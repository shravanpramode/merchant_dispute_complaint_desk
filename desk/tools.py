"""The desk's six tools. One set of functions shared by the triage agent, the MCP server and the REST API.

Every tool reads records or computes facts; none moves money. Decisions that move money go through desk/gate.py.
"""
from __future__ import annotations

import json
import re
import sqlite3

from desk import evidence, rules_engine

CASE_TYPES = {
    "A": "UPI payment to a merchant: debited, but no order confirmation",
    "B": "UPI person-to-person transfer: debited, not credited",
    "C": "UDIR complaint (UPI complaint raised in the customer's app): not delivered, wrong amount or duplicate debit",
    "D": "Unauthorized or fraud claim: 'I never made this payment'",
    "E": "Card chargeback, card-absent fraud (Visa 10.4 / Mastercard 4837 / RuPay fraud)",
    "F": "Card chargeback, not as described (Visa 13.3 / Mastercard 4853 / RuPay); may be paid by card EMI",
    "G": "Mandate complaint on UPI AutoPay or a saved-card subscription (Visa 13.2 / Mastercard 4853): no pre-debit notice, debit after cancellation, or wrong amount",
    "H": "Reserve Pay complaint: debit beyond the blocked amount or after the block expired",
    "I1": "AI agent paid within its mandate, but made a poor choice (or the customer disputes it anyway)",
    "I2": "AI agent paid outside its mandate (over the cap, merchant not allowed, or spend guard skipped)",
    "I3": "Duplicate payment made by an AI agent",
    "J": "Refund promised by the merchant but delayed",
    "K": "Net banking payment: debited, but no order confirmation at the merchant",
    "L": "Wallet (prepaid instrument) payment: debited, but no order confirmation at the merchant",
    "M": "eNACH (bank-account auto-debit) dispute: debit after cancellation, wrong amount, or a valid debit",
    "N": "Pre-dispute alert from the card issuer: refund now to stop a chargeback, or reply with the order details",
}
RECOMMENDATIONS = ["REFUND", "ACCEPT", "FIGHT", "WAIT_AND_INFORM", "ROUTE_TO_FRAUD"]


def _case(conn, case_id):
    return conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()


def get_transaction(conn: sqlite3.Connection, case_id: str) -> dict:
    case = _case(conn, case_id)
    if not case:
        return {"error": f"No case {case_id}"}
    txn = conn.execute("SELECT * FROM transactions WHERE id=?", (case["txn_id"],)).fetchone() if case["txn_id"] else None
    merchant = conn.execute("SELECT name, category, refund_sla_days FROM merchants WHERE id=?", (case["merchant_id"],)).fetchone()
    out = {"case": {"id": case["id"], "source": case["source"], "received_at": case["received_at"], "amount_paise": case["amount_paise"],
                    "notice_respond_by": case["notice_respond_by"], "intake": json.loads(case["intake_json"])},
           "merchant": dict(merchant) if merchant else None,
           "transaction": {k: txn[k] for k in evidence.TXN_FIELDS} if txn else None}
    if txn:
        out["refunds"] = [dict(r) for r in conn.execute("SELECT * FROM refunds WHERE txn_id=?", (txn["id"],))]
    return out


def get_mandate(conn: sqlite3.Connection, case_id: str | None = None, mandate_id: str | None = None) -> dict:
    txn = None
    if case_id and not mandate_id:
        case = _case(conn, case_id)
        if not case:
            return {"error": f"No case {case_id}"}
        txn = conn.execute("SELECT * FROM transactions WHERE id=?", (case["txn_id"],)).fetchone() if case["txn_id"] else None
        mandate_id = txn["mandate_id"] if txn else None
    if not mandate_id:
        return {"mandate": None, "note": "This payment was not made under a mandate."}
    m = conn.execute("SELECT * FROM mandates WHERE id=?", (mandate_id,)).fetchone()
    if not m:
        return {"error": f"No mandate {mandate_id}"}
    out = {"mandate": {k: m[k] for k in m.keys() if k != "signature"}}
    if txn:
        out["checks_for_this_payment"] = evidence.mandate_checks(conn, m, txn)
    return out


def classify_case(conn: sqlite3.Connection, case_id: str) -> dict:
    """Returns the facts that decide the case type, plus the list of types. The agent makes the choice."""
    case = _case(conn, case_id)
    if not case:
        return {"error": f"No case {case_id}"}
    intake = json.loads(case["intake_json"])
    txn = conn.execute("SELECT * FROM transactions WHERE id=?", (case["txn_id"],)).fetchone() if case["txn_id"] else None
    mtype = None
    if txn and txn["mandate_id"]:
        mtype = conn.execute("SELECT type FROM mandates WHERE id=?", (txn["mandate_id"],)).fetchone()["type"]
    return {"facts": {"source": case["source"], "channel": intake.get("channel"), "complaint_type": intake.get("complaint_type"),
                      "network": intake.get("network"), "reason_code": intake.get("reason_code"),
                      "rail": txn["rail"] if txn else None, "upi_flow": txn["upi_flow"] if txn else None,
                      "transaction_status": txn["status"] if txn else None, "mandate_type": mtype,
                      "customer_text": intake.get("text") or intake.get("message")},
            "case_types": CASE_TYPES}


def check_deadline(conn: sqlite3.Connection, case_id: str, case_type: str) -> dict:
    return rules_engine.compute_clock(conn, case_id, case_type).to_dict()


def get_rule(conn: sqlite3.Connection, rule_id: str | None = None, query: str | None = None) -> dict:
    """Look up a rule by id, or by keywords (simple keyword match; the retrieval comparison replaces this on Day 2)."""
    cols = "id, role, title, value, citation, source_url, status, plain_summary"
    if rule_id:
        r = conn.execute(f"SELECT {cols} FROM rules WHERE id=?", (rule_id,)).fetchone()
        return {"rules": [dict(r)] if r else [], "note": None if r else f"No rule {rule_id}"}
    words = {w for w in re.findall(r"[a-z0-9.]+", (query or "").lower()) if len(w) > 2}
    scored = []
    for r in conn.execute(f"SELECT {cols} FROM rules"):
        text = f"{r['id']} {r['title']} {r['value']} {r['plain_summary']}".lower()
        s = sum(1 for w in words if w in text)
        if s:
            scored.append((s, dict(r)))
    return {"rules": [r for _, r in sorted(scored, key=lambda x: -x[0])[:3]]}


def build_packet(conn: sqlite3.Connection, case_id: str) -> dict:
    return evidence.build_pack(conn, case_id)


def _schema(props: dict, required: list | None = None) -> dict:
    return {"type": "object", "properties": props, "required": required or list(props), "additionalProperties": False}


CASE_ID = {"type": "string", "description": "Case id, for example C-0052"}
TOOL_SCHEMAS = [
    {"name": "classify_case", "description": "Facts that decide the case type (channel, rail, UPI flow, reason code, mandate type, customer text) and the list of case types. Call this first.",
     "input_schema": _schema({"case_id": CASE_ID})},
    {"name": "get_transaction", "description": "The case intake, the payment record, the merchant and any refund records.",
     "input_schema": _schema({"case_id": CASE_ID})},
    {"name": "get_mandate", "description": "The mandate (AutoPay, Reserve Pay or AI-agent permission) behind the payment, with code-run checks: signature, expiry, revocation, caps, allowlist, pre-debit notice, spend-guard log and hash chain.",
     "input_schema": _schema({"case_id": {"type": ["string", "null"]}, "mandate_id": {"type": ["string", "null"]}})},
    {"name": "check_deadline", "description": "Computes the governing deadline in code from the rules table, with its citation. You supply your chosen case type; rail, network and reason code are read from the records.",
     "input_schema": _schema({"case_id": CASE_ID, "case_type": {"type": "string", "enum": list(CASE_TYPES)}})},
    {"name": "get_rule", "description": "Looks up a rule by id or by keywords. Returns the rule text, citation and whether it is checked, still to verify, or merchant policy.",
     "input_schema": _schema({"rule_id": {"type": ["string", "null"]}, "query": {"type": ["string", "null"]}})},
    {"name": "build_packet", "description": "Builds the evidence pack: complaint, notice, payment, possible duplicates, orders and delivery proof, refunds, customer history (Compelling Evidence), mandate and mandate checks.",
     "input_schema": _schema({"case_id": CASE_ID})},
]


def run_tool(conn: sqlite3.Connection, name: str, args: dict) -> dict:
    fns = {"classify_case": classify_case, "get_transaction": get_transaction, "get_mandate": get_mandate,
           "check_deadline": check_deadline, "get_rule": get_rule, "build_packet": build_packet}
    if name not in fns:
        return {"error": f"Unknown tool {name}"}
    return fns[name](conn, **args)
