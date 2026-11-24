"""REST API for the desk: the same tools as the MCP server, for ordinary programs (Postman, n8n, the web app).

Plain-language terms:
- Webhook: a message a PSP's system sends to ours when something happens (for example, a failed payment).
- Idempotent: sending the same webhook twice has the same effect as sending it once. PSPs often retry, so the
  desk stores each event id and never creates a second case for the same event.
- Signature: the sender signs the message body with a shared secret, so we can tell it was not forged or changed.

Prototype on synthetic data; no production users.
Run:  .venv\\Scripts\\python -m uvicorn api.main:app --reload   then open http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
from datetime import timedelta
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from desk import config, db, tools

app = FastAPI(
    title="Merchant Dispute and Complaint Desk API",
    version="0.1.0",
    description=f"{config.HONESTY_LINE} UPI and card disputes, failed payments and mandate complaints in one case file. "
                "Code decides deadlines and permissions; the AI classifies, drafts and explains. No endpoint moves money.",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"], allow_headers=["*"])

# Demo-only values, not secrets. A real deployment would load both from a secret store.
WEBHOOK_SECRET = os.getenv("DEMO_WEBHOOK_SECRET", "demo-webhook-secret").encode()
DEMO_PASSCODE = os.getenv("DEMO_PASSCODE")  # when set, live AI runs need it (protects the API budget)


def conn():
    with db.session() as c:
        yield c


def _or_404(out: dict) -> dict:
    if "error" in out:
        raise HTTPException(404, out["error"])
    return out


@app.get("/health", tags=["meta"])
def health():
    return {"ok": True, "now": config.iso(config.now()), "note": config.HONESTY_LINE}


@app.get("/cases", tags=["cases"])
def list_cases(status: str | None = None, limit: int = 50, c=Depends(conn)):
    q = "SELECT id, source, received_at, amount_paise, case_type, rail, status, due_at FROM cases"
    args: list = []
    if status:
        q += " WHERE status=?"
        args.append(status)
    q += " ORDER BY received_at DESC LIMIT ?"
    args.append(min(limit, 200))
    return {"cases": [dict(r) for r in c.execute(q, args)]}


@app.get("/cases/{case_id}", tags=["cases"])
def get_case(case_id: str, c=Depends(conn)):
    return _or_404(tools.get_transaction(c, case_id))


@app.get("/cases/{case_id}/classify", tags=["tools"])
def classify(case_id: str, c=Depends(conn)):
    return _or_404(tools.classify_case(c, case_id))


@app.get("/cases/{case_id}/mandate", tags=["tools"])
def mandate(case_id: str, c=Depends(conn)):
    return _or_404(tools.get_mandate(c, case_id=case_id))


@app.get("/cases/{case_id}/deadline", tags=["tools"])
def deadline(case_id: str, case_type: str, c=Depends(conn)):
    if case_type not in tools.CASE_TYPES:
        raise HTTPException(422, f"case_type must be one of {list(tools.CASE_TYPES)}")
    return tools.check_deadline(c, case_id, case_type)


@app.post("/cases/{case_id}/evidence-pack", tags=["tools"])
def evidence_pack(case_id: str, c=Depends(conn)):
    return _or_404(tools.build_packet(c, case_id))


@app.get("/rules", tags=["rules"])
def rules(c=Depends(conn)):
    return {"rules": [dict(r) for r in c.execute("SELECT id, role, title, value, status, citation, source_url, plain_summary FROM rules ORDER BY id")]}


@app.get("/rules/search", tags=["rules"])
def search_rules(q: str, c=Depends(conn)):
    return tools.get_rule(c, query=q)


@app.get("/rules/{rule_id}", tags=["rules"])
def rule(rule_id: str, c=Depends(conn)):
    out = tools.get_rule(c, rule_id=rule_id)
    if not out["rules"]:
        raise HTTPException(404, f"No rule {rule_id}")
    return out["rules"][0]


class TriageRequest(BaseModel):
    model: Literal["haiku", "sonnet"] = "haiku"
    effort: Literal["low", "medium", "high"] = "medium"


@app.post("/cases/{case_id}/triage", tags=["agent"])
def triage(case_id: str, body: TriageRequest, x_demo_passcode: str | None = Header(None), c=Depends(conn)):
    """Runs the AI triage agent (live API call; costs a fraction of a US cent on Haiku). Proposes only: nothing is executed."""
    if DEMO_PASSCODE and not hmac.compare_digest(x_demo_passcode or "", DEMO_PASSCODE):
        raise HTTPException(401, "Live AI runs need the demo passcode (header X-Demo-Passcode).")
    if not c.execute("SELECT 1 FROM cases WHERE id=?", (case_id,)).fetchone():
        raise HTTPException(404, f"No case {case_id}")
    from desk import agent  # imported here so the API starts even without the anthropic package configured
    return agent.triage(c, case_id, body.model, body.effort)


@app.get("/cases/{case_id}/trace", tags=["agent"])
def trace(case_id: str, c=Depends(conn)):
    rows = c.execute("SELECT * FROM traces WHERE case_id=? ORDER BY id", (case_id,)).fetchall()
    return {"steps": [dict(r) for r in rows]}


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


@app.post("/webhooks/psp/{psp_id}", tags=["webhooks"], status_code=200)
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
        intake = {**payload, "psp": psp_id}
        c.execute("INSERT INTO cases (id, source, intake_json, txn_id, merchant_id, psp_id, customer_token, amount_paise, received_at, "
                  "status, idempotency_key, retain_until, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (case_id, "psp_webhook", json.dumps(intake), txn["id"], txn["merchant_id"], psp_id, txn["customer_token"],
                   evt.amount_paise, config.iso(now), "NEW", f"evt:{evt.event_id}", config.iso(now + timedelta(days=180)), config.iso(now)))
        c.execute("INSERT INTO webhook_events (event_id, psp_id, received_at, payload_hash, case_id, result) VALUES (?,?,?,?,?,?)",
                  (evt.event_id, psp_id, config.iso(now), payload_hash, case_id, "CREATED"))
        c.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
                  (config.iso(now), f"psp:{psp_id}", "webhook_create_case", case_id, "CREATED", json.dumps({"event_id": evt.event_id})))
    return {"result": "CREATED", "case_id": case_id}
