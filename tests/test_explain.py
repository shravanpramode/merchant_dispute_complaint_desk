"""Every synthetic case gets a complete plain-language explainer (used for the PM's review of the golden set)."""
import json
import re

from desk import db
from scripts import explain, init_db

SECTIONS = ["### What happened", "### Where things stand right now", "### The clock", "### The options, and who ends up with what",
            "### My recommendation:", "### Today versus with the desk", "### Your view"]


def test_every_case_has_a_full_explainer():
    init_db.main()
    with db.session() as c:
        merchants = {r["id"]: r["name"] for r in c.execute("SELECT id, name FROM merchants")}
        psps = {r["id"]: r["label"] for r in c.execute("SELECT id, label FROM psps")}
        rules = {r["id"]: r for r in c.execute("SELECT * FROM rules")}
        rows = c.execute("SELECT c.*, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id=c.id").fetchall()
        for row in rows:
            text = "\n".join(explain.render(explain.load_facts(c, row, json.loads(row["truth_json"]), merchants, psps, rules), 1, "t"))
            for s in SECTIONS:
                assert s in text, (row["id"], s)
            assert not re.search(r"(₹|“|\(|: |= |for )None\b", text), row["id"]  # no Python None leaking into the prose


def test_i2_explainer_states_who_pays():
    init_db.main()
    with db.session() as c:
        row = c.execute("SELECT c.*, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id=c.id WHERE c.id='C-0065'").fetchone()
        merchants = {r["id"]: r["name"] for r in c.execute("SELECT id, name FROM merchants")}
        psps = {r["id"]: r["label"] for r in c.execute("SELECT id, label FROM psps")}
        rules = {r["id"]: r for r in c.execute("SELECT * FROM rules")}
        text = "\n".join(explain.render(explain.load_facts(c, row, json.loads(row["truth_json"]), merchants, psps, rules), 1, "t"))
    assert "full refund ₹3,666" in text and "no rule lets the merchant claim the goodwill back" in text
