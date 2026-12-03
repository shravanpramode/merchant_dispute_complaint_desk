"""Writes the Postman collection and environment for the desk API (Postman Collection format v2.1).

Run:  .venv\\Scripts\\python -m scripts.build_postman
Then import both files from postman/ into the Postman app, or run them with Newman:
  npx newman run postman/dispute-desk.postman_collection.json -e postman/local.postman_environment.json --folder Core --folder Webhooks --folder Flows
"""
from __future__ import annotations

import json

from desk import config, db

OUT = config.ROOT / "postman"


def req(name, method, path, tests, body=None, headers=None, prerequest=None, query=None, description=""):
    url = {"raw": "{{baseUrl}}" + path + ("?" + "&".join(f"{k}={v}" for k, v in query.items()) if query else ""),
           "host": ["{{baseUrl}}"], "path": [p for p in path.strip("/").split("/")]}
    if query:
        url["query"] = [{"key": k, "value": v} for k, v in query.items()]
    item = {"name": name, "request": {"method": method, "header": headers or [], "url": url, "description": description},
            "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": tests.strip().splitlines()}}]}
    if body is not None:
        item["request"]["body"] = {"mode": "raw", "raw": body, "options": {"raw": {"language": "json"}}}
    if prerequest:
        item["event"].insert(0, {"listen": "prerequest", "script": {"type": "text/javascript", "exec": prerequest.strip().splitlines()}})
    return item


JSON_HEADERS = [{"key": "Content-Type", "value": "application/json"}]
SIGNED = JSON_HEADERS + [{"key": "X-Desk-Signature", "value": "{{webhookSig}}"}]

MAKE_EVENT = """
// Build a new PSP event with a unique id, then sign it the way a PSP would (HMAC-SHA256 over the raw body).
const body = {
  event_id: 'evt_pm_' + Date.now() + '_' + Math.floor(Math.random() * 1e6),
  event: 'payment.failed_after_debit',
  txn_ref: pm.environment.get('webhookTxnRef'),
  amount_paise: Number(pm.environment.get('webhookAmount')),
  customer_token: pm.environment.get('webhookCustomer'),
  occurred_at: '2026-11-24T09:00:00+05:30',
  message: 'Customer debited; merchant order not confirmed.'
};
const raw = JSON.stringify(body);
pm.collectionVariables.set('webhookBody', raw);
pm.collectionVariables.set('webhookSig', 'sha256=' + require('crypto-js').HmacSHA256(raw, pm.environment.get('webhookSecret')).toString());
"""

CHANGE_AMOUNT_KEEP_ID = """
// Same event id, different amount, correctly signed: the desk must refuse it (409), not overwrite the first one.
const body = JSON.parse(pm.collectionVariables.get('webhookBody'));
body.amount_paise = body.amount_paise + 100;
const raw = JSON.stringify(body);
pm.collectionVariables.set('changedBody', raw);
pm.collectionVariables.set('changedSig', 'sha256=' + require('crypto-js').HmacSHA256(raw, pm.environment.get('webhookSecret')).toString());
"""


