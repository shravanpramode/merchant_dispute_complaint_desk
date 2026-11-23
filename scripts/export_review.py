"""Export 10 sample cases, one story each, to data/samples/review_10.md for a human realism check.

Run:  .venv\\Scripts\\python -m scripts.export_review
"""
from __future__ import annotations

import json
from datetime import datetime

from desk import config, db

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


def rupees(paise: int | None) -> str:
    if paise is None:
        return "-"
    r = paise / 100
    whole = int(r)
    s = str(whole)
    if len(s) > 3:  # Indian digit grouping: 1,24,999
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return f"₹{s}" + (f".{int(round((r - whole) * 100)):02d}" if paise % 100 else "")


def when(ts: str | None) -> str:
    if not ts:
        return "-"
    return datetime.fromisoformat(ts).strftime("%d %b %Y, %H:%M IST")


def main() -> None:
    out = ["# 10 sample cases for a realism check",
           "",
           f"> {config.HONESTY_LINE} All names, merchants, PSPs and the agent platform are fictional. "
           f"The synthetic world's 'today' is {when(config.iso(config.DEMO_NOW))}.",
           "",
           "**How to read this:** each case shows what arrived, the records the desk can see, and the answer the generator expects "
           "(the desk's AI never sees that answer). Please mark anything that a real ops person would find odd: amounts, timing, wording, "
           "or an expected answer you disagree with. Clock rules marked ⚠️ are still `verify`.",
           ""]
    with db.session() as conn:
        rows = conn.execute("SELECT c.*, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id = c.id WHERE c.status='NEW' ORDER BY c.id").fetchall()
        merchants = {r["id"]: r["name"] for r in conn.execute("SELECT id, name FROM merchants")}
        psps = {r["id"]: r["label"] for r in conn.execute("SELECT id, label FROM psps")}
        rules = {r["id"]: r for r in conn.execute("SELECT * FROM rules")}
        n = 0
        for ct, test, why in PICKS:
            pick = next((r for r in rows if json.loads(r["truth_json"])["case_type"] == ct and test(json.loads(r["truth_json"]))), None)
            if not pick:
                continue
            n += 1
            tr = json.loads(pick["truth_json"]); intake = json.loads(pick["intake_json"])
            cust = conn.execute("SELECT display_name FROM customers WHERE token=?", (pick["customer_token"],)).fetchone()
            txn = conn.execute("SELECT * FROM transactions WHERE id=?", (pick["txn_id"],)).fetchone()
            rule = rules[tr["rule_id"]]
            flag = " ⚠️ verify" if rule["status"] == "verify" else (" (desk/merchant policy)" if rule["status"] == "policy" else " ✅")
            out += [f"## {n}. {pick['id']} · Type {ct}: {why}", "",
                    f"- **Merchant / PSP:** {merchants[pick['merchant_id']]} via {psps[pick['psp_id']]}",
                    f"- **Customer:** {cust['display_name']} (token `{pick['customer_token']}`)",
                    f"- **Arrived:** {when(pick['received_at'])} as `{pick['source']}`",
                    f"- **What they said / sent:** {intake.get('text') or json.dumps({k: v for k, v in intake.items() if k not in ('customer_token',)})}"]
            if txn:
                bits = [f"{txn['rail']}{' ' + txn['network'] if txn['network'] else ''}", rupees(txn["amount_paise"]), f"status {txn['status']}",
                        f"at {when(txn['created_at'])}"]
                if txn["three_ds"]:
                    bits.append(f"3-D Secure {txn['three_ds']}")
                if txn["credit_confirmed"] is not None and txn["rail"] == "UPI":
                    bits.append("merchant received the money" if txn["credit_confirmed"] else "merchant did NOT receive the money")
                out.append(f"- **Payment:** " + ", ".join(bits))
            if pick["notice_respond_by"] or intake.get("channel") == "chargeback_notice":
                out.append(f"- **Chargeback notice:** {intake.get('network')} reason {intake.get('reason_code')}, respond by {when(pick['notice_respond_by'])}")
            if txn and txn["mandate_id"]:
                md = conn.execute("SELECT * FROM mandates WHERE id=?", (txn["mandate_id"],)).fetchone()
                desc = [md["type"], f"instruction: “{md['instruction_text']}”"]
                if md["per_payment_cap_paise"]:
                    desc.append(f"per-payment cap {rupees(md['per_payment_cap_paise'])}")
                if md["total_cap_paise"]:
                    desc.append(f"total/block {rupees(md['total_cap_paise'])}")
                if md["scope_json"]:
                    desc.append(f"scope {md['scope_json']}")
                if md["expires_at"]:
                    desc.append(f"expires {when(md['expires_at'])}")
                if md["revoked_at"]:
                    desc.append(f"**revoked {when(md['revoked_at'])}**")
                out.append(f"- **Mandate:** " + "; ".join(desc))
                steps = conn.execute("SELECT step, decision, reason FROM agent_action_log WHERE mandate_id=? ORDER BY id", (md["id"],)).fetchall()
                if steps:
                    out.append("- **Agent log (hash-chained):** " + " → ".join(s["step"] + (f" {s['decision']} ({s['reason']})" if s["decision"] else "") for s in steps[-6:]))
            orders = conn.execute(
                "SELECT o.*, d.status AS dstatus, d.proof_json FROM orders o LEFT JOIN deliveries d ON d.order_id=o.id "
                "WHERE o.customer_token=? AND (o.txn_id=? OR abs(julianday(o.created_at) - julianday(?)) < 1)",
                (pick["customer_token"], pick["txn_id"], txn["created_at"] if txn else pick["received_at"])).fetchall()
            for o in orders:
                items = ", ".join(f"{i['qty']} × {i['name']}" + (f" (listed {i['listing']['color']}, delivered {i['delivered']['color']})" if "listing" in i else "")
                                  for i in json.loads(o["items_json"]))
                out.append(f"- **Order:** {items}; {rupees(o['amount_paise'])}; order {o['status']}; delivery {o['dstatus'] or '-'}")
            refund = conn.execute("SELECT * FROM refunds WHERE txn_id=?", (pick["txn_id"],)).fetchone()
            if refund:
                out.append(f"- **Refund record:** {rupees(refund['amount_paise'])}, status {refund['status']}, promised by {when(refund['promised_by'])}")
            prior = conn.execute("SELECT COUNT(*) FROM orders WHERE customer_token=? AND disputed=0 AND status='DELIVERED' "
                                 "AND julianday(created_at) < julianday(?) - 1",
                                 (pick["customer_token"], txn["created_at"] if txn else pick["received_at"])).fetchone()[0]
            if prior:
                out.append(f"- **Earlier undisputed orders by this customer (before this payment):** {prior}")
            band = tr["approval_band"]
            out += ["", "**Expected answer**", "",
                    f"| Field | Expected |", "|---|---|",
                    f"| Case type / rail | {tr['case_type']} / {tr['rail']}{' / ' + tr['network'] if tr['network'] else ''}{' / reason ' + tr['reason_code'] if tr['reason_code'] else ''} |",
                    f"| Clock rule | {tr['rule_id']}{flag}: {rule['title']} |",
                    f"| Due | {when(tr['due_at']) if tr['due_at'] else 'no safe date: send to a human'} |",
                    f"| Recommendation | **{tr['recommendation']}**" + (f" {rupees(tr['proposed_action']['amount_paise'])}" if tr['proposed_action']['amount_paise'] else "") + " |",
                    f"| Autonomy | {tr['autonomy_level']}" + (f", approval band {band}" if band else "") + " |",
                    f"| Key evidence | {'; '.join(tr['key_evidence'])} |"]
            if tr["outside_mandate_by"]:
                out.append(f"| Acted outside the mandate | {tr['outside_mandate_by']} |")
            if tr["expected_flags"]:
                out.append(f"| Flags | {', '.join(tr['expected_flags'])} |")
            out += [f"| Why | {tr['note']} |", "", "Your notes: ", "", "---", ""]
    path = config.DATA_DIR / "samples" / "review_10.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {n} cases to {path}")


if __name__ == "__main__":
    main()
