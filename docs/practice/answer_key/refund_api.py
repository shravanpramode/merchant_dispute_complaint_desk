# refund_api.py - my first API (practice only; not part of the desk)
# Final version of the practice guide docs/practice/build_your_own_api.md

import json
from datetime import datetime
from typing import Literal

from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI(
    title="Refund Requests API (practice)",
    version="1.0.0",
    description="A small practice API: ask for a refund, then a different person approves it. "
    "Synthetic data only; no money moves.",
)

# Our "database": simple lists kept in memory. They empty every time the server restarts.
REQUESTS = {}
SEEN_KEYS = {}  # Idempotency-Key -> (fingerprint of the body, id of the request it created)

# Who may approve how much, in paise (Rs 1 = 100 paise): Rs 5,000 and Rs 25,000.
LIMIT_FOR_ROLE = {"ops_agent": 500_000, "team_lead": 2_500_000}


# The form a caller must fill in to ask for a refund, with a rule on each field.
class NewRefundRequest(BaseModel):
    case_id: str = Field(min_length=3, examples=["C-0053"])
    amount_paise: int = Field(gt=0, le=10_000_000, examples=[112000])
    reason: str = Field(min_length=5, examples=["Customer was debited but no order was created"])
    requested_by: str = Field(min_length=2, examples=["asha"])


# The form for approving one.
class Approval(BaseModel):
    approver: str = Field(min_length=2, examples=["ravi"])
    role: Literal["ops_agent", "team_lead"]


@app.get("/v1/health")
def health():
    return {"ok": True, "message": "My first API is running."}


@app.post("/v1/refund-requests", status_code=201)
def create_refund_request(body: NewRefundRequest, response: Response,
                          idempotency_key: str | None = Header(None)):
    # 1. Refuse unsafe creates: the caller must label each request with a unique key.
    if not idempotency_key or len(idempotency_key) < 8:
        raise HTTPException(status_code=422, detail="Send an Idempotency-Key header (at least 8 characters).")

    # 2. Seen this key before? Then it is a retry: give back the first answer, create nothing.
    fingerprint = json.dumps(body.model_dump(), sort_keys=True)
    if idempotency_key in SEEN_KEYS:
        old_fingerprint, old_id = SEEN_KEYS[idempotency_key]
        if old_fingerprint != fingerprint:
            raise HTTPException(status_code=409, detail="This Idempotency-Key was already used with a different body.")
        response.status_code = 200
        return REQUESTS[old_id]

    # 3. New request: save it.
    new_id = f"rr_{len(REQUESTS) + 1:04d}"
    record = {
        "id": new_id,
        **body.model_dump(),
        "status": "PENDING",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    REQUESTS[new_id] = record
    SEEN_KEYS[idempotency_key] = (fingerprint, new_id)
    return record


@app.get("/v1/refund-requests")
def list_refund_requests(status: str | None = None):
    items = [r for r in REQUESTS.values() if status is None or r["status"] == status]
    return {"count": len(items), "items": items}


@app.get("/v1/refund-requests/{request_id}")
def get_refund_request(request_id: str):
    if request_id not in REQUESTS:
        raise HTTPException(status_code=404, detail=f"No refund request {request_id}")
    return REQUESTS[request_id]


@app.post("/v1/refund-requests/{request_id}/approve")
def approve_refund_request(request_id: str, body: Approval):
    rr = get_refund_request(request_id)  # reuses the 404 check above

    if rr["status"] != "PENDING":
        raise HTTPException(status_code=409, detail=f"This request is already {rr['status']}.")
    if body.approver == rr["requested_by"]:
        raise HTTPException(status_code=403, detail="You asked for this refund, so you can't approve it. Someone else must.")
    limit = LIMIT_FOR_ROLE[body.role]
    if rr["amount_paise"] > limit:
        raise HTTPException(status_code=403, detail=f"The {body.role} role can approve up to Rs {limit // 100:,}.")

    rr["status"] = "APPROVED"
    rr["approved_by"] = f"{body.approver} ({body.role})"
    rr["decided_at"] = datetime.now().isoformat(timespec="seconds")
    rr["note"] = "Simulated: no money moved."
    return rr
