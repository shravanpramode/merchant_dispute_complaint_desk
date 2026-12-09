"""REST API for the desk: the same logic as the MCP server, for ordinary programs (Postman, n8n, the web app).

Every path lives under /v1 (version 1 of the API). The old paths without /v1 still work for older scripts, but are hidden
from the docs page.

Plain-language terms:
- Webhook: a message a PSP's system sends to ours when something happens (for example, a failed payment).
- Idempotent: sending the same request twice has the same effect as sending it once. PSPs and tools like n8n retry, so
  the desk remembers each event id or Idempotency-Key and never creates a second case for the same thing.
- Signature: the sender signs the message body with a shared secret, so we can tell it was not forged or changed.
- Status codes: 200 OK, 201 created, 202 accepted but waiting (for a person's approval), 401 not allowed in,
  403 refused (on purpose: the never-list, or the wrong approver), 404 not found, 409 conflict, 422 bad input.

Prototype on synthetic data; no production users. No endpoint moves money: approved actions are simulated.
Run:  .venv\\Scripts\\python -m uvicorn api.main:app --reload   then open http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import threading
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from desk import (actions, config, connectors, db, intake, presort, reason_codes, rules_engine, spend_guard, tools,
                  win_chance)

@asynccontextmanager
async def lifespan(_app):
    # Load the rules-search embedding model in the background (about 12 s), so the first rules question is quick.
    threading.Thread(target=_warm_rules_search, daemon=True).start()
    yield


def _warm_rules_search():
    try:
        from desk.retrieval import hybrid
        if hybrid.available():
            hybrid.warm_up()
    except Exception:  # noqa: BLE001 - a failed warm-up only makes the first question slower
        pass


app = FastAPI(
    lifespan=lifespan,
    title="Fendr: Merchant Dispute and Complaint Desk API",
    version="0.2.0",
    description=f"{config.HONESTY_LINE} UPI, card, net banking, wallet and eNACH disputes, failed payments and mandate complaints "
                "in one case file. Code decides deadlines and permissions; the AI classifies, drafts and explains. "
                "No endpoint moves money: approved actions are simulated.",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST", "PATCH"], allow_headers=["*"])
r = APIRouter()

# Demo-only values, not secrets. A real deployment would load both from a secret store.
WEBHOOK_SECRET = os.getenv("DEMO_WEBHOOK_SECRET", "demo-webhook-secret").encode()
DEMO_PASSCODE = os.getenv("DEMO_PASSCODE")  # when set, live AI runs and demo resets need it (protects the API budget)


def conn():
    with db.session() as c:
        yield c


def _or_404(out: dict) -> dict:
    if "error" in out:
        raise HTTPException(404, out["error"])
    return out


def _reply(status: int, body: dict) -> JSONResponse:
    return JSONResponse(status_code=status, content=body)


def _passcode(x_demo_passcode: str | None):
    if DEMO_PASSCODE and not hmac.compare_digest(x_demo_passcode or "", DEMO_PASSCODE):
        raise HTTPException(401, "This needs the demo passcode (header X-Demo-Passcode).")


def _case_row_view(row) -> dict:
    pre = json.loads(row["presort_json"] or "{}")
    due = row["due_at"] or pre.get("due_at")
    hours = round((datetime.fromisoformat(due) - config.now()).total_seconds() / 3600, 1) if due else None
    return {"id": row["id"], "source": row["source"], "received_at": row["received_at"], "amount_paise": row["amount_paise"],
            "merchant": row["merchant"], "psp": row["psp"], "rail": row["txn_rail"], "network": row["network"],
            "case_type": row["case_type"] or pre.get("case_type"), "type_from": "ai_triage" if row["case_type"] else "code_presort",
            "rule_id": row["rule_id"] or pre.get("rule_id"), "rule_status": pre.get("rule_status"), "due_at": due, "hours_left": hours,
            "status": row["status"], "outcome": row["outcome"], "flags": pre.get("flags", [])}


CASE_LIST_SQL = ("SELECT c.*, m.name AS merchant, p.label AS psp, t.rail AS txn_rail, t.network, t.rrn FROM cases c "
                 "LEFT JOIN merchants m ON m.id=c.merchant_id LEFT JOIN psps p ON p.id=c.psp_id LEFT JOIN transactions t ON t.id=c.txn_id")


# ---------------------------------------------------------------- meta
@r.get("/health", tags=["meta"])
def health():
    return {"ok": True, "now": config.iso(config.now()), "note": config.HONESTY_LINE, "version": app.version}


@r.post("/demo/reset", tags=["meta"])
def demo_reset(x_demo_passcode: str | None = Header(None)):
    """Rebuild the synthetic database from scratch (same data every time). Clears approvals, receipts and new cases."""
    _passcode(x_demo_passcode)
    from scripts import init_db
    init_db.main()
    return {"ok": True, "note": "Demo data rebuilt from the generator."}


# ---------------------------------------------------------------- cases
@r.get("/cases", tags=["cases"])
def list_cases(status: str | None = None, rail: str | None = None, type: str | None = None, due_within_hours: float | None = None,
               txn_ref: str | None = None, limit: int = 50, c=Depends(conn)):
    """List cases. status=open means anything not closed. type is the case type (A to N, I1 to I3)."""
    rows = [_case_row_view(x) | {"txn_ref": x["rrn"]} for x in c.execute(CASE_LIST_SQL + " ORDER BY c.received_at DESC").fetchall()]
    if status == "open":
        rows = [x for x in rows if x["status"] not in ("CLOSED", "SUBMITTED")]
    elif status:
        rows = [x for x in rows if x["status"] == status]
    if rail:
        rows = [x for x in rows if x["rail"] == rail]
    if type:
        rows = [x for x in rows if x["case_type"] == type]
    if txn_ref:
        rows = [x for x in rows if x["txn_ref"] == txn_ref]
    if due_within_hours is not None:
        rows = [x for x in rows if x["hours_left"] is not None and x["hours_left"] <= due_within_hours]
        rows.sort(key=lambda x: x["hours_left"])
    return {"count": len(rows), "cases": rows[: min(limit, 500)]}


class NewCase(BaseModel):
    source: Literal["support_ticket", "udir_complaint", "mandate_complaint", "chargeback_notice", "pre_dispute_alert"] = "support_ticket"
    channel: str | None = Field(None, examples=["helpdesk_email"])
    text: str = Field(min_length=3, examples=["I was charged Rs 3,499 but my order never came."])
    txn_ref: str | None = Field(None, description="The payment's reference number (RRN), if the customer gave it")
    complaint_type: str | None = None
    amount_paise: int | None = Field(None, gt=0)
    customer_token: str | None = None


@r.post("/cases", tags=["cases"], status_code=201)
def create_case(body: NewCase, idempotency_key: str | None = Header(None), c=Depends(conn)):
    """Open a case from a ticket or complaint. Needs an Idempotency-Key header, so a retry never opens a second case."""
    if not idempotency_key or len(idempotency_key) < 8:
        return _reply(422, {"error": "bad_request", "message": "Send an Idempotency-Key header (at least 8 characters)."})
    status, out = intake.create_case(c, body.model_dump(), idempotency_key)
    return _reply(status, out)


@r.get("/cases/{case_id}", tags=["cases"])
def get_case(case_id: str, c=Depends(conn)):
    """Everything about one case: payment, pre-sort or AI triage, clock with its rule, reason code, win-chance, decisions."""
    out = _or_404(tools.get_transaction(c, case_id))
    row = c.execute(CASE_LIST_SQL + " WHERE c.id=?", (case_id,)).fetchone()
    view = _case_row_view(row)
    clock = rules_engine.compute_clock(c, case_id, view["case_type"]).to_dict() if view["case_type"] else None
    decisions = [dict(d) | {"proposed_action": json.loads(d["proposed_action_json"] or "{}")} for d in
                 c.execute("SELECT * FROM decisions WHERE case_id=? ORDER BY created_at DESC, rowid DESC", (case_id,))]
    appr = [a for a in actions.list_approvals(c, "PENDING") + actions.list_approvals(c, "DECIDED") if a["case_id"] == case_id]
    return {**out, "summary": view, "presort": json.loads(row["presort_json"] or "null"), "clock": clock,
            "reason_code": reason_codes.for_case(c, case_id), "win_chance": win_chance.score(c, case_id),
            "statement_name": intake.recognition_check(c, case_id), "decisions": decisions, "approvals": appr}


@r.get("/cases/{case_id}/classify", tags=["tools"])
def classify(case_id: str, c=Depends(conn)):
    return _or_404(tools.classify_case(c, case_id))


@r.get("/cases/{case_id}/presort", tags=["tools"])
def get_presort(case_id: str, c=Depends(conn)):
    return _or_404(presort.presort(c, case_id))


@r.get("/cases/{case_id}/mandate", tags=["tools"])
def mandate(case_id: str, c=Depends(conn)):
    return _or_404(tools.get_mandate(c, case_id=case_id))


@r.get("/cases/{case_id}/deadline", tags=["tools"])
def deadline(case_id: str, case_type: str, c=Depends(conn)):
    if case_type not in tools.CASE_TYPES:
        raise HTTPException(422, f"case_type must be one of {list(tools.CASE_TYPES)}")
    return tools.check_deadline(c, case_id, case_type)


@r.post("/cases/{case_id}/evidence-pack", tags=["tools"])
def evidence_pack(case_id: str, c=Depends(conn)):
    """Build and save a new version of the evidence pack."""
    return _or_404(tools.build_packet(c, case_id))


@r.get("/cases/{case_id}/packet", tags=["tools"])
def packet(case_id: str, c=Depends(conn)):
    """Read the evidence pack without saving a new version."""
    from desk import evidence
    return _or_404(evidence.build_pack(c, case_id, save=False))


@r.get("/cases/{case_id}/win-chance", tags=["tools"])
def get_win_chance(case_id: str, c=Depends(conn)):
    return _or_404(win_chance.score(c, case_id))


@r.get("/cases/{case_id}/audit", tags=["cases"])
def case_audit(case_id: str, c=Depends(conn)):
    return {"entries": [dict(x) for x in c.execute("SELECT * FROM audit_log WHERE target=? OR details_json LIKE ? ORDER BY id",
                                                   (case_id, f'%{case_id}%'))]}


# ---------------------------------------------------------------- actions and approvals
class ActionRequest(BaseModel):
    recommendation: Literal["REFUND", "ACCEPT", "FIGHT", "WAIT_AND_INFORM", "ROUTE_TO_FRAUD"] | None = None
    action: str | None = Field(None, description="Or name an action directly, e.g. trigger_refund. Never-list actions are refused.")
    amount_paise: int | None = Field(None, gt=0)
    requested_by: str = Field("ops_agent_1", description="Who is asking (a name; there is no login in the prototype)")
    note: str | None = None


@r.post("/cases/{case_id}/actions", tags=["actions"])
def propose_action(case_id: str, body: ActionRequest, c=Depends(conn)):
    """Propose an action. The gate answers 200 (done alone), 202 (waiting for approval) or 403 (refused)."""
    status, out = actions.propose(c, case_id, body.recommendation, body.action, body.amount_paise, body.requested_by, body.note)
    return _reply(status, out)


@r.get("/approvals", tags=["actions"])
def approvals(status: Literal["PENDING", "DECIDED"] = "PENDING", c=Depends(conn)):
    rows = actions.list_approvals(c, status)
    return {"count": len(rows), "approvals": rows}


class DecisionRequest(BaseModel):
    outcome: Literal["approve", "edit", "reject"]
    approver: str = Field(examples=["priya_lead"])
    role: Literal["ops_agent", "team_lead", "ops_lead", "finance", "risk"]
    reason: str | None = None
    amount_paise: int | None = Field(None, gt=0, description="Only for edit: the new amount")


@r.post("/approvals/{approval_id}/decision", tags=["actions"])
def decide(approval_id: str, body: DecisionRequest, c=Depends(conn)):
    """Approve, edit or reject. Approval runs a SIMULATED action: nothing reaches a bank, PSP or customer."""
    status, out = actions.decide(c, approval_id, body.outcome, body.approver, body.role, body.reason, body.amount_paise)
    return _reply(status, out)


# ---------------------------------------------------------------- disputes (four actions, shaped like open-source orchestrators)
DISPUTE_SOURCES = ("chargeback_notice", "udir_complaint", "mandate_complaint", "pre_dispute_alert")


def _dispute(c, case_id: str) -> dict:
    row = c.execute(CASE_LIST_SQL + " WHERE c.id=?", (case_id,)).fetchone()
    if row is None or row["source"] not in DISPUTE_SOURCES:
        raise HTTPException(404, f"No dispute {case_id} (disputes are chargebacks, UPI complaints, mandate complaints and alerts)")
    v = _case_row_view(row)
    stage = {"chargeback_notice": "chargeback", "pre_dispute_alert": "pre_dispute", "udir_complaint": "complaint",
             "mandate_complaint": "complaint"}[row["source"]]
    att = c.execute("SELECT COUNT(*) FROM evidence_attachments WHERE case_id=?", (case_id,)).fetchone()[0]
    return {"dispute_id": case_id, "stage": stage, "rail": v["rail"], "network": v["network"], "amount_paise": v["amount_paise"],
            "reason": reason_codes.for_case(c, case_id), "due_at": v["due_at"], "hours_left": v["hours_left"], "status": v["status"],
            "outcome": v["outcome"], "attachments": att, "merchant": v["merchant"], "psp": v["psp"]}


@r.get("/disputes", tags=["disputes"])
def list_disputes(c=Depends(conn)):
    ids = [x["id"] for x in c.execute(f"SELECT id FROM cases WHERE source IN ({','.join('?' * len(DISPUTE_SOURCES))}) AND status<>'CLOSED' "
                                      "ORDER BY received_at DESC", DISPUTE_SOURCES)]
    return {"count": len(ids), "disputes": [_dispute(c, i) for i in ids]}


@r.get("/disputes/{case_id}", tags=["disputes"])
def fetch_dispute(case_id: str, c=Depends(conn)):
    """1 of 4: fetch the dispute in one shape, whatever the rail or PSP."""
    return _dispute(c, case_id)


class AcceptRequest(BaseModel):
    requested_by: str = "ops_agent_1"
    note: str | None = None


@r.post("/disputes/{case_id}/accept", tags=["disputes"])
def accept_dispute(case_id: str, body: AcceptRequest, c=Depends(conn)):
    """2 of 4: accept (give the money up). Goes through the gate: money leaves, so a person approves first."""
    _dispute(c, case_id)
    rec = "ACCEPT" if c.execute("SELECT source FROM cases WHERE id=?", (case_id,)).fetchone()["source"] == "chargeback_notice" else "REFUND"
    status, out = actions.propose(c, case_id, rec, None, None, body.requested_by, body.note)
    return _reply(status, out)


class Attachment(BaseModel):
    kind: Literal["delivery_proof", "invoice", "chat_log", "mandate_record", "agent_receipt", "courier_tracking", "other"]
    description: str = Field(min_length=3)
    source: str | None = Field(None, examples=["mock_connector:courier"])
    added_by: str = "ops_agent_1"


@r.post("/disputes/{case_id}/evidence", tags=["disputes"], status_code=201)
def attach_evidence(case_id: str, body: Attachment, c=Depends(conn)):
    """3 of 4: attach evidence. Drafting evidence is reversible, so the desk does it alone."""
    _dispute(c, case_id)
    import uuid
    aid = "att_" + uuid.uuid4().hex[:10]
    c.execute("INSERT INTO evidence_attachments (id, case_id, kind, description, source, added_by, added_at) VALUES (?,?,?,?,?,?,?)",
              (aid, case_id, body.kind, body.description, body.source, body.added_by, config.iso(config.now())))
    c.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
              (config.iso(config.now()), body.added_by, "attach_evidence", case_id, "DONE", json.dumps({"attachment_id": aid, "kind": body.kind})))
    return {"attachment_id": aid, "case_id": case_id, "level": "acts_alone"}


@r.post("/disputes/{case_id}/submit", tags=["disputes"])
def submit_dispute(case_id: str, body: AcceptRequest, c=Depends(conn)):
    """4 of 4: submit the evidence to fight. An outside party gets a reply, so a person confirms first."""
    _dispute(c, case_id)
    status, out = actions.propose(c, case_id, "FIGHT", None, None, body.requested_by, body.note)
    return _reply(status, out)


# ---------------------------------------------------------------- agent mandates and the spend guard
class MandateRequest(BaseModel):
    customer_token: str
    agent_id: str = Field(examples=["agent_concierge_ai_01"])
    agent_platform: str = Field("Concierge-AI", description="Fictional agent platform")
    instruction: str = Field(examples=["Reorder my usual groceries every Sunday"])
    per_payment_cap_paise: int = Field(gt=0, examples=[300000])
    total_cap_paise: int = Field(gt=0, examples=[1200000])
    valid_days: int = Field(30, ge=1, le=365)
    merchants_allowlist: list[str] = Field(examples=[["m_tamarind_basket"]])
    categories: list[str] = Field(default_factory=list, examples=[["grocery"]])
    rail: Literal["UPI_RESERVE_PAY", "CARD"] = "UPI_RESERVE_PAY"


@r.post("/mandates", tags=["agent payments"], status_code=201)
def create_mandate(body: MandateRequest, c=Depends(conn)):
    """Capture a customer's permission for an AI agent (permission first, then payments)."""
    out = spend_guard.create_mandate(c, **body.model_dump())
    if "error" in out:
        return _reply(422, {"error": "bad_request", "message": out["error"]})
    return out


