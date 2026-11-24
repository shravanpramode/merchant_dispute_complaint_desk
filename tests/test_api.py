"""REST API checks, including webhook signatures and idempotency. No AI calls."""
import json

import pytest
from fastapi.testclient import TestClient

from api.main import app, sign
from desk import db
from scripts import init_db


@pytest.fixture(scope="module")
def client():
    init_db.main()
    return TestClient(app)


def seeded_event():
    with db.session() as c:
        r = c.execute("SELECT c.intake_json, c.psp_id, c.id FROM webhook_events w JOIN cases c ON c.id=w.case_id LIMIT 1").fetchone()
    intake = json.loads(r["intake_json"])
    intake.pop("psp")
    return intake, r["psp_id"], r["id"]


def post(client, psp, body: dict, signature=True):
    raw = json.dumps(body).encode()
    headers = {"Content-Type": "application/json"}
    if signature:
        headers["X-Desk-Signature"] = sign(raw)
    return client.post(f"/webhooks/psp/{psp}", content=raw, headers=headers)


def test_health_and_lists(client):
    assert client.get("/health").json()["ok"]
    assert len(client.get("/cases?status=NEW").json()["cases"]) > 10
    assert client.get("/rules/R-VISA-104").json()["status"] == "checked"
    assert client.get("/rules/NOPE").status_code == 404


def test_deadline_endpoint(client):
    r = client.get("/cases/C-0001/deadline", params={"case_type": "A"}).json()
    assert "rule_id" in r
    assert client.get("/cases/C-0001/deadline", params={"case_type": "Z"}).status_code == 422


def test_webhook_rejects_a_bad_signature(client):
    evt, psp, _ = seeded_event()
    assert post(client, psp, evt, signature=False).status_code == 401


def test_webhook_replay_is_a_duplicate_not_a_new_case(client):
    evt, psp, case_id = seeded_event()
    r = post(client, psp, evt).json()
    assert r == {"result": "DUPLICATE", "case_id": case_id, "note": "Already received; no new case created."}


def test_webhook_same_id_different_body_is_rejected(client):
    evt, psp, _ = seeded_event()
    assert post(client, psp, {**evt, "amount_paise": evt["amount_paise"] + 100}).status_code == 409


def test_new_webhook_creates_exactly_one_case(client):
    evt, psp, _ = seeded_event()
    new = {**evt, "event_id": "evt_test_" + "a" * 20}
    first = post(client, psp, new).json()
    second = post(client, psp, new).json()
    assert first["result"] == "CREATED" and second == {**second, "result": "DUPLICATE", "case_id": first["case_id"]}
    assert client.get(f"/cases/{first['case_id']}").status_code == 200
