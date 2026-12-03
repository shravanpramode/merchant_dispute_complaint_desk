"""Spend guard for AI-agent payments: capture the customer's mandate, then check every proposed payment against it.

Plain-language terms:
- Mandate (here, an agent "grant"): the customer's written permission for one AI agent: what it may buy, where, up to
  how much, until when. Its shape follows the delegated-authorization ideas in public agent-payment docs (Grantex grants,
  Pine Labs P3P, Google AP2 intent mandates); the field names are our own.
- Spend guard: the check that runs BEFORE each agent payment. It never changes the mandate (that is on the never-list);
  it only says ALLOW or BLOCK, with the reason.
- Receipt: when the guard decides, it issues a signed receipt. If the customer later disputes the payment, the merchant
  attaches the receipt and the hash-chained log as proof of what was allowed.
- Hash chain: each log row stores the fingerprint of the row before, so an edited row is detectable.

The signatures are mock HMACs with a demo key. A real system would use the agent platform's public-key signatures.
Prototype on synthetic data; no production users. Nothing here moves money.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import sqlite3
import uuid
from datetime import datetime, timedelta

from desk import config
from desk.evidence import GUARD_CHECKS

DUPLICATE_WINDOW_MIN = 10


def _sign(core: dict) -> str:
    body = json.dumps(core, sort_keys=True)
    return "mock-hmac-sha256:" + hmac.new(config.MOCK_MANDATE_SIGNING_KEY, body.encode(), hashlib.sha256).hexdigest()


def _mandate_core(m: dict) -> dict:
    return {k: m[k] for k in ("id", "type", "customer_token", "merchant_id", "agent_id", "scope_json",
                              "per_payment_cap_paise", "total_cap_paise", "valid_from", "expires_at")}


def append_log(conn: sqlite3.Connection, mandate_id: str, step: str, cart_id: str | None = None, payload: dict | None = None,
               decision: str | None = None, reason: str | None = None) -> str:
    """Add one row to the agent's hash-chained log. Same fingerprint recipe as the evidence checker."""
    last = conn.execute("SELECT hash FROM agent_action_log WHERE mandate_id=? ORDER BY id DESC LIMIT 1", (mandate_id,)).fetchone()
    prev = last["hash"] if last else "GENESIS"
    rec = {"mandate_id": mandate_id, "ts": config.iso(config.now()), "step": step, "cart_id": cart_id,
           "payload_json": json.dumps(payload, sort_keys=True) if payload else None, "decision": decision, "reason": reason}
    h = hashlib.sha256((prev + json.dumps(rec, sort_keys=True)).encode()).hexdigest()
    conn.execute("INSERT INTO agent_action_log (mandate_id, ts, step, cart_id, payload_json, decision, reason, prev_hash, hash) "
                 "VALUES (?,?,?,?,?,?,?,?,?)", (*rec.values(), prev, h))
    return h


def grant_view(m: sqlite3.Row | dict) -> dict:
    """The mandate as an agent 'grant': who gave what permission to which agent."""
    scope = json.loads(m["scope_json"]) if m["scope_json"] else {}
    return {"mandate_id": m["id"], "type": m["type"], "customer_token": m["customer_token"], "agent_id": m["agent_id"],
            "agent_platform": m["agent_platform"], "instruction": m["instruction_text"],
            "categories": scope.get("categories", []), "merchants_allowlist": scope.get("merchants_allowlist", []),
            "per_payment_cap_paise": m["per_payment_cap_paise"], "total_cap_paise": m["total_cap_paise"],
            "valid_from": m["valid_from"], "expires_at": m["expires_at"], "revoked_at": m["revoked_at"], "rail": m["rail"],
            "signed": bool(m["signature"]), "note": "Mock signature for demonstration only."}