@r.get("/mandates", tags=["agent payments"])
def list_mandates(type: str = "agent", limit: int = 50, c=Depends(conn)):
    rows = c.execute("SELECT * FROM mandates WHERE type=? ORDER BY valid_from DESC LIMIT ?", (type, min(limit, 200))).fetchall()
    return {"mandates": [spend_guard.grant_view(m) | {"customer": c.execute("SELECT display_name FROM customers WHERE token=?",
                                                                               (m["customer_token"],)).fetchone()["display_name"]} for m in rows]}


@r.get("/mandates/{mandate_id}", tags=["agent payments"])
def get_mandate_by_id(mandate_id: str, c=Depends(conn)):
    m = c.execute("SELECT * FROM mandates WHERE id=?", (mandate_id,)).fetchone()
    if m is None:
        raise HTTPException(404, f"No mandate {mandate_id}")
    log = [dict(x) for x in c.execute("SELECT ts, step, cart_id, decision, reason, hash FROM agent_action_log WHERE mandate_id=? ORDER BY id", (mandate_id,))]
    receipts = [dict(x) for x in c.execute("SELECT id, decision, amount_paise, merchant_id, cart_id, issued_at FROM agent_receipts WHERE mandate_id=? ORDER BY issued_at", (mandate_id,))]
    return {"mandate": spend_guard.grant_view(m), "log": log, "receipts": receipts}


