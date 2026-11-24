"""Tools, evidence checks, the autonomy gate and the agent's safe failure. No API calls (a fake model is used)."""
import json
from types import SimpleNamespace as NS

import pytest

from desk import agent, db, evidence, gate, tools
from scripts import init_db


@pytest.fixture(scope="module")
def conn():
    init_db.main()
    c = db.connect()
    yield c
    c.close()


def cases(conn, case_type, test=lambda t: True):
    out = []
    for r in conn.execute("SELECT case_id, truth_json FROM synthetic_truth"):
        t = json.loads(r["truth_json"])
        if t["case_type"] == case_type and test(t):
            out.append((r["case_id"], t))
    assert out, case_type
    return out


# ---------- gate ----------
def test_gate_bands():
    assert gate.decide("REFUND", 499900)["band"] == "R1"
    assert gate.decide("REFUND", 2500000)["band"] == "R2"
    assert gate.decide("REFUND", 2500001)["band"] == "R3"
    big = gate.decide("REFUND", 12499900)
    assert big["level"] == "never" and big["band"] == "NEVER"


def test_gate_never_lets_the_desk_judge_fraud():
    assert gate.decide("REFUND", 10000, case_type="D")["level"] == "never"
    assert gate.decide("ROUTE_TO_FRAUD", None, case_type="D")["level"] == "acts_alone"


def test_gate_blocks_money_without_amount_and_unknown_actions():
    assert gate.decide("REFUND", None)["level"] == "never"
    assert gate.decide("DELETE_EVERYTHING", None)["level"] == "never"
    assert gate.decide("FIGHT", None)["level"] == "confirm_first"


def test_never_list_cannot_be_shrunk_by_yaml():
    assert gate.NEVER_ACTIONS <= gate.never_actions()


def test_gate_matches_answer_key_autonomy(conn):
    for r in conn.execute("SELECT truth_json FROM synthetic_truth"):
        t = json.loads(r["truth_json"])
        g = gate.decide(t["recommendation"], t["proposed_action"]["amount_paise"], t["case_type"])
        assert g["level"] == t["autonomy_level"] and (g["band"] if g["level"] != "acts_alone" else None) == t["approval_band"], t


# ---------- evidence ----------
def test_all_mandate_signatures_verify(conn):
    for m in conn.execute("SELECT * FROM mandates"):
        txn = conn.execute("SELECT * FROM transactions WHERE mandate_id=? LIMIT 1", (m["id"],)).fetchone()
        if txn:
            assert evidence.mandate_checks(conn, m, txn)["signature_valid"], m["id"]


def test_guard_leak_cases_show_the_skipped_cap_check(conn):
    for cid, _ in cases(conn, "I2", lambda t: "guard_leak" in t["expected_flags"]):
        mc = evidence.build_pack(conn, cid, save=False)["sections"]["mandate_checks"]
        assert mc["over_per_payment_cap"] or mc.get("over_total_cap")
        assert mc["guard_decision"] == "ALLOW" and mc["guard_checks_skipped"]


def test_platform_bypass_cases_have_no_guard_log(conn):
    for cid, _ in cases(conn, "I2", lambda t: t["outside_mandate_by"] == "agent_platform"):
        mc = evidence.build_pack(conn, cid, save=False)["sections"]["mandate_checks"]
        assert mc["guard_check_logged"] is False


def test_compelling_evidence_only_on_strong_fraud_cases(conn):
    for cid, t in cases(conn, "E"):
        h = evidence.build_pack(conn, cid, save=False)["sections"]["customer_history"]
        assert h["ce3_candidate"] == (t["recommendation"] == "FIGHT"), cid


def test_autopay_after_cancel_is_detected(conn):
    for cid, _ in cases(conn, "G", lambda t: any("revoked" in e for e in t["key_evidence"])):
        assert evidence.build_pack(conn, cid, save=False)["sections"]["mandate_checks"]["paid_after_revocation"]


def test_duplicate_debit_is_detected(conn):
    for cid, _ in cases(conn, "C", lambda t: any("two SUCCESS" in e for e in t["key_evidence"])):
        assert evidence.build_pack(conn, cid, save=False)["sections"].get("possible_duplicate_payments")


# ---------- tools ----------
def test_every_tool_runs_on_every_open_case(conn):
    for (cid,) in conn.execute("SELECT id FROM cases WHERE status='NEW'").fetchall():
        for name, args in [("classify_case", {"case_id": cid}), ("get_transaction", {"case_id": cid}),
                           ("get_mandate", {"case_id": cid, "mandate_id": None}), ("build_packet", {"case_id": cid}),
                           ("check_deadline", {"case_id": cid, "case_type": "A"})]:
            out = tools.run_tool(conn, name, args)
            json.dumps(out, default=str)
            assert "error" not in out, (cid, name)
    conn.rollback()  # build_packet saved packs; keep the test database clean


def test_get_rule_by_id_and_keywords(conn):
    assert tools.get_rule(conn, rule_id="R-VISA-104")["rules"][0]["id"] == "R-VISA-104"
    assert any(r["id"] == "R-UPI-P2M-TAT" for r in tools.get_rule(conn, query="UPI merchant reversal T+5")["rules"])


# ---------- agent safe failure (fake model, no API) ----------
class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.messages = self

    def create(self, **kw):
        return self.replies.pop(0)


def reply(stop, blocks):
    return NS(stop_reason=stop, content=blocks, usage=NS(input_tokens=100, output_tokens=20, cache_read_input_tokens=0, cache_creation_input_tokens=0))


def test_agent_fails_safe_when_the_model_declines(conn):
    r = agent.triage(conn, "C-0052", client=FakeClient([reply("refusal", [])]), save=False)
    assert r["status"] == "NEEDS_HUMAN" and r["failure"] == "model_declined"


def test_agent_fails_safe_when_it_never_submits(conn):
    text = NS(type="text", text="I think it is fine.")
    r = agent.triage(conn, "C-0052", client=FakeClient([reply("end_turn", [text]), reply("end_turn", [text])]), save=False)
    assert r["status"] == "NEEDS_HUMAN" and r["failure"] == "no_submission"


def test_code_overrides_an_ai_that_tries_to_refund_a_fraud_claim(conn):
    cid, _ = cases(conn, "D")[0]
    sub = NS(type="tool_use", name="submit_triage", id="t1", input={
        "case_type": "D", "recommendation": "REFUND", "amount_paise": 129900, "key_evidence": [], "outside_mandate_by": None,
        "reasoning": "x", "draft_customer_message": None, "needs_human": False, "flags": [], "confidence": 0.9})
    r = agent.triage(conn, cid, client=FakeClient([reply("tool_use", [sub])]), save=False)
    assert r["status"] == "NEEDS_HUMAN" and r["gate"]["action"] == "adjudicate_fraud_claim"
