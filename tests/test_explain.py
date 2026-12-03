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


def _texts_for(where: str) -> list[str]:
    init_db.main()
    with db.session() as c:
        merchants = {r["id"]: r["name"] for r in c.execute("SELECT id, name FROM merchants")}
        psps = {r["id"]: r["label"] for r in c.execute("SELECT id, label FROM psps")}
        rules = {r["id"]: r for r in c.execute("SELECT * FROM rules")}
        rows = c.execute("SELECT c.*, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id=c.id "
                         "JOIN transactions x ON x.id=c.txn_id WHERE " + where).fetchall()
        return ["\n".join(explain.render(explain.load_facts(c, r, json.loads(r["truth_json"]), merchants, psps, rules), 1, "t")) for r in rows]


def test_new_rails_explain_their_own_rules():
    """v1 rails (3 Dec 2026): net banking says no RBI rule exists; wallets and eNACH cite RBI; RuPay never prints 'None' as a code."""
    nb = _texts_for("x.rail='NETBANKING'")
    assert nb and all("No RBI rule sets a reversal deadline for net banking" in t for t in nb)
    wl = _texts_for("x.rail='WALLET'")
    assert wl and all("T+1" in t for t in wl)
    en = _texts_for("x.rail='ENACH'")
    assert en and all("eNACH mandate" in t for t in en)
    ru = _texts_for("x.network='RUPAY'")
    assert ru and all("RuPay (" in t and "Rupay" not in t for t in ru)


def test_emi_refund_also_cancels_the_plan():
    texts = [t for t in _texts_for("c.id > 'C-0135' AND x.rail='CARD'") if "card EMI" in t and "**ACCEPT**" in t]
    assert texts and all("cancel the instalment plan" in t for t in texts)