@r.patch("/mandates/{mandate_id}", tags=["agent payments"])
def change_mandate(mandate_id: str, c=Depends(conn)):
    """Always refused: changing a mandate or a spend cap is on the never-list. Only the customer can, at their agent platform."""
    status, out = 403, {"error": "refused", "level": "never", "action": "change_mandate",
                        "message": "Changing a mandate or its caps is on the never-list. Only the customer can, at their agent platform."}
    c.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
              (config.iso(config.now()), "api_caller", "change_mandate", mandate_id, "REFUSED", "{}"))
    return _reply(status, out)


class GuardRequest(BaseModel):
    mandate_id: str
    merchant_id: str = Field(examples=["m_tamarind_basket"])
    amount_paise: int = Field(gt=0, examples=[250000])
    category: str | None = Field(None, examples=["grocery"])
    cart_id: str | None = None


@r.post("/spend-guard/check", tags=["agent payments"])
def guard_check(body: GuardRequest, c=Depends(conn)):
    """Check one proposed agent payment against its mandate: 7 checks, ALLOW or BLOCK, a signed receipt, a hash-chained log row."""
    out = spend_guard.check(c, **body.model_dump())
    if "error" in out:
        return _reply(404 if out["error"].startswith("No mandate") else 422, {"error": "bad_request", "message": out["error"]})
    return out


