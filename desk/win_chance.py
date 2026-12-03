"""Win-chance score: how strong the merchant's position is if it fights (strong / medium / weak), with the reasons.

This is a MODELED score: points from the evidence checklist, written by hand. It is not trained on real outcomes and
does not predict a bank's decision. Its job is to show the ops person why a case looks strong or weak, in one line each.
Prototype on synthetic data; no production users.
"""
from __future__ import annotations

import json
import sqlite3

from desk import evidence

SCORED_SOURCES = {"chargeback_notice", "udir_complaint", "mandate_complaint", "pre_dispute_alert"}
LABEL = "Modeled score from the evidence checklist; not trained on real outcomes."


def _case_type(case) -> str | None:
    return case["case_type"] or json.loads(case["presort_json"] or "{}").get("case_type")


def score(conn: sqlite3.Connection, case_id: str) -> dict:
    case = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    if case is None:
        return {"error": f"No case {case_id}"}
    if case["source"] not in SCORED_SOURCES:
        return {"case_id": case_id, "applies": False, "note": "Win-chance applies to disputes and complaints, not failed-payment events or refund chases."}
    ctype = _case_type(case)
    pack = evidence.build_pack(conn, case_id, save=False)
    s = pack["sections"]
    pay = s.get("payment") or {}
    orders = [o for o in s.get("orders", []) if o["linked_to_this_payment"]]
    order = orders[0] if orders else None
    hist = s.get("customer_history") or {}
    chk = s.get("mandate_checks") or {}
    pts, reasons = 0, []

    def add(p, why):
        nonlocal pts
        pts += p
        reasons.append({"points": p, "why": why})

    if order:
        if order["delivery_status"] == "DELIVERED":
            proof = (order.get("delivery_proof") or {}).get("type", "")
            add(2 if proof in ("otp_confirmed", "signature") else 1, f"Delivered ({proof.replace('_', ' ') or 'no proof type'})")
        elif order["delivery_status"] in ("LOST", "NOT_SHIPPED"):
            add(-3, f"Not delivered ({order['delivery_status'].lower()})")
    if ctype in ("E", "N") or (ctype == "I1" and pay.get("rail") == "CARD"):
        if pay.get("three_ds") == "Y":
            add(2, "Payment passed 3-D Secure (strong customer authentication)")
        if hist.get("ce3_candidate"):
            add(3, "2+ earlier undisputed orders on the same device and IP" + (" (Visa Compelling Evidence 3.0)" if pay.get("network") == "VISA" else ""))
        elif hist.get("prior_undisputed_delivered_orders"):
            add(1, f"{hist['prior_undisputed_delivered_orders']} earlier undisputed orders")
        else:
            add(-2, "No earlier orders from this customer")
    if ctype == "F" and order:
        item = order["items"][0] if order["items"] else {}
        if item.get("listing") and item.get("delivered"):
            same = item["listing"] == item["delivered"]
            add(3 if same else -4, "Delivered item matches the listing" if same else
                f"Delivered {item['delivered'].get('color')} but listed {item['listing'].get('color')}")
    if chk:
        if chk.get("paid_after_revocation"):
            add(-4, "Debited after the customer cancelled the mandate")
        if chk.get("paid_after_expiry"):
            add(-4, "Debited after the mandate expired")
        if chk.get("over_per_payment_cap") or chk.get("over_total_cap"):
            add(-4, "Above the mandate's limit")
        if "pre_debit_notice_24h" in chk:
            add(2 if chk["pre_debit_notice_24h"] else -3, "Pre-debit notice sent 24h+ before" if chk["pre_debit_notice_24h"] else "No pre-debit notice in time")
        if chk.get("merchant_on_allowlist") is False:
            add(-4, "Merchant not on the agent's allowlist")
        if "guard_decision" in chk:
            ok = chk["guard_decision"] == "ALLOW" and not chk.get("guard_checks_skipped")
            add(2 if ok else -3, "Spend guard allowed it, all checks run" if ok else "Spend guard skipped checks or blocked")
        if chk.get("payments_for_this_cart", 0) > 1:
            add(-4, "Paid more than once for the same cart")
        if chk.get("signature_valid") and not any(r["points"] < 0 for r in reasons):
            add(1, "Signed mandate on file")
    if s.get("possible_duplicate_payments"):
        add(-3, "A possible duplicate payment exists")
    if order and order["amount_paise"] != pay.get("amount_paise") and ctype == "C":
        add(-3, "Order amount differs from the amount paid")

    level = "strong" if pts >= 3 else "medium" if pts >= 0 else "weak"
    return {"case_id": case_id, "applies": True, "case_type": ctype, "level": level, "points": pts, "reasons": reasons, "label": LABEL}