def create_mandate(conn: sqlite3.Connection, customer_token: str, agent_id: str, agent_platform: str, instruction: str,
                   per_payment_cap_paise: int, total_cap_paise: int, valid_days: int, merchants_allowlist: list[str],
                   categories: list[str], rail: str = "UPI_RESERVE_PAY") -> dict:
    """Capture a new agent mandate (step 1 of every agent payment: permission first)."""
    if not conn.execute("SELECT 1 FROM customers WHERE token=?", (customer_token,)).fetchone():
        return {"error": f"No customer {customer_token}"}
    if per_payment_cap_paise <= 0 or total_cap_paise < per_payment_cap_paise:
        return {"error": "Caps must be positive, and the total cap must be at least the per-payment cap."}
    unknown = [m for m in merchants_allowlist if not conn.execute("SELECT 1 FROM merchants WHERE id=?", (m,)).fetchone()]
    if unknown:
        return {"error": f"Unknown merchants on the allowlist: {unknown}"}
    now = config.now()
    m = {"id": "mdt_" + uuid.uuid4().hex[:10], "type": "agent", "customer_token": customer_token, "merchant_id": None,
         "agent_id": agent_id, "agent_platform": agent_platform, "agent_login_id": None, "instruction_text": instruction,
         "scope_json": json.dumps({"categories": categories, "merchants_allowlist": merchants_allowlist}),
         "per_payment_cap_paise": per_payment_cap_paise, "total_cap_paise": total_cap_paise, "valid_from": config.iso(now),
         "expires_at": config.iso(now + timedelta(days=valid_days)), "revoked_at": None, "notice_log_json": None, "rail": rail}
    m["signature"] = _sign(_mandate_core(m))
    cols = list(m)
    conn.execute(f"INSERT INTO mandates ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})", [m[c] for c in cols])
    append_log(conn, m["id"], "INSTRUCTION", None, {"instruction": instruction}, None, "Mandate captured")
    conn.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
                 (config.iso(now), f"agent_platform:{agent_platform}", "create_mandate", m["id"], "CREATED",
                  json.dumps({"agent_id": agent_id, "caps": [per_payment_cap_paise, total_cap_paise]})))
    return grant_view(m)