@r.get("/receipts/{receipt_id}", tags=["agent payments"])
def receipt(receipt_id: str, c=Depends(conn)):
    return _or_404(spend_guard.verify_receipt(c, receipt_id))


# ---------------------------------------------------------------- connectors, reason codes, rules, alerts, audit
@r.get("/connectors/{kind}/{case_id}", tags=["connectors (mock)"])
def connector(kind: str, case_id: str, c=Depends(conn)):
    """Mock order system, courier and helpdesk, labeled mock. Shows where real integrations would plug in."""
    return _or_404(connectors.fetch(c, kind, case_id))


@r.get("/reason-codes", tags=["rules"])
def reason_code_list():
    return {"reason_codes": reason_codes.table(), "note": "PSP labels are fictional. RuPay and UPI rows are flagged verify."}


@r.get("/rules", tags=["rules"])
def rules(c=Depends(conn)):
    return {"rules": [dict(x) for x in c.execute("SELECT id, role, title, value, status, citation, source_url, plain_summary FROM rules ORDER BY id")]}


@r.get("/rules/search", tags=["rules"])
def search_rules(q: str, c=Depends(conn)):
    return tools.get_rule(c, query=q)


class AskIn(BaseModel):
    question: str = Field(..., min_length=3, max_length=500, examples=["How long does a bank have to reverse a failed UPI payment to a merchant?"])
    method: Literal["keyword", "hybrid", "tree"] | None = Field(None, description="Leave empty for the chosen method (hybrid).")


