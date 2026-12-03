"""Intake: turn an incoming complaint (a helpdesk ticket, a UDIR complaint, a form) into a case, exactly once.

Plain-language terms:
- Idempotency key: a unique label the sender attaches to a request. If the same request arrives twice (a retry, a
  double-click, an n8n re-run), the desk returns the first answer instead of opening a second case.
- Statement name (descriptor): the short merchant name printed on a bank or card statement. It often differs from the
  shop's brand, and "I don't recognize this charge" complaints frequently come from that gap.

Prototype on synthetic data; no production users.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import timedelta

from desk import config, presort

SOURCES = ("support_ticket", "udir_complaint", "mandate_complaint", "chargeback_notice", "pre_dispute_alert")
DONT_RECOGNIZE = re.compile(r"(don'?t|do not|didn'?t|did not|can'?t|cannot) recogni[sz]e|unknown (charge|merchant|debit)|"
                            r"what is this (charge|debit)|unrecogni[sz]ed|no idea what this", re.I)


def recognition_check(conn: sqlite3.Connection, case_id: str) -> dict:
    """Flags 'I don't recognize this charge' complaints and shows the statement name the customer saw."""
    case = conn.execute("SELECT c.*, m.name AS mname, m.statement_descriptor FROM cases c LEFT JOIN merchants m ON m.id=c.merchant_id "
                        "WHERE c.id=?", (case_id,)).fetchone()
    if case is None:
        return {"error": f"No case {case_id}"}
    intake = json.loads(case["intake_json"])
    text = intake.get("text") or intake.get("message") or ""
    flagged = bool(DONT_RECOGNIZE.search(text)) or intake.get("complaint_type") == "UNRECOGNIZED_MERCHANT"
    out = {"flag": flagged, "merchant_name": case["mname"], "statement_descriptor": case["statement_descriptor"]}
    if flagged:
        out["hint"] = (f"The customer's statement shows “{case['statement_descriptor']}”, not “{case['mname']}”. Before treating this as "
                       "fraud, check whether they simply didn't connect the two (earlier orders, same device, delivery proof).")
    return out


def _hash(body: dict) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def create_case(conn: sqlite3.Connection, body: dict, idem_key: str, endpoint: str = "POST /v1/cases") -> tuple[int, dict]:
    """Returns (http_status, response). 201 created, 200 repeat of an earlier request, 409 key reused with a different body."""
    seen = conn.execute("SELECT * FROM idempotency_keys WHERE key=?", (idem_key,)).fetchone()
    if seen:
        if seen["request_hash"] != _hash(body):
            return 409, {"error": "conflict", "message": "This Idempotency-Key was already used with a different request body."}
        return 200, {**json.loads(seen["response_json"]), "repeat": True, "note": "Same request seen before; no new case created."}
    if body.get("source") not in SOURCES:
        return 422, {"error": "bad_request", "message": f"source must be one of {list(SOURCES)}"}
    if not (body.get("text") or "").strip():
        return 422, {"error": "bad_request", "message": "text (what the customer said) is required."}
    txn = None
    if body.get("txn_ref"):
        txn = conn.execute("SELECT * FROM transactions WHERE rrn=?", (body["txn_ref"],)).fetchone()
    now = config.now()
    n = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0] + 1
    case_id = f"C-{n:04d}"
    while conn.execute("SELECT 1 FROM cases WHERE id=?", (case_id,)).fetchone():
        n += 1
        case_id = f"C-{n:04d}"
    intake = {k: v for k, v in body.items() if v is not None}
    amount = body.get("amount_paise") or (txn["amount_paise"] if txn else None)
    conn.execute("INSERT INTO cases (id, source, intake_json, txn_id, merchant_id, psp_id, customer_token, amount_paise, received_at, "
                 "status, idempotency_key, retain_until, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (case_id, body["source"], json.dumps(intake), txn["id"] if txn else None, txn["merchant_id"] if txn else body.get("merchant_id"),
                  txn["psp_id"] if txn else body.get("psp_id"), txn["customer_token"] if txn else body.get("customer_token"), amount,
                  config.iso(now), "NEW", f"idem:{idem_key}", config.iso(now + timedelta(days=180)), config.iso(now)))
    pre = presort.presort(conn, case_id, save=True)
    rec = recognition_check(conn, case_id)
    resp = {"result": "CREATED", "case_id": case_id, "matched_transaction": bool(txn), "presort": pre,
            "dont_recognize": rec["flag"]}
    if not txn:
        resp["note"] = "No transaction matched txn_ref, so the case waits for a person to link it."
    conn.execute("INSERT INTO idempotency_keys (key, endpoint, request_hash, response_json, created_at) VALUES (?,?,?,?,?)",
                 (idem_key, endpoint, _hash(body), json.dumps(resp), config.iso(now)))
    conn.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
                 (config.iso(now), f"intake:{body.get('channel') or body['source']}", "create_case", case_id, "CREATED",
                  json.dumps({"idempotency_key": idem_key})))
    return 201, resp
