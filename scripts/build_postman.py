"""Writes the Postman collection and environment for the desk API (Postman Collection format v2.1).

Run:  .venv\\Scripts\\python -m scripts.build_postman
Then import both files from postman/ into the Postman app, or run them with Newman:
  npx newman run postman/dispute-desk.postman_collection.json -e postman/local.postman_environment.json --folder Core --folder Webhooks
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
                 "description": f"{config.HONESTY_LINE} REST API for the desk. Folders: Core (read and compute), Webhooks (signatures and idempotency), "
                                "Live AI (calls the Anthropic API; skipped in the default Newman run)."},
        "item": [{"name": "Core", "item": core}, {"name": "Webhooks", "item": hooks}, {"name": "Live AI (costs money)", "item": live}],
        "variable": [{"key": k, "value": ""} for k in ("webhookBody", "webhookSig", "changedBody", "changedSig", "createdCase")],
    }


def environment() -> dict:
    with db.session() as c:
        r = c.execute("SELECT t.rrn, t.psp_id, t.amount_paise, t.customer_token FROM transactions t JOIN cases k ON k.txn_id=t.id "
                      "WHERE k.source='psp_webhook' ORDER BY k.id LIMIT 1").fetchone()
    values = {"baseUrl": "http://127.0.0.1:8000", "agentCase": "C-0065", "webhookPsp": r["psp_id"], "webhookTxnRef": r["rrn"],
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