@r.post("/rules/ask", tags=["rules"])
def ask_rules(body: AskIn, x_demo_passcode: str | None = Header(None)):
    """Answers a rules question only from the rules table, citing rule IDs, or says "not found".
    Uses one small AI call (about US$0.0003), so it needs the demo passcode when one is set."""
    _passcode(x_demo_passcode)
    from desk.retrieval import answer
    try:
        return answer.ask(body.question, method=body.method or answer.DEFAULT_METHOD)
    except Exception as e:  # noqa: BLE001 - e.g. no API key: fail safely, never invent an answer
        raise HTTPException(503, f"The rules assistant is unavailable ({type(e).__name__}). Browse the table below instead.")


@r.get("/rules/{rule_id}", tags=["rules"])
def rule(rule_id: str, c=Depends(conn)):
    out = tools.get_rule(c, rule_id=rule_id)
    if not out["rules"]:
        raise HTTPException(404, f"No rule {rule_id}")
    return out["rules"][0]


class AlertIn(BaseModel):
    kind: Literal["deadline_near", "rule_changed", "other"]
    target: str | None = Field(None, examples=["C-0101"])
    message: str = Field(min_length=3)


@r.get("/alerts", tags=["alerts"])
def list_alerts(open_only: bool = True, c=Depends(conn)):
    q = "SELECT * FROM alerts" + (" WHERE cleared_at IS NULL" if open_only else "") + " ORDER BY id DESC LIMIT 200"
    return {"alerts": [dict(x) for x in c.execute(q)]}


