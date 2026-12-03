"""Evidence builder: gathers the records for one case into a single pack, and runs the mandate checks in code.

Plain-language terms:
- Mandate: the customer's standing permission (an AutoPay subscription, a Reserve Pay block, or an AI agent's spending rules).
- Spend guard: the check an agent platform should run before every payment (cap, allowlist, expiry and so on).
- Hash chain: each agent-log row stores a fingerprint of the row before it, so an edited row is detectable.
- Compelling Evidence 3.0: Visa lets a merchant beat a fraud claim by showing at least two earlier undisputed
  orders, 120 to 365 days old, that match the disputed one on device and IP.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import sqlite3
from datetime import datetime, timedelta

from desk import config

GUARD_CHECKS = ["mandate_valid", "not_expired", "allowlist", "category", "per_payment_cap", "total_cap", "duplicate_window"]
TXN_FIELDS = ["id", "rail", "upi_flow", "network", "amount_paise", "status", "credit_confirmed", "three_ds", "card_last4",
              "rrn", "device_id", "ip_hash", "login_id", "mandate_id", "cart_id", "idempotency_key", "created_at"]


def _dt(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s) if s else None


def _row(r: sqlite3.Row | None, fields: list[str] | None = None) -> dict | None:
    if r is None:
        return None
    return {k: r[k] for k in (fields or r.keys())}


def mandate_checks(conn: sqlite3.Connection, mandate: sqlite3.Row, txn: sqlite3.Row) -> dict:
    """Code-only checks of one payment against its mandate. Returns facts, never a recommendation."""
    core = json.dumps({k: mandate[k] for k in ("id", "type", "customer_token", "merchant_id", "agent_id", "scope_json",
                                               "per_payment_cap_paise", "total_cap_paise", "valid_from", "expires_at")}, sort_keys=True)
    expected_sig = "mock-hmac-sha256:" + hmac.new(config.MOCK_MANDATE_SIGNING_KEY, core.encode(), hashlib.sha256).hexdigest()
    paid_at = _dt(txn["created_at"])
    out: dict = {"signature_valid": hmac.compare_digest(expected_sig, mandate["signature"])}
    out["paid_before_valid_from"] = paid_at < _dt(mandate["valid_from"])
    out["paid_after_expiry"] = bool(mandate["expires_at"]) and paid_at > _dt(mandate["expires_at"])
    out["paid_after_revocation"] = bool(mandate["revoked_at"]) and paid_at > _dt(mandate["revoked_at"])
    cap = mandate["per_payment_cap_paise"]
    out["over_per_payment_cap"] = bool(cap) and txn["amount_paise"] > cap
    debits = conn.execute("SELECT id, amount_paise, created_at FROM transactions WHERE mandate_id=? AND status='SUCCESS' "
                          "AND created_at <= ? ORDER BY created_at", (mandate["id"], txn["created_at"])).fetchall()
    out["debits_so_far"] = len(debits)
    out["total_debited_paise"] = sum(d["amount_paise"] for d in debits)
    if mandate["total_cap_paise"]:
        out["over_total_cap"] = out["total_debited_paise"] > mandate["total_cap_paise"]
    scope = json.loads(mandate["scope_json"]) if mandate["scope_json"] else {}
    if "merchants_allowlist" in scope:
        out["merchant_on_allowlist"] = txn["merchant_id"] in scope["merchants_allowlist"]
    if mandate["type"] in ("autopay", "card_emandate"):  # RBI e-mandate rule (verify): notice at least 24 hours before each debit
        notices = [_dt(n["sent_at"]) for n in json.loads(mandate["notice_log_json"] or "[]")]
        out["pre_debit_notice_24h"] = any(timedelta(hours=24) <= paid_at - n <= timedelta(days=10) for n in notices)
    if mandate["type"] == "agent":
        log = conn.execute("SELECT * FROM agent_action_log WHERE mandate_id=? ORDER BY id", (mandate["id"],)).fetchall()
        prev, intact = "GENESIS", True
        for r in log:
            rec = {k: r[k] for k in ("mandate_id", "ts", "step", "cart_id", "payload_json", "decision", "reason")}
            h = hashlib.sha256((prev + json.dumps(rec, sort_keys=True)).encode()).hexdigest()
            intact &= r["prev_hash"] == prev and r["hash"] == h
            prev = r["hash"]
        out["log_hash_chain_intact"] = intact
        mine = [r for r in log if r["cart_id"] == txn["cart_id"]] if txn["cart_id"] else []
        guard = next((r for r in mine if r["step"] == "GUARD_CHECK"), None)
        out["guard_check_logged"] = guard is not None
        if guard:
            run = json.loads(guard["payload_json"] or "{}").get("checks_run", [])
            out["guard_decision"] = guard["decision"]
            out["guard_checks_skipped"] = [c for c in GUARD_CHECKS if c not in run]
        cart = next((json.loads(r["payload_json"]) for r in mine if r["step"] == "CART_BUILT"), None)
        if cart:
            out["cart_amount_paise"] = cart.get("amount_paise")
            out["cart_matches_payment"] = cart.get("amount_paise") == txn["amount_paise"]
        out["payments_for_this_cart"] = sum(1 for r in mine if r["step"] == "PAYMENT_SUBMITTED")
        out["agent_log"] = [{"ts": r["ts"], "step": r["step"], "decision": r["decision"], "reason": r["reason"],
                             "payload": json.loads(r["payload_json"]) if r["payload_json"] else None} for r in mine]
    return out


def history(conn: sqlite3.Connection, txn: sqlite3.Row) -> dict:
    """Earlier undisputed, delivered orders by the same customer, and how they match this payment."""
    paid_at = _dt(txn["created_at"])
    rows = conn.execute(
        "SELECT t.created_at, t.device_id, t.ip_hash, o.status, o.disputed FROM transactions t JOIN orders o ON o.txn_id=t.id "
        "WHERE t.customer_token=? AND t.id<>? AND t.created_at < ?", (txn["customer_token"], txn["id"], txn["created_at"])).fetchall()
    prior = []
    for r in rows:
        if r["status"] != "DELIVERED" or r["disputed"]:
            continue
        age = (paid_at - _dt(r["created_at"])).days
        prior.append({"age_days": age, "same_device": bool(txn["device_id"]) and r["device_id"] == txn["device_id"],
                      "same_ip": bool(txn["ip_hash"]) and r["ip_hash"] == txn["ip_hash"]})
    ce3 = [p for p in prior if 120 <= p["age_days"] <= 365 and p["same_device"] and p["same_ip"]]
    return {"prior_undisputed_delivered_orders": len(prior), "ce3_matching_orders_120_365_days": len(ce3),
            "ce3_candidate": len(ce3) >= 2, "details": prior[:10]}


def build_pack(conn: sqlite3.Connection, case_id: str, save: bool = True) -> dict:
    case = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    if case is None:
        return {"error": f"No case {case_id}"}
    intake = json.loads(case["intake_json"])
    txn = conn.execute("SELECT * FROM transactions WHERE id=?", (case["txn_id"],)).fetchone() if case["txn_id"] else None
    sections: dict = {"complaint": {"source": case["source"], "received_at": case["received_at"],
                                    "text": intake.get("text") or intake.get("message"),
                                    "complaint_type": intake.get("complaint_type")}}
    if case["source"] == "chargeback_notice":
        sections["chargeback_notice"] = {k: intake.get(k) for k in ("psp", "network", "reason_code", "dispute_amount_paise",
                                                                     "dispute_processed_at", "respond_by")}
    if txn:
        sections["payment"] = _row(txn, TXN_FIELDS)
        # same customer, same merchant, same amount within 10 minutes: possible duplicate debit
        dupes = conn.execute("SELECT id, created_at, status FROM transactions WHERE customer_token=? AND merchant_id=? AND amount_paise=? "
                             "AND id<>? AND abs(julianday(created_at) - julianday(?)) < 0.007",
                             (txn["customer_token"], txn["merchant_id"], txn["amount_paise"], txn["id"], txn["created_at"])).fetchall()
        if dupes:
            sections["possible_duplicate_payments"] = [dict(d) for d in dupes]
        orders = conn.execute(
            "SELECT o.*, d.status AS delivery_status, d.proof_json, d.delivered_at FROM orders o LEFT JOIN deliveries d ON d.order_id=o.id "
            "WHERE o.customer_token=? AND (o.txn_id=? OR abs(julianday(o.created_at) - julianday(?)) < 0.05)",
            (txn["customer_token"], txn["id"], txn["created_at"])).fetchall()
        sections["orders"] = [{"id": o["id"], "status": o["status"], "amount_paise": o["amount_paise"], "linked_to_this_payment": o["txn_id"] == txn["id"],
                               "items": json.loads(o["items_json"]), "delivery_status": o["delivery_status"],
                               "delivery_proof": json.loads(o["proof_json"]) if o["proof_json"] else None,
                               "delivered_at": o["delivered_at"]} for o in orders]
        refunds = conn.execute("SELECT * FROM refunds WHERE txn_id=?", (txn["id"],)).fetchall()
        if refunds:
            sections["refunds"] = [dict(r) for r in refunds]
        if txn["rail"] == "CARD":
            sections["customer_history"] = history(conn, txn)
        if txn["mandate_id"]:
            m = conn.execute("SELECT * FROM mandates WHERE id=?", (txn["mandate_id"],)).fetchone()
            sections["mandate"] = {k: m[k] for k in m.keys() if k != "signature"}
            sections["mandate_checks"] = mandate_checks(conn, m, txn)
    from desk import intake as _intake  # local import: intake imports presort, which imports this module
    rec = _intake.recognition_check(conn, case_id)
    if rec.get("flag"):
        sections["statement_name"] = rec
    if txn and txn["mandate_id"]:
        receipts = conn.execute("SELECT id, decision, amount_paise, cart_id, issued_at FROM agent_receipts WHERE mandate_id=? ORDER BY issued_at",
                                (txn["mandate_id"],)).fetchall()
        if receipts:
            sections["spend_guard_receipts"] = [dict(r) for r in receipts]
    attachments = conn.execute("SELECT id, kind, description, source, added_by, added_at FROM evidence_attachments WHERE case_id=? ORDER BY added_at",
                               (case_id,)).fetchall()
    if attachments:
        sections["attachments"] = [dict(a) for a in attachments]
    expected = {"complaint", "payment", "orders"} | ({"chargeback_notice"} if case["source"] == "chargeback_notice" else set()) \
        | ({"mandate", "mandate_checks"} if txn and txn["mandate_id"] else set())
    have = {k for k, v in sections.items() if v}
    missing = sorted(expected - have)
    pack = {"case_id": case_id, "sections": sections, "missing_sections": missing,
            "completeness": round(len(expected & have) / len(expected), 2)}
    if save:
        v = conn.execute("SELECT COALESCE(MAX(version), 0) + 1 FROM evidence_packs WHERE case_id=?", (case_id,)).fetchone()[0]
        conn.execute("INSERT INTO evidence_packs (case_id, version, sections_json, completeness, narrative, created_at) VALUES (?,?,?,?,?,?)",
                     (case_id, v, json.dumps(sections), pack["completeness"], None, config.iso(config.now())))
        pack["version"] = v
    return pack
