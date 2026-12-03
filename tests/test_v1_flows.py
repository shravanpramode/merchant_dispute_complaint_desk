"""The 16:00-block flows through the /v1 API: intake, actions and approvals, disputes, spend guard, connectors. No AI calls."""
import json

import pytest
from fastapi.testclient import TestClient

from api.main import app
from desk import db
from scripts import init_db


@pytest.fixture()
def client():
    init_db.main()  # fresh data for every test: these tests change case statuses
    return TestClient(app)


def _truth(case_type: str, rec: str, band: str | None = None) -> str:
    with db.session() as c:
        for r in c.execute("SELECT c.id, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id=c.id WHERE c.status='NEW' ORDER BY c.id"):
            t = json.loads(r["truth_json"])
            if t["case_type"] == case_type and t["recommendation"] == rec and (band is None or t["approval_band"] == band):
                return r["id"]
    raise AssertionError("no such case")


def test_queue_has_types_and_clocks_before_any_ai(client):
    out = client.get("/v1/cases", params={"status": "open", "limit": 500}).json()
    assert out["count"] == 113
    assert all(x["case_type"] and x["type_from"] == "code_presort" for x in out["cases"])
    soon = client.get("/v1/cases", params={"status": "open", "due_within_hours": 24}).json()["cases"]
    assert soon and all(x["hours_left"] <= 24 for x in soon)


def test_refund_waits_for_approval_then_runs_simulated(client):
    cid = _truth("A", "REFUND")
    r = client.post(f"/v1/cases/{cid}/actions", json={"recommendation": "REFUND", "requested_by": "asha"})
    assert r.status_code == 202 and r.json()["band"] == "R1"
    appr = r.json()["approval_id"]
    assert client.post(f"/v1/cases/{cid}/actions", json={"recommendation": "REFUND"}).status_code == 409  # one request at a time
    self_ok = client.post(f"/v1/approvals/{appr}/decision", json={"outcome": "approve", "approver": "asha", "role": "ops_agent"})
    assert self_ok.status_code == 403  # nobody approves their own request
    done = client.post(f"/v1/approvals/{appr}/decision", json={"outcome": "approve", "approver": "ravi", "role": "ops_agent"})
    assert done.status_code == 200 and done.json()["case_outcome"] == "refunded"
    assert "No money moved" in done.json()["simulated"]


def test_r2_needs_a_team_lead(client):
    cid = _truth("F", "ACCEPT", "R2")
    appr = client.post(f"/v1/cases/{cid}/actions", json={"recommendation": "ACCEPT", "requested_by": "asha"}).json()["approval_id"]
    assert client.post(f"/v1/approvals/{appr}/decision", json={"outcome": "approve", "approver": "ravi", "role": "ops_agent"}).status_code == 403
    assert client.post(f"/v1/approvals/{appr}/decision", json={"outcome": "approve", "approver": "meena", "role": "team_lead"}).status_code == 200


def test_never_list_and_fraud_lane(client):
    cid = _truth("D", "ROUTE_TO_FRAUD")
    assert client.post(f"/v1/cases/{cid}/actions", json={"action": "change_spend_cap"}).status_code == 403
    refused = client.post(f"/v1/cases/{cid}/actions", json={"recommendation": "REFUND"})
    assert refused.status_code == 403  # the desk never decides a fraud claim
    routed = client.post(f"/v1/cases/{_truth('D', 'ROUTE_TO_FRAUD')}/actions", json={"recommendation": "ROUTE_TO_FRAUD"})
    assert routed.status_code == 200 and routed.json()["level"] == "acts_alone"
    assert client.patch("/v1/mandates/mdt_any").status_code == 403


def test_dispute_four_actions(client):
    cid = _truth("E", "FIGHT")
    d = client.get(f"/v1/disputes/{cid}").json()
    assert d["stage"] == "chargeback" and d["reason"]["unified_code"] == "FRAUD_CARD_ABSENT"
    assert client.post(f"/v1/disputes/{cid}/evidence", json={"kind": "courier_tracking", "description": "AWB delivered, signed"}).status_code == 201
    assert client.get(f"/v1/disputes/{cid}").json()["attachments"] == 1
    sub = client.post(f"/v1/disputes/{cid}/submit", json={"requested_by": "asha"})
    assert sub.status_code == 202 and sub.json()["action"] == "submit_dispute_response"


def test_intake_is_idempotent(client):
    body = {"source": "support_ticket", "channel": "helpdesk_email", "text": "I don't recognize this charge on my card"}
    a = client.post("/v1/cases", json=body, headers={"Idempotency-Key": "ticket-0001-abc"})
    b = client.post("/v1/cases", json=body, headers={"Idempotency-Key": "ticket-0001-abc"})
    assert a.status_code == 201 and b.status_code == 200 and a.json()["case_id"] == b.json()["case_id"]
    assert a.json()["dont_recognize"] is True
    assert client.post("/v1/cases", json={**body, "text": "other"}, headers={"Idempotency-Key": "ticket-0001-abc"}).status_code == 409
    assert client.post("/v1/cases", json=body).status_code == 422  # no key, no case


def test_spend_guard_allows_then_blocks(client):
    with db.session() as c:
        cust = c.execute("SELECT token FROM customers LIMIT 1").fetchone()["token"]
    m = client.post("/v1/mandates", json={"customer_token": cust, "agent_id": "agent_test", "instruction": "Weekly groceries",
                                          "per_payment_cap_paise": 300000, "total_cap_paise": 500000,
                                          "merchants_allowlist": ["m_tamarind_basket"], "categories": ["grocery"]}).json()
    mid = m["mandate_id"]
    ok = client.post("/v1/spend-guard/check", json={"mandate_id": mid, "merchant_id": "m_tamarind_basket", "amount_paise": 250000, "category": "grocery"}).json()
    assert ok["decision"] == "ALLOW"
    assert client.get(f"/v1/receipts/{ok['receipt']['receipt_id']}").json()["signature_valid"] is True
    dup = client.post("/v1/spend-guard/check", json={"mandate_id": mid, "merchant_id": "m_tamarind_basket", "amount_paise": 250000}).json()
    assert dup["decision"] == "BLOCK" and not dup["checks"]["duplicate_window"]["pass"]
    off = client.post("/v1/spend-guard/check", json={"mandate_id": mid, "merchant_id": "m_goldleaf", "amount_paise": 100000}).json()
    assert off["decision"] == "BLOCK" and not off["checks"]["allowlist"]["pass"]
    with db.session() as c:  # the guard's log rows keep the hash chain intact
        from desk import evidence
        mrow = c.execute("SELECT * FROM mandates WHERE id=?", (mid,)).fetchone()
        fake_txn = {"created_at": mrow["valid_from"], "amount_paise": 1, "id": "x", "merchant_id": "m_tamarind_basket", "cart_id": None}
        assert evidence.mandate_checks(c, mrow, fake_txn)["log_hash_chain_intact"]


def test_connectors_reason_codes_and_win_chance(client):
    cid = _truth("E", "FIGHT")
    assert client.get(f"/v1/connectors/courier/{cid}").json()["mock"] is True
    assert client.get("/v1/reason-codes").json()["reason_codes"]
    assert client.get(f"/v1/cases/{cid}/win-chance").json()["level"] in ("strong", "medium")
    weak = _truth("F", "ACCEPT")
    assert client.get(f"/v1/cases/{weak}/win-chance").json()["level"] == "weak"