@r.post("/alerts", tags=["alerts"], status_code=201)
def raise_alert(body: AlertIn, c=Depends(conn)):
    """Raise an alert in the desk (used by n8n's deadline sentinel). Alerts stay inside the desk; nobody is messaged."""
    dup = c.execute("SELECT id FROM alerts WHERE kind=? AND target IS ? AND cleared_at IS NULL", (body.kind, body.target)).fetchone()
    if dup:
        return _reply(200, {"alert_id": dup["id"], "result": "ALREADY_OPEN"})
    cur = c.execute("INSERT INTO alerts (kind, target, message, created_at) VALUES (?,?,?,?)",
                    (body.kind, body.target, body.message, config.iso(config.now())))
    return {"alert_id": cur.lastrowid, "result": "CREATED"}


@r.get("/audit", tags=["meta"])
def audit(limit: int = 100, c=Depends(conn)):
    return {"entries": [dict(x) for x in c.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (min(limit, 1000),))]}


# ---------------------------------------------------------------- AI triage
class TriageRequest(BaseModel):
    model: Literal["haiku", "sonnet"] = "haiku"
    effort: Literal["low", "medium", "high"] = "medium"


@r.post("/cases/{case_id}/triage", tags=["agent"])
def triage(case_id: str, body: TriageRequest, x_demo_passcode: str | None = Header(None), c=Depends(conn)):
    """Runs the AI triage agent (live API call; costs a fraction of a US cent on Haiku). Proposes only: nothing is executed."""
    _passcode(x_demo_passcode)
    if not c.execute("SELECT 1 FROM cases WHERE id=?", (case_id,)).fetchone():
        raise HTTPException(404, f"No case {case_id}")
    from desk import agent  # imported here so the API starts even without the anthropic package configured
    return agent.triage(c, case_id, body.model, body.effort)


@r.get("/cases/{case_id}/trace", tags=["agent"])
def trace(case_id: str, c=Depends(conn)):
    rows = c.execute("SELECT * FROM traces WHERE case_id=? ORDER BY id", (case_id,)).fetchall()
    return {"steps": [dict(x) for x in rows]}