def collection() -> dict:
    core = [
        req("Health", "GET", "/health", """
pm.test('API is up', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().ok).to.eql(true); });
pm.test('Says it is a prototype', () => pm.expect(pm.response.json().note).to.include('synthetic data'));
"""),
        req("List open cases", "GET", "/cases", """
pm.test('200 with cases', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().cases.length).to.be.above(10); });
pm.test('Every case is NEW', () => pm.response.json().cases.forEach(c => pm.expect(c.status).to.eql('NEW')));
""", query={"status": "NEW", "limit": "50"}),
        req("Get one case", "GET", "/cases/{{agentCase}}", """
pm.test('Case has a transaction', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().transaction).to.be.an('object'); });
pm.test('Tokens only, no card numbers', () => pm.expect(pm.response.text()).to.not.match(/\\b\\d{13,19}\\b/));
"""),
        req("Classify facts", "GET", "/cases/{{agentCase}}/classify", """
pm.test('Facts and case types', () => { const j = pm.response.json(); pm.expect(j.facts.rail).to.eql('UPI_RESERVE_PAY'); pm.expect(j.case_types).to.have.property('I2'); });
"""),
        req("Mandate checks", "GET", "/cases/{{agentCase}}/mandate", """
const c = pm.response.json().checks_for_this_payment;
pm.test('Signature valid and log chain intact', () => { pm.expect(c.signature_valid).to.eql(true); pm.expect(c.log_hash_chain_intact).to.eql(true); });
pm.test('Spend guard skipped the cap check', () => pm.expect(c.guard_checks_skipped).to.include('per_payment_cap'));
"""),
        req("Deadline (computed in code)", "GET", "/cases/{{agentCase}}/deadline", """
const j = pm.response.json();
pm.test('UDIR clock with a citation', () => { pm.expect(j.rule_id).to.eql('R-UDIR-AUTO-CB'); pm.expect(j.citation).to.be.a('string'); });
pm.test('Unverified rule is flagged', () => { pm.expect(j.rule_status).to.eql('verify'); pm.expect(j.flags).to.include('rule_verify'); });
pm.test('Has a due date', () => pm.expect(j.due_at).to.match(/^2026-/));
""", query={"case_type": "I2"}),
        req("Deadline with an invalid type", "GET", "/cases/{{agentCase}}/deadline", """
pm.test('Rejected with 422', () => pm.response.to.have.status(422));
""", query={"case_type": "Z"}),
        req("Build evidence pack", "POST", "/cases/{{agentCase}}/evidence-pack", """
const j = pm.response.json();
pm.test('Pack is complete', () => { pm.response.to.have.status(200); pm.expect(j.completeness).to.eql(1); });
pm.test('Contains mandate checks', () => pm.expect(j.sections).to.have.property('mandate_checks'));
"""),
        req("Unknown case", "GET", "/cases/C-9999", """
pm.test('404 for a case that does not exist', () => pm.response.to.have.status(404));
"""),
        req("All rules", "GET", "/rules", """
const r = pm.response.json().rules;
pm.test('Rules table loaded', () => pm.expect(r.length).to.be.at.least(20));
pm.test('Every rule has a citation and status', () => r.forEach(x => { pm.expect(x.citation).to.be.a('string'); pm.expect(['checked','verify','policy']).to.include(x.status); }));
"""),
        req("One rule", "GET", "/rules/R-VISA-104", """
pm.test('Visa 10.4 rule is checked', () => pm.expect(pm.response.json().status).to.eql('checked'));
"""),
        req("Search rules", "GET", "/rules/search", """
pm.test('Finds the UPI merchant reversal rule', () => pm.expect(pm.response.json().rules.map(r => r.id)).to.include('R-UPI-P2M-TAT'));
""", query={"q": "UPI merchant reversal T+5"}),
    ]
    hooks = [
        req("New PSP event creates a case", "POST", "/webhooks/psp/{{webhookPsp}}", """
pm.test('Created', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().result).to.eql('CREATED'); });
pm.collectionVariables.set('createdCase', pm.response.json().case_id);
""", body="{{webhookBody}}", headers=SIGNED, prerequest=MAKE_EVENT,
            description="A PSP tells the desk a UPI payment failed after debit. Signed with HMAC-SHA256."),
        req("Same event again (PSP retry) is a duplicate", "POST", "/webhooks/psp/{{webhookPsp}}", """
pm.test('Duplicate, same case, no new case', () => { const j = pm.response.json(); pm.expect(j.result).to.eql('DUPLICATE'); pm.expect(j.case_id).to.eql(pm.collectionVariables.get('createdCase')); });
""", body="{{webhookBody}}", headers=SIGNED),
        req("Same event id, different body is rejected", "POST", "/webhooks/psp/{{webhookPsp}}", """
pm.test('409 conflict', () => pm.response.to.have.status(409));
""", body="{{changedBody}}", headers=JSON_HEADERS + [{"key": "X-Desk-Signature", "value": "{{changedSig}}"}], prerequest=CHANGE_AMOUNT_KEEP_ID),
        req("Forged signature is rejected", "POST", "/webhooks/psp/{{webhookPsp}}", """
pm.test('401 unauthorized', () => pm.response.to.have.status(401));
""", body="{{webhookBody}}", headers=JSON_HEADERS + [{"key": "X-Desk-Signature", "value": "sha256=forged"}]),
    ]
    flows = [
        req("Reset demo data", "POST", "/demo/reset", """
pm.test('Data rebuilt', () => pm.response.to.have.status(200));
""", headers=[{"key": "X-Demo-Passcode", "value": "{{demoPasscode}}"}], description="Rebuilds the synthetic data so this folder can run again."),
        req("Propose a refund (waits for approval)", "POST", "/cases/{{refundCase}}/actions", """
const j = pm.response.json();
pm.test('202: money moves, so a person approves first', () => { pm.response.to.have.status(202); pm.expect(j.level).to.eql('confirm_first'); });
pm.test('Band R1 (up to Rs 5,000)', () => pm.expect(j.band).to.eql('R1'));
pm.collectionVariables.set('approvalId', j.approval_id);
""", body=json.dumps({"recommendation": "REFUND", "requested_by": "asha"}), headers=JSON_HEADERS),
        req("Approve your own request (refused)", "POST", "/approvals/{{approvalId}}/decision", """
pm.test('403: no self-approval', () => pm.response.to.have.status(403));
""", body=json.dumps({"outcome": "approve", "approver": "asha", "role": "ops_agent"}), headers=JSON_HEADERS),
        req("Approve as someone else (simulated refund)", "POST", "/approvals/{{approvalId}}/decision", """
const j = pm.response.json();
pm.test('Approved and simulated', () => { pm.response.to.have.status(200); pm.expect(j.case_outcome).to.eql('refunded'); pm.expect(j.simulated).to.include('No money moved'); });
""", body=json.dumps({"outcome": "approve", "approver": "ravi", "role": "ops_agent"}), headers=JSON_HEADERS),
        req("Never-list action (refused)", "POST", "/cases/{{fraudCase}}/actions", """
pm.test('403: changing a spend cap is never allowed', () => { pm.response.to.have.status(403); pm.expect(pm.response.json().level).to.eql('never'); });
""", body=json.dumps({"action": "change_spend_cap"}), headers=JSON_HEADERS),
        req("Fetch a dispute (1 of 4)", "GET", "/disputes/{{fightCase}}", """
pm.test('One shape for every rail', () => { const j = pm.response.json(); pm.expect(j.stage).to.eql('chargeback'); pm.expect(j.reason.unified_code).to.be.a('string'); });
"""),
        req("Attach evidence (2 of 4)", "POST", "/disputes/{{fightCase}}/evidence", """
pm.test('201: attached alone (reversible)', () => { pm.response.to.have.status(201); pm.expect(pm.response.json().level).to.eql('acts_alone'); });
""", body=json.dumps({"kind": "courier_tracking", "description": "Courier shows delivered with signature", "source": "mock_connector:courier"}), headers=JSON_HEADERS),
        req("Submit the reply (3 of 4, needs approval)", "POST", "/disputes/{{fightCase}}/submit", """
pm.test('202: a person confirms before the PSP gets a reply', () => pm.response.to.have.status(202));
""", body=json.dumps({"requested_by": "asha"}), headers=JSON_HEADERS),
        req("Open a case from a ticket (idempotent)", "POST", "/cases", """
pm.test('201 the first time', () => pm.response.to.have.status(201));
pm.collectionVariables.set('ticketCase', pm.response.json().case_id);
""", body=json.dumps({"source": "support_ticket", "channel": "helpdesk_email", "text": "I don't recognize this charge on my statement"}),
            headers=JSON_HEADERS + [{"key": "Idempotency-Key", "value": "{{ticketKey}}"}],
            prerequest="pm.collectionVariables.set('ticketKey', 'ticket-' + Date.now());"),
        req("Same ticket again (no second case)", "POST", "/cases", """
pm.test('200 and the same case id', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().case_id).to.eql(pm.collectionVariables.get('ticketCase')); });
""", body=json.dumps({"source": "support_ticket", "channel": "helpdesk_email", "text": "I don't recognize this charge on my statement"}),
            headers=JSON_HEADERS + [{"key": "Idempotency-Key", "value": "{{ticketKey}}"}]),
        req("Capture an agent mandate", "POST", "/mandates", """
pm.test('201 created', () => pm.response.to.have.status(201));
pm.collectionVariables.set('mandateId', pm.response.json().mandate_id);
""", body=json.dumps({"customer_token": "{{webhookCustomer}}", "agent_id": "agent_practice_01", "instruction": "Weekly groceries",
                      "per_payment_cap_paise": 300000, "total_cap_paise": 500000, "merchants_allowlist": ["m_tamarind_basket"],
                      "categories": ["grocery"]}), headers=JSON_HEADERS),
        req("Spend guard: allowed payment", "POST", "/spend-guard/check", """
pm.test('ALLOW with a signed receipt', () => { const j = pm.response.json(); pm.expect(j.decision).to.eql('ALLOW'); pm.expect(j.receipt.signature).to.include('mock-hmac'); });
""", body=json.dumps({"mandate_id": "{{mandateId}}", "merchant_id": "m_tamarind_basket", "amount_paise": 250000, "category": "grocery"}), headers=JSON_HEADERS),
        req("Spend guard: merchant not allowed", "POST", "/spend-guard/check", """
pm.test('BLOCK on the allowlist check', () => { const j = pm.response.json(); pm.expect(j.decision).to.eql('BLOCK'); pm.expect(j.checks.allowlist.pass).to.eql(false); });
""", body=json.dumps({"mandate_id": "{{mandateId}}", "merchant_id": "m_goldleaf", "amount_paise": 100000}), headers=JSON_HEADERS),
    ]
    live = [
        req("Triage with Haiku (live AI, costs money)", "POST", "/cases/{{agentCase}}/triage", """
const j = pm.response.json();
pm.test('Agent proposed, code decided', () => { pm.response.to.have.status(200); pm.expect(j.clock.rule_id).to.be.a('string'); pm.expect(j.gate.level).to.be.oneOf(['acts_alone','confirm_first','never']); });
""", body=json.dumps({"model": "haiku", "effort": "medium"}), headers=JSON_HEADERS + [{"key": "X-Demo-Passcode", "value": "{{demoPasscode}}"}],
            description="Calls the Anthropic API. Newman's default run skips this folder."),
        req("Trace for the case", "GET", "/cases/{{agentCase}}/trace", """
pm.test('Steps recorded', () => pm.expect(pm.response.json().steps.length).to.be.above(0));
"""),
    ]
    return {
        "info": {"name": "Merchant Dispute and Complaint Desk", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
                 "description": f"{config.HONESTY_LINE} REST API for the desk. Folders: Core (read and compute), Webhooks (signatures and idempotency), Flows (approvals, disputes, intake, spend guard; resets the demo data first), "
                                "Live AI (calls the Anthropic API; skipped in the default Newman run)."},
        "item": [{"name": "Core", "item": core}, {"name": "Webhooks", "item": hooks}, {"name": "Flows", "item": flows},
                 {"name": "Live AI (costs money)", "item": live}],
        "variable": [{"key": k, "value": ""} for k in ("webhookBody", "webhookSig", "changedBody", "changedSig", "createdCase",
                                                       "approvalId", "ticketCase", "ticketKey", "mandateId")],
    }


