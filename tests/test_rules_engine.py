"""The deadline engine must match the answer key on every case. Run: .venv\\Scripts\\python -m pytest -q"""
import json
from datetime import timedelta

import pytest

from desk import config, db, rules_engine
from scripts import init_db


@pytest.fixture(scope="module")
def conn():
    init_db.main()
    c = db.connect()
    yield c
    c.close()


def _truth(conn):
    return [(r["case_id"], json.loads(r["truth_json"])) for r in conn.execute("SELECT * FROM synthetic_truth")]


def _clock(conn, case_id, t):
    return rules_engine.compute_clock(conn, case_id, t["case_type"], t["rail"], t["network"], t["reason_code"])


def test_rule_and_due_date_match_answer_key_on_every_case(conn):
    wrong = []
    for case_id, t in _truth(conn):
        c = _clock(conn, case_id, t)
        expected_flags = set(t["expected_flags"]) - {"guard_leak", "emi_cancel", "dont_recognize"}  # evidence-builder flags, not clock flags
        if c.rule_id != t["rule_id"] or c.due_at != t["due_at"] or set(c.flags) != expected_flags:
            wrong.append((case_id, t["case_type"], c.rule_id, c.due_at, c.flags, t["rule_id"], t["due_at"], t["expected_flags"]))
    assert not wrong, wrong[:5]


def test_bad_notices_go_to_a_human(conn):
    for case_id, t in _truth(conn):
        bad = {"notice_respond_by_missing", "notice_beyond_network_limit"} & set(t["expected_flags"])
        assert _clock(conn, case_id, t).needs_human == bool(bad), case_id


def test_every_clock_cites_its_source(conn):
    for case_id, t in _truth(conn):
        c = _clock(conn, case_id, t)
        assert c.citation and c.explanation


def test_wrong_type_gets_no_rule_rather_than_a_guess(conn):
    case_id, _ = next((i, t) for i, t in _truth(conn) if t["case_type"] == "A")
    c = rules_engine.compute_clock(conn, case_id, "E")  # card-fraud type on a UPI payment
    assert c.rule_id is None and c.needs_human


def test_rail_comes_from_the_record_not_the_ai(conn):
    case_id, _ = next((i, t) for i, t in _truth(conn) if t["case_type"] == "A")
    c = rules_engine.compute_clock(conn, case_id, "A", rail="CARD")  # AI claims CARD; the record says UPI
    assert c.rule_id == "R-UPI-P2M-TAT"


def test_overdue_flips_when_time_passes(conn):
    case_id, _ = next((i, t) for i, t in _truth(conn) if t["case_type"] == "B")
    later = config.now() + timedelta(days=30)
    assert rules_engine.compute_clock(conn, case_id, "B", now=later).overdue is True