def check(conn: sqlite3.Connection, mandate_id: str, merchant_id: str, amount_paise: int, category: str | None = None,
          cart_id: str | None = None) -> dict:
    """Run all seven guard checks on one proposed agent payment. Logs the decision and issues a signed receipt."""
    m = conn.execute("SELECT * FROM mandates WHERE id=?", (mandate_id,)).fetchone()
    if m is None:
        return {"error": f"No mandate {mandate_id}"}
    if m["type"] != "agent":
        return {"error": f"Mandate {mandate_id} is a {m['type']} mandate, not an AI-agent mandate."}
    now = config.now()
    scope = json.loads(m["scope_json"]) if m["scope_json"] else {}
    cart_id = cart_id or "cart_" + uuid.uuid4().hex[:10]
    spent = conn.execute("SELECT COALESCE(SUM(amount_paise), 0) FROM transactions WHERE mandate_id=? AND status='SUCCESS'",
                         (mandate_id,)).fetchone()[0]
    allowed = conn.execute("SELECT COALESCE(SUM(amount_paise), 0) FROM agent_receipts WHERE mandate_id=? AND decision='ALLOW'",
                           (mandate_id,)).fetchone()[0]
    window_start = config.iso(now - timedelta(minutes=DUPLICATE_WINDOW_MIN))
    dup = conn.execute("SELECT 1 FROM agent_receipts WHERE mandate_id=? AND decision='ALLOW' AND "
                       "(cart_id=? OR (merchant_id=? AND amount_paise=? AND issued_at >= ?))",
                       (mandate_id, cart_id, merchant_id, amount_paise, window_start)).fetchone()
    expired = bool(m["expires_at"]) and now > datetime.fromisoformat(m["expires_at"])
    results = {
        "mandate_valid": (hmac.compare_digest(_sign(_mandate_core(dict(m))), m["signature"]) and not m["revoked_at"],
                          "Signature checks out and the customer has not revoked it." if not m["revoked_at"] else "The customer revoked this mandate."),
        "not_expired": (now >= datetime.fromisoformat(m["valid_from"]) and not expired,
                        f"Valid until {m['expires_at']}." if not expired else f"Expired on {m['expires_at']}."),
        "allowlist": (not scope.get("merchants_allowlist") or merchant_id in scope["merchants_allowlist"],
                      f"Merchant {merchant_id} {'is' if merchant_id in scope.get('merchants_allowlist', [merchant_id]) else 'is NOT'} on the allowlist."),
        "category": (not scope.get("categories") or not category or category in scope["categories"],
                     f"Category {category or 'not given'}; allowed: {scope.get('categories') or 'any'}."),
        "per_payment_cap": (amount_paise <= (m["per_payment_cap_paise"] or amount_paise),
                            f"Rs {amount_paise / 100:,.2f} against a per-payment cap of Rs {(m['per_payment_cap_paise'] or 0) / 100:,.2f}."),
        "total_cap": (spent + allowed + amount_paise <= (m["total_cap_paise"] or 10**15),
                      f"Already spent or allowed Rs {(spent + allowed) / 100:,.2f}; this payment would make Rs {(spent + allowed + amount_paise) / 100:,.2f} "
                      f"of a Rs {(m['total_cap_paise'] or 0) / 100:,.2f} total cap."),
        "duplicate_window": (dup is None, "No earlier allowed payment for this cart or the same amount in the last 10 minutes."
                             if dup is None else "Same cart, or same merchant and amount within 10 minutes: looks like a duplicate."),
    }
    assert list(results) == GUARD_CHECKS
    failed = [k for k, (ok, _) in results.items() if not ok]
    decision = "ALLOW" if not failed else "BLOCK"
    reason = "All checks passed." if not failed else "Blocked by: " + ", ".join(failed)
    payload = {"checks_run": GUARD_CHECKS, "failed": failed, "merchant_id": merchant_id, "amount_paise": amount_paise, "category": category}
    log_hash = append_log(conn, mandate_id, "GUARD_CHECK", cart_id, payload, decision, reason)
    receipt_core = {"receipt_id": "rcpt_" + uuid.uuid4().hex[:12], "mandate_id": mandate_id, "agent_id": m["agent_id"],
                    "merchant_id": merchant_id, "amount_paise": amount_paise, "cart_id": cart_id, "decision": decision,
                    "failed_checks": failed, "issued_at": config.iso(now), "log_hash": log_hash}
    sig = _sign(receipt_core)
    conn.execute("INSERT INTO agent_receipts (id, mandate_id, cart_id, merchant_id, amount_paise, decision, payload_json, signature, issued_at) "
                 "VALUES (?,?,?,?,?,?,?,?,?)", (receipt_core["receipt_id"], mandate_id, cart_id, merchant_id, amount_paise, decision,
                                                json.dumps(receipt_core), sig, receipt_core["issued_at"]))
    conn.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
                 (config.iso(now), f"spend_guard:{m['agent_id']}", "spend_guard_check", mandate_id, decision, json.dumps({"failed": failed})))
    return {"decision": decision, "reason": reason, "checks": {k: {"pass": ok, "why": why} for k, (ok, why) in results.items()},
            "receipt": {**receipt_core, "signature": sig}, "note": "The guard never changes the mandate. Mock signature for demonstration only."}


def verify_receipt(conn: sqlite3.Connection, receipt_id: str) -> dict:
    r = conn.execute("SELECT * FROM agent_receipts WHERE id=?", (receipt_id,)).fetchone()
    if r is None:
        return {"error": f"No receipt {receipt_id}"}
    core = json.loads(r["payload_json"])
    return {"receipt": {**core, "signature": r["signature"]}, "signature_valid": hmac.compare_digest(_sign(core), r["signature"])}
