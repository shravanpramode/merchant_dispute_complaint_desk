"""Actions and approvals: what happens after a recommendation (from the AI or from a person).

Flow: propose an action -> the autonomy gate decides the level -> one of three things happens:
- acts_alone   : done at once (only read-only or reversible steps, such as routing a fraud claim to the risk team);
- confirm_first: an approval request waits in the approval queue for the right person;
- never        : refused, with the reason written to the audit log.

When a person approves, the action is SIMULATED: a refund row is written with a fake reference, a dispute reply is marked
as submitted, a customer message is marked as "ready, not sent". Nothing reaches a bank, a PSP or a customer.

Guards from policy/autonomy.yaml enforced here: nobody approves their own request; more than 2 refunds to one customer in
30 days moves the request up one band; an approver has a daily limit; two-person approvals need two different people.
Prototype on synthetic data; no production users.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timedelta

from desk import config, gate
from desk.policy import load_policy, refund_band

ROLES = ("ops_agent", "team_lead", "ops_lead", "finance", "risk")
BAND_ORDER = ["R1", "R2", "R3", "NEVER"]
CAN_APPROVE = {"any_agent": set(ROLES), "team_lead": {"team_lead", "ops_lead", "finance"},
               "two_person": {"ops_lead", "finance", "risk"}}
SIMULATED = {"trigger_refund": "Refund simulated: a refund record was written with a SIM- reference. No money moved.",
             "accept_chargeback": "Acceptance simulated: the chargeback is marked accepted. Nothing was sent to the PSP.",
             "submit_dispute_response": "Reply simulated: the evidence pack is marked submitted. Nothing was sent to the PSP.",
             "contact_customer": "Message simulated: marked ready to send. The desk never sends messages itself in this prototype.",
             "route_to_fraud_lane": "Routed to the risk team's queue (simulated)."}


def _now() -> str:
    return config.iso(config.now())


def _audit(conn, actor, action, target, result, details=None):
    conn.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
                 (_now(), actor, action, target, result, json.dumps(details or {})))


def _case_type(case: sqlite3.Row) -> str | None:
    if case["case_type"]:
        return case["case_type"]
    pre = json.loads(case["presort_json"]) if case["presort_json"] else {}
    return pre.get("case_type")


def _bump(band: str) -> str:
    return BAND_ORDER[min(BAND_ORDER.index(band) + 1, len(BAND_ORDER) - 1)]


def _repeat_refunds(conn, customer_token: str) -> int:
    since = config.iso(config.now() - timedelta(days=load_policy()["guards"]["repeat_refund_bump"]["window_days"]))
    return conn.execute("SELECT COUNT(*) FROM refunds r JOIN transactions t ON t.id=r.txn_id WHERE t.customer_token=? "
                        "AND r.status='PROCESSED' AND r.requested_at >= ?", (customer_token, since)).fetchone()[0]


def propose(conn: sqlite3.Connection, case_id: str, recommendation: str | None = None, action: str | None = None,
            amount_paise: int | None = None, requested_by: str = "ops_agent", note: str | None = None, source: str = "human") -> tuple[int, dict]:
    """Returns (http_status, body): 200 done, 202 waiting for approval, 403 refused, 404/409 problems."""
    case = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    if case is None:
        return 404, {"error": "not_found", "message": f"No case {case_id}"}
    if action and action in gate.never_actions():
        _audit(conn, requested_by, action, case_id, "REFUSED", {"reason": "never-list"})
        return 403, {"error": "refused", "level": "never", "action": action,
                     "message": f"'{action}' is on the never-list. The desk will not do it, whoever asks."}
    if action and not recommendation:
        recommendation = {v: k for k, v in gate.ACTION_FOR.items()}.get(action)
    if not recommendation:
        return 422, {"error": "bad_request", "message": "Give a recommendation (REFUND, ACCEPT, FIGHT, WAIT_AND_INFORM, ROUTE_TO_FRAUD) or an action."}
    if case["status"] in ("CLOSED", "SUBMITTED"):
        return 409, {"error": "conflict", "message": f"Case {case_id} is already {case['status']}."}
    if conn.execute("SELECT 1 FROM approvals a JOIN decisions d ON d.id=a.decision_id WHERE d.case_id=? AND a.outcome IS NULL",
                    (case_id,)).fetchone():
        return 409, {"error": "conflict", "message": f"Case {case_id} already has an approval waiting."}
    if recommendation in ("REFUND", "ACCEPT") and not amount_paise:
        amount_paise = case["amount_paise"]
    g = gate.decide(recommendation, amount_paise, _case_type(case))
    guards = []
    if g["level"] == "confirm_first" and g["band"] in BAND_ORDER:
        n = _repeat_refunds(conn, case["customer_token"])
        if n >= load_policy()["guards"]["repeat_refund_bump"]["count"]:
            new = _bump(g["band"])
            guards.append(f"{n} refunds to this customer in 30 days: band moved up from {g['band']} to {new}.")
            g = {**g, "band": new, "approver": {"R2": "team_lead", "R3": "two_person", "NEVER": "finance_outside_desk"}[new]}
            if new == "NEVER":
                g = {**g, "level": "never", "reason": "Repeat refunds pushed this past the top band: finance must handle it."}
    dec_id = "dec_" + uuid.uuid4().hex[:12]
    conn.execute("INSERT INTO decisions (id, case_id, recommendation, confidence, proposed_action_json, autonomy_level, approval_band, "
                 "status, approver, override_type, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                 (dec_id, case_id, recommendation, None, json.dumps({"action": g["action"], "amount_paise": amount_paise, "note": note,
                                                                     "source": source, "requested_by": requested_by}),
                  g["level"], g["band"], "PROPOSED", None, None, _now()))
    base = {"case_id": case_id, "decision_id": dec_id, "recommendation": recommendation, "action": g["action"],
            "amount_paise": amount_paise, "level": g["level"], "band": g["band"], "approver_needed": g["approver"],
            "why": g["reason"], "guards": guards}
    if g["level"] == "never":
        conn.execute("UPDATE decisions SET status='REFUSED' WHERE id=?", (dec_id,))
        conn.execute("UPDATE cases SET status='NEEDS_HUMAN' WHERE id=?", (case_id,))
        _audit(conn, requested_by, g["action"] or recommendation, case_id, "REFUSED", {"reason": g["reason"]})
        return 403, {**base, "result": "REFUSED"}
    if g["level"] == "acts_alone":
        _execute(conn, case, g["action"], amount_paise, dec_id, actor=requested_by)
        return 200, {**base, "result": "DONE", "simulated": SIMULATED.get(g["action"], "Done.")}
    appr_id = "apr_" + uuid.uuid4().hex[:12]
    conn.execute("INSERT INTO approvals (id, decision_id, action, amount_paise, band, requested_by, requested_at, decided_by, decided_at, outcome, reason) "
                 "VALUES (?,?,?,?,?,?,?,?,?,?,?)", (appr_id, dec_id, g["action"], amount_paise, g["band"], requested_by, _now(), None, None, None, None))
    conn.execute("UPDATE decisions SET status='AWAITING_APPROVAL' WHERE id=?", (dec_id,))
    conn.execute("UPDATE cases SET status='AWAITING_APPROVAL' WHERE id=?", (case_id,))
    _audit(conn, requested_by, "request_approval", case_id, "PENDING", {"approval_id": appr_id, "band": g["band"]})
    return 202, {**base, "result": "AWAITING_APPROVAL", "approval_id": appr_id}


def _execute(conn, case, action, amount_paise, dec_id, actor):
    """Simulated execution. Writes records only; nothing leaves the desk."""
    outcome, status = None, "CLOSED"
    if action == "trigger_refund":
        conn.execute("INSERT INTO refunds (id, txn_id, amount_paise, status, psp_ref, requested_at, promised_by, processed_at) VALUES (?,?,?,?,?,?,?,?)",
                     ("rfd_" + uuid.uuid4().hex[:10], case["txn_id"], amount_paise, "PROCESSED", "SIM-" + uuid.uuid4().hex[:10].upper(),
                      _now(), None, _now()))
        outcome = "refunded"
    elif action == "accept_chargeback":
        outcome = "accepted"
    elif action == "submit_dispute_response":
        due = case["due_at"] or (json.loads(case["presort_json"] or "{}").get("due_at"))
        outcome = "answered_in_time" if not due or config.now() <= datetime.fromisoformat(due) else "missed"
        status = "SUBMITTED"
    elif action == "contact_customer":
        outcome = "informed"
    elif action == "route_to_fraud_lane":
        outcome = "routed"
    conn.execute("UPDATE cases SET status=?, outcome=? WHERE id=?", (status, outcome, case["id"]))
    conn.execute("UPDATE decisions SET status='EXECUTED_SIMULATED' WHERE id=?", (dec_id,))
    _audit(conn, actor, action, case["id"], "SIMULATED", {"outcome": outcome, "amount_paise": amount_paise})


def decide(conn: sqlite3.Connection, approval_id: str, outcome: str, approver: str, role: str, reason: str | None = None,
           amount_paise: int | None = None) -> tuple[int, dict]:
    """A person approves, edits (a different amount) or rejects a waiting request."""
    a = conn.execute("SELECT * FROM approvals WHERE id=?", (approval_id,)).fetchone()
    if a is None:
        return 404, {"error": "not_found", "message": f"No approval {approval_id}"}
    if a["outcome"] not in (None, "PARTIAL"):
        return 409, {"error": "conflict", "message": f"Approval {approval_id} is already {a['outcome']}."}
    if outcome not in ("approve", "edit", "reject"):
        return 422, {"error": "bad_request", "message": "outcome must be approve, edit or reject."}
    if role not in ROLES:
        return 422, {"error": "bad_request", "message": f"role must be one of {list(ROLES)}"}
    if outcome in ("edit", "reject") and not reason:
        return 422, {"error": "bad_request", "message": "Give a reason when you edit or reject (it goes to the audit log)."}
    pol = load_policy()["guards"]
    if pol.get("no_self_approval") and approver == a["requested_by"]:
        _audit(conn, approver, "approve", approval_id, "REFUSED", {"reason": "self-approval"})
        return 403, {"error": "refused", "message": "You asked for this action, so you can't approve it. Someone else must."}
    dec = conn.execute("SELECT * FROM decisions WHERE id=?", (a["decision_id"],)).fetchone()
    case = conn.execute("SELECT * FROM cases WHERE id=?", (dec["case_id"],)).fetchone()
    band = a["band"]
    approver_band = {"R1": "any_agent", "R2": "team_lead", "R3": "two_person"}.get(band, band)

    if outcome == "reject":
        conn.execute("UPDATE approvals SET decided_by=?, decided_at=?, outcome='REJECTED', reason=? WHERE id=?", (approver, _now(), reason, approval_id))
        conn.execute("UPDATE decisions SET status='REJECTED', approver=?, override_type='rejected' WHERE id=?", (approver, dec["id"]))
        conn.execute("UPDATE cases SET status='NEEDS_HUMAN' WHERE id=?", (case["id"],))
        _audit(conn, f"{approver}:{role}", "reject", approval_id, "REJECTED", {"reason": reason})
        return 200, {"approval_id": approval_id, "result": "REJECTED", "case_status": "NEEDS_HUMAN"}

    amount = a["amount_paise"]
    override = None
    if outcome == "edit":
        if a["action"] not in ("trigger_refund", "accept_chargeback") or not amount_paise or amount_paise <= 0:
            return 422, {"error": "bad_request", "message": "Edit changes the amount of a refund or acceptance; give a positive amount_paise."}
        new_band = refund_band(amount_paise)["band"]
        if new_band == "NEVER" or BAND_ORDER.index(new_band) > BAND_ORDER.index(band):
            return 403, {"error": "refused", "message": f"The new amount needs band {new_band}, higher than this request's band {band}. Start a new request."}
        amount, override = amount_paise, "edited_amount"
        conn.execute("UPDATE approvals SET amount_paise=? WHERE id=?", (amount, approval_id))

    if role not in CAN_APPROVE.get(approver_band, set()):
        _audit(conn, f"{approver}:{role}", "approve", approval_id, "REFUSED", {"reason": "role too junior", "band": band})
        return 403, {"error": "refused", "message": f"Band {band} needs {approver_band.replace('_', ' ')}; a {role} can't approve it."}
    if amount and a["action"] in ("trigger_refund", "accept_chargeback"):
        today = config.now().date().isoformat()
        used = conn.execute("SELECT COALESCE(SUM(amount_paise), 0) FROM approvals WHERE decided_by LIKE ? AND outcome='APPROVED' "
                            "AND substr(decided_at, 1, 10)=?", (f"%{approver}%", today)).fetchone()[0]
        if used + amount > pol["approver_daily_cap_paise"]:
            return 403, {"error": "refused", "message": f"This would take {approver} past the daily approval limit. Escalate to another approver."}

    if approver_band == "two_person":
        first = a["decided_by"]
        if a["outcome"] is None:
            conn.execute("UPDATE approvals SET decided_by=?, decided_at=?, outcome='PARTIAL', reason=? WHERE id=?",
                         (f"{approver}:{role}", _now(), reason, approval_id))
            _audit(conn, f"{approver}:{role}", "approve_first_of_two", approval_id, "PARTIAL")
            return 200, {"approval_id": approval_id, "result": "PARTIAL", "message": "First approval recorded. A second, different person must approve "
                         "(the ops lead plus finance or risk)."}
        first_name, first_role = first.split(":")
        if first_name == approver:
            return 403, {"error": "refused", "message": "Two-person approval needs a different second person."}
        roles = {first_role, role}
        if not ("ops_lead" in roles and roles & {"finance", "risk"}):
            return 403, {"error": "refused", "message": "Two-person approval needs the ops lead plus finance or risk."}
        approver_label = f"{first},{approver}:{role}"
    else:
        approver_label = f"{approver}:{role}"

    conn.execute("UPDATE approvals SET decided_by=?, decided_at=?, outcome='APPROVED', reason=? WHERE id=?",
                 (approver_label, _now(), reason, approval_id))
    conn.execute("UPDATE decisions SET status='APPROVED', approver=?, override_type=? WHERE id=?", (approver_label, override, dec["id"]))
    _execute(conn, case, a["action"], amount, dec["id"], actor=approver_label)
    after = conn.execute("SELECT status, outcome FROM cases WHERE id=?", (case["id"],)).fetchone()
    return 200, {"approval_id": approval_id, "result": "APPROVED", "approved_by": approver_label, "amount_paise": amount,
                 "simulated": SIMULATED.get(a["action"]), "case_status": after["status"], "case_outcome": after["outcome"]}


def list_approvals(conn: sqlite3.Connection, status: str = "PENDING") -> list[dict]:
    where = "a.outcome IS NULL OR a.outcome='PARTIAL'" if status == "PENDING" else "a.outcome IS NOT NULL AND a.outcome<>'PARTIAL'"
    rows = conn.execute(
        "SELECT a.*, d.case_id, d.recommendation, c.case_type, c.presort_json, c.due_at, c.amount_paise AS case_amount, m.name AS merchant "
        f"FROM approvals a JOIN decisions d ON d.id=a.decision_id JOIN cases c ON c.id=d.case_id LEFT JOIN merchants m ON m.id=c.merchant_id "
        f"WHERE {where} ORDER BY a.requested_at").fetchall()
    out = []
    for r in rows:
        pre = json.loads(r["presort_json"] or "{}")
        out.append({"approval_id": r["id"], "case_id": r["case_id"], "merchant": r["merchant"], "action": r["action"],
                    "recommendation": r["recommendation"], "amount_paise": r["amount_paise"], "band": r["band"],
                    "requested_by": r["requested_by"], "requested_at": r["requested_at"], "outcome": r["outcome"] or "PENDING",
                    "decided_by": r["decided_by"], "reason": r["reason"], "case_type": r["case_type"] or pre.get("case_type"),
                    "due_at": r["due_at"] or pre.get("due_at"),
                    "hours_left": round((datetime.fromisoformat(r["due_at"] or pre["due_at"]) - config.now()).total_seconds() / 3600, 1)
                    if (r["due_at"] or pre.get("due_at")) else None})
    return out