def environment() -> dict:
    with db.session() as c:
        r = c.execute("SELECT t.rrn, t.psp_id, t.amount_paise, t.customer_token FROM transactions t JOIN cases k ON k.txn_id=t.id "
                      "WHERE k.source='psp_webhook' ORDER BY k.id LIMIT 1").fetchone()
        pick = {}
        for row in c.execute("SELECT c.id, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id=c.id WHERE c.status='NEW' ORDER BY c.id"):
            tr = json.loads(row["truth_json"])
            key = {("A", "REFUND"): "refundCase", ("D", "ROUTE_TO_FRAUD"): "fraudCase", ("E", "FIGHT"): "fightCase"}.get((tr["case_type"], tr["recommendation"]))
            if key and key not in pick and (key != "refundCase" or tr["approval_band"] == "R1"):
                pick[key] = row["id"]
    values = {"baseUrl": "http://127.0.0.1:8000/v1", "agentCase": "C-0065", **pick, "webhookPsp": r["psp_id"], "webhookTxnRef": r["rrn"],
              "webhookAmount": str(r["amount_paise"]), "webhookCustomer": r["customer_token"],
              "webhookSecret": "demo-webhook-secret", "demoPasscode": ""}
    return {"name": "Dispute desk (local)", "values": [{"key": k, "value": v, "enabled": True} for k, v in values.items()]}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / "dispute-desk.postman_collection.json").write_text(json.dumps(collection(), indent=2), encoding="utf-8")
    (OUT / "local.postman_environment.json").write_text(json.dumps(environment(), indent=2), encoding="utf-8")
    print(f"Wrote Postman collection and environment to {OUT}")


if __name__ == "__main__":
    main()