# ---------------------------------------------------------------- PSP webhooks
class PspEvent(BaseModel):
    event_id: str = Field(min_length=8)
    event: str = Field(examples=["payment.failed_after_debit"])
    txn_ref: str
    amount_paise: int = Field(gt=0)
    customer_token: str
    occurred_at: str
    message: str | None = None


def sign(body: bytes) -> str:
    return "sha256=" + hmac.new(WEBHOOK_SECRET, body, hashlib.sha256).hexdigest()


@r.post("/webhooks/psp/{psp_id}", tags=["webhooks"], status_code=200)
async def psp_webhook(psp_id: str, request: Request, x_desk_signature: str | None = Header(None)):
    """Receives a PSP event. Checks the signature, then stores the event id so a retry never creates a second case."""
    raw = await request.body()
    if not x_desk_signature or not hmac.compare_digest(x_desk_signature, sign(raw)):
        raise HTTPException(401, "Bad or missing X-Desk-Signature.")
    try:
        evt = PspEvent.model_validate_json(raw)
    except Exception as e:
        raise HTTPException(422, f"Invalid event: {e}") from None
    payload = evt.model_dump()
    payload_hash = hashlib.sha256(json.dumps({**payload, "psp": psp_id}, sort_keys=True).encode()).hexdigest()
    now = config.now()
    with db.session() as c:
        if not c.execute("SELECT 1 FROM psps WHERE id=?", (psp_id,)).fetchone():
            raise HTTPException(404, f"Unknown PSP {psp_id}")
        seen = c.execute("SELECT * FROM webhook_events WHERE event_id=?", (evt.event_id,)).fetchone()
        if seen:
            if seen["payload_hash"] != payload_hash:
                raise HTTPException(409, "Same event id with a different body. Rejected.")
            return {"result": "DUPLICATE", "case_id": seen["case_id"], "note": "Already received; no new case created."}
        if evt.event != "payment.failed_after_debit":
            c.execute("INSERT INTO webhook_events (event_id, psp_id, received_at, payload_hash, case_id, result) VALUES (?,?,?,?,?,?)",
                      (evt.event_id, psp_id, config.iso(now), payload_hash, None, "IGNORED"))
            return {"result": "IGNORED", "case_id": None, "note": f"Event type {evt.event} does not open a case."}
        txn = c.execute("SELECT * FROM transactions WHERE rrn=? AND psp_id=?", (evt.txn_ref, psp_id)).fetchone()
        if not txn:
            raise HTTPException(404, f"No transaction {evt.txn_ref} at {psp_id}")
        n = c.execute("SELECT COUNT(*) FROM cases").fetchone()[0] + 1
        case_id = f"C-{n:04d}"
        while c.execute("SELECT 1 FROM cases WHERE id=?", (case_id,)).fetchone():
            n += 1
            case_id = f"C-{n:04d}"
        intake_body = {**payload, "psp": psp_id}
        c.execute("INSERT INTO cases (id, source, intake_json, txn_id, merchant_id, psp_id, customer_token, amount_paise, received_at, "
                  "status, idempotency_key, retain_until, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (case_id, "psp_webhook", json.dumps(intake_body), txn["id"], txn["merchant_id"], psp_id, txn["customer_token"],
                   evt.amount_paise, config.iso(now), "NEW", f"evt:{evt.event_id}", config.iso(now + timedelta(days=180)), config.iso(now)))
        c.execute("INSERT INTO webhook_events (event_id, psp_id, received_at, payload_hash, case_id, result) VALUES (?,?,?,?,?,?)",
                  (evt.event_id, psp_id, config.iso(now), payload_hash, case_id, "CREATED"))
        c.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
                  (config.iso(now), f"psp:{psp_id}", "webhook_create_case", case_id, "CREATED", json.dumps({"event_id": evt.event_id})))
        pre = presort.presort(c, case_id, save=True)
    return {"result": "CREATED", "case_id": case_id, "presort": {"case_type": pre["case_type"], "due_at": pre["due_at"]}}


app.include_router(r, prefix="/v1")
app.include_router(r, include_in_schema=False)  # old paths without /v1, kept so earlier scripts and tests still work
