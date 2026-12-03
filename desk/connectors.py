"""Mock connectors: stand-ins for the merchant's order system, courier and helpdesk.

A real desk would call these systems' APIs to pull evidence. Here each connector reads the synthetic database and returns
the record in the shape such a system might use, always labeled "mock". This shows where real integrations plug in without
pretending they exist. Prototype on synthetic data; no production users.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta

from desk import config

KINDS = ("order_system", "courier", "helpdesk")
MOCK_NOTE = "Mock connector on synthetic data. A real one would call the {what} API."


def _case(conn, case_id):
    return conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()


def order_system(conn: sqlite3.Connection, case_id: str) -> dict:
    case = _case(conn, case_id)
    if case is None:
        return {"error": f"No case {case_id}"}
    rows = conn.execute("SELECT * FROM orders WHERE txn_id=?", (case["txn_id"],)).fetchall() if case["txn_id"] else []
    return {"connector": "order_system", "mock": True, "note": MOCK_NOTE.format(what="order management system's"),
            "orders": [{"order_ref": r["id"], "status": r["status"], "amount_paise": r["amount_paise"], "placed_at": r["created_at"],
                        "lines": json.loads(r["items_json"])} for r in rows]}


def courier(conn: sqlite3.Connection, case_id: str) -> dict:
    case = _case(conn, case_id)
    if case is None:
        return {"error": f"No case {case_id}"}
    rows = conn.execute("SELECT o.id, o.created_at, d.* FROM orders o JOIN deliveries d ON d.order_id=o.id WHERE o.txn_id=?",
                        (case["txn_id"],)).fetchall() if case["txn_id"] else []
    shipments = []
    for r in rows:
        placed = datetime.fromisoformat(r["created_at"])
        events = [{"ts": config.iso(placed + timedelta(hours=4)), "event": "PICKED_UP"},
                  {"ts": config.iso(placed + timedelta(hours=20)), "event": "IN_TRANSIT", "where": "regional hub"}]
        proof = json.loads(r["proof_json"]) if r["proof_json"] else {}
        if r["status"] == "DELIVERED":
            events.append({"ts": r["delivered_at"], "event": "DELIVERED", "proof": proof.get("type")})
        elif r["status"] == "LOST":
            events.append({"ts": config.iso(placed + timedelta(days=3)), "event": "EXCEPTION", "detail": "Shipment not traceable after hub scan"})
        shipments.append({"awb": "AWB" + r["id"][-8:].upper(), "order_ref": r["id"], "status": r["status"], "events": events})
    return {"connector": "courier", "mock": True, "note": MOCK_NOTE.format(what="courier's tracking"), "shipments": shipments}


def helpdesk(conn: sqlite3.Connection, case_id: str) -> dict:
    case = _case(conn, case_id)
    if case is None:
        return {"error": f"No case {case_id}"}
    intake = json.loads(case["intake_json"])
    text = intake.get("text") or intake.get("message")
    thread = []
    if text:
        thread.append({"ts": case["received_at"], "from": "customer", "body": text})
        thread.append({"ts": config.iso(datetime.fromisoformat(case["received_at"]) + timedelta(minutes=2)), "from": "auto_reply",
                       "body": "Thanks, we have your message and a person will look at it."})
    return {"connector": "helpdesk", "mock": True, "note": MOCK_NOTE.format(what="helpdesk's"),
            "ticket": {"ticket_ref": "TKT-" + case["id"][2:], "channel": intake.get("channel") or case["source"], "thread": thread}}


def fetch(conn: sqlite3.Connection, kind: str, case_id: str) -> dict:
    fns = {"order_system": order_system, "courier": courier, "helpdesk": helpdesk}
    if kind not in fns:
        return {"error": f"Unknown connector {kind}; use one of {list(KINDS)}"}
    return fns[kind](conn, case_id)
