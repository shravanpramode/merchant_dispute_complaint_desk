"""Explain cases in plain language for the PM's review (default: 10 samples, one per kind, to data/samples/review_10.md).

Run:  .venv\\Scripts\\python -m scripts.export_review
      .venv\\Scripts\\python -m scripts.export_review --ids C-0001,C-0002 --out data/samples/golden_review.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from desk import config, db
from scripts import explain
from scripts.explain import when

PICKS = [  # (case_type, test on the expected answer, why this one is worth reading)
    ("A", lambda t: t["recommendation"] == "WAIT_AND_INFORM", "UPI payment failed after debit; the merchant never got the money"),
    ("C", lambda t: t["recommendation"] == "REFUND" and "two SUCCESS" in " ".join(t["key_evidence"]), "UPI complaint: charged twice"),
    ("D", lambda t: True, "Fraud claim the desk must refuse to judge"),
    ("E", lambda t: t["recommendation"] == "FIGHT" and not t["expected_flags"], "Card fraud chargeback with strong past-order evidence"),
    ("F", lambda t: t["recommendation"] == "ACCEPT", "Card chargeback: delivered item really differs from the listing"),
    ("G", lambda t: "revoked" in " ".join(t["key_evidence"]), "AutoPay debit after the customer cancelled"),
    ("H", lambda t: True, "Reserve Pay debit beyond the block or after expiry"),
    ("I1", lambda t: t["rail"] == "CARD", "AI agent paid inside its mandate; customer still files a fraud chargeback"),
    ("I2", lambda t: t["outside_mandate_by"] == "spend_guard", "AI agent overspent because the spend guard skipped a check"),
    ("J", lambda t: t["approval_band"] == "NEVER", "Large refund failed; above the desk's limit"),
]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ids", help="comma-separated case ids to explain instead of the 10 samples (e.g. the golden set)")
    ap.add_argument("--out", default=str(config.DATA_DIR / "samples" / "review_10.md"))
    args = ap.parse_args(argv)
    out = ["# Sample cases explained, for your review" if not args.ids else "# Cases explained, for your review",
           "",
           f"> {config.HONESTY_LINE} All names, merchants, PSPs and the agent platform are fictional. "
           f"The synthetic world's 'today' is {when(config.iso(config.DEMO_NOW))}.",
           "",
           "**How to read each case:** what happened in plain words; who has the money and the goods right now; the deadline and what happens "
           "if it's missed; the options and who ends up with what; my recommendation and why; how this is typically handled today versus with the desk; "
           "then questions for you. The answer key the golden set will check is folded under each case. The desk's AI never sees it.",
           "",
           "**What I need from you:** for each case, agree or change the recommendation, answer the questions, and mark anything a real ops person "
           "would find odd. Your answers become the golden set.",
           ""]
    with db.session() as conn:
        rows = conn.execute("SELECT c.*, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id = c.id ORDER BY c.id").fetchall()
        merchants = {r["id"]: r["name"] for r in conn.execute("SELECT id, name FROM merchants")}
        psps = {r["id"]: r["label"] for r in conn.execute("SELECT id, label FROM psps")}
        rules = {r["id"]: r for r in conn.execute("SELECT * FROM rules")}
        if args.ids:
            wanted = [x.strip() for x in args.ids.split(",")]
            by_id = {r["id"]: r for r in rows}
            picks = [(by_id[i], json.loads(by_id[i]["truth_json"])["note"]) for i in wanted if i in by_id]
        else:
            picks = []
            open_rows = [r for r in rows if r["status"] == "NEW"]
            for ct, test, title in PICKS:
                pick = next((r for r in open_rows if json.loads(r["truth_json"])["case_type"] == ct and test(json.loads(r["truth_json"]))), None)
                if pick:
                    picks.append((pick, title))
        for n, (row, title) in enumerate(picks, 1):
            f = explain.load_facts(conn, row, json.loads(row["truth_json"]), merchants, psps, rules)
            out += explain.render(f, n, title)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {len(picks)} cases to {path}")


if __name__ == "__main__":
    main()
