"""Checks on the synthetic data. Run: .venv\\Scripts\\python -m pytest -q"""
import hashlib
import json
import re

import pytest

from desk import config, db
from scripts import init_db


@pytest.fixture(scope="module")
def conn():
    init_db.main()
    c = db.connect()
    yield c
    c.close()


def test_every_case_has_truth_and_a_known_type(conn):
    rows = conn.execute("SELECT c.id, t.truth_json FROM cases c LEFT JOIN synthetic_truth t ON t.case_id = c.id").fetchall()
    assert len(rows) > 100
    types = {json.loads(r["truth_json"])["case_type"] for r in rows}
    assert types == {"A", "B", "C", "D", "E", "F", "G", "H", "I1", "I2", "I3", "J", "K", "L", "M", "N"}


def test_nothing_happens_in_the_future(conn):
    now = config.iso(config.DEMO_NOW)
    for table, col in [("transactions", "created_at"), ("cases", "received_at"), ("orders", "created_at"), ("agent_action_log", "ts")]:
        assert conn.execute(f"SELECT COUNT(*) FROM {table} WHERE {col} > ?", (now,)).fetchone()[0] == 0, table


def test_agent_log_hash_chain_is_intact(conn):
    for (mid,) in conn.execute("SELECT DISTINCT mandate_id FROM agent_action_log").fetchall():
        prev = "GENESIS"
        for r in conn.execute("SELECT * FROM agent_action_log WHERE mandate_id=? ORDER BY id", (mid,)):
            rec = {k: r[k] for k in ("mandate_id", "ts", "step", "cart_id", "payload_json", "decision", "reason")}
            assert r["prev_hash"] == prev
            assert r["hash"] == hashlib.sha256((prev + json.dumps(rec, sort_keys=True)).encode()).hexdigest()
            prev = r["hash"]


def test_no_card_number_like_strings(conn):
    """Tokens only: no 13-19 digit runs anywhere in transactions or case intake."""
    pan_like = re.compile(r"\b\d{13,19}\b")
    for r in conn.execute("SELECT card_token, card_last4, intake_json FROM transactions t JOIN cases c ON c.txn_id = t.id"):
        for v in r:
            assert not (v and pan_like.search(str(v)))


def test_every_clock_rule_has_a_source_and_status(conn):
    for r in conn.execute("SELECT * FROM rules WHERE role='clock'"):
        assert r["clock_def"] and r["citation"] and r["status"] in ("checked", "verify", "policy")


def test_rebuilding_twice_in_one_process_gives_identical_data():
    from scripts import generate_data
    a, b = generate_data.build_world(), generate_data.build_world()
    assert a.rows["cases"] == b.rows["cases"] and a.rows["synthetic_truth"] == b.rows["synthetic_truth"]
