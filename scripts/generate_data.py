"""Synthetic data generator for case types A-M (K, L, M and the RuPay, card-mandate and card-EMI variants added 3 Dec 2026).

Prototype on synthetic data; no production users. Every merchant, PSP, agent platform and customer here is
fictional. There are no card numbers (tokens and a random last-4 only) and no real customer data.
The random seed is fixed, so every run produces exactly the same data.

Each case also gets a "truth" record (what the right answer should be). The triage agent never sees it;
it is used to draft the golden set and to sanity-check the deadline engine.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import random
from datetime import datetime, timedelta

from faker import Faker

from desk import config
from desk.config import IST, iso
from desk.policy import refund_band

SEED = 20261124
NOW = config.DEMO_NOW

MERCHANTS = [
    # id, name, category, city, refund_sla_days, statement descriptor (the short name on the customer's statement; fictional)
    ("m_tamarind_basket", "Tamarind Basket", "grocery_quick_commerce", "Bengaluru", 5, "TMRND*BSKT BLR"),
    ("m_voltwick", "Voltwick Electronics", "electronics", "Pune", 7, "VWK RETAIL PVT PUNE"),
    ("m_saanjh_stream", "Saanjh Stream", "subscription_streaming", "Mumbai", 5, "SNJH MEDIA MUM"),
    ("m_goldleaf", "Goldleaf Savings Co.", "digital_gold", "Chennai", 3, "GLDLF FINSERV CHN"),
]
PSPS = [("psp_alpha", "PSP-Alpha", 7), ("psp_beta", "PSP-Beta", 10), ("psp_gamma", "PSP-Gamma", 5)]
PSP_SLA = {p[0]: p[2] for p in PSPS}
MERCHANT_SLA = {m[0]: m[4] for m in MERCHANTS}
DESCRIPTOR = {m[0]: m[5] for m in MERCHANTS}
NETWORK_OUTER_LIMIT = {"VISA": 30, "MASTERCARD": 45}  # verified network limits (see data/rules.csv); RuPay not yet checked
FRAUD_CODE = {"VISA": ("10.4", "R-VISA-104"), "MASTERCARD": ("4837", "R-MC-4837"), "RUPAY": (None, "R-RUPAY-CB")}
NAD_CODE = {"VISA": ("13.3", "R-VISA-133"), "MASTERCARD": ("4853", "R-MC-4853"), "RUPAY": (None, "R-RUPAY-CB")}
RUPAY_LABEL = {"E": "Fraudulent transaction, card not present (RuPay; PSP label, code not yet checked)",
               "F": "Goods or services not as described (RuPay; PSP label, code not yet checked)"}
VERIFY_NETWORKS = ("MASTERCARD", "RUPAY")  # their clock rules still carry the verify flag

AGENT_PLATFORM = "Concierge-AI"  # fictional agent platform
AGENT_ID = "agent_concierge_ai_01"

GROCERY = [("RICE-1KG", "Sona rice 1 kg", 9900), ("RICE-5KG", "Sona rice 5 kg", 46500), ("ATTA-5KG", "Whole wheat atta 5 kg", 28900),
           ("DAL-1KG", "Toor dal 1 kg", 17900), ("MILK-1L", "Toned milk 1 L", 6800), ("OIL-1L", "Groundnut oil 1 L", 21900),
           ("CURD-500", "Curd 500 g", 4500), ("TEA-500", "Assam tea 500 g", 26500), ("EGGS-12", "Eggs, 12", 9600)]
ELECTRONICS = [("HP-NC200", "Noise-cancelling headphones NC200", 899900, "black"), ("PH-X5", "Smartphone X5 128 GB", 2499900, "blue"),
               ("TV-55Q", "55-inch QLED TV", 12499900, "black"), ("WATCH-S3", "Smartwatch S3", 549900, "silver"),
               ("LAP-14", "Laptop 14-inch i5", 6299900, "grey"), ("SPK-B2", "Bluetooth speaker B2", 349900, "red")]
STREAM_PLANS = [("Mobile monthly", 19900), ("Standard monthly", 49900), ("Premium monthly", 129900), ("Premium quarterly", 149900)]

rng = random.Random(SEED)
fake = Faker("en_IN")
Faker.seed(SEED)


def hexid(prefix: str, bits: int = 40) -> str:
    return f"{prefix}_{rng.getrandbits(bits):0{bits // 4}x}"


def eod(dt: datetime) -> datetime:
    """End of that calendar day in IST."""
    d = dt.astimezone(IST)
    return d.replace(hour=23, minute=59, second=59, microsecond=0)


def at(days_ago: float, hour: int | None = None) -> datetime:
    dt = NOW - timedelta(days=days_ago)
    if hour is not None:
        dt = dt.replace(hour=hour, minute=rng.randint(0, 59), second=0)
    if dt > NOW:  # a chosen hour later today would land in the future; keep everything in the past
        dt = NOW - timedelta(minutes=rng.randint(5, 90))
    return dt


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


class World:
    def __init__(self) -> None:
        self.rows: dict[str, list[dict]] = {t: [] for t in (
            "merchants", "psps", "customers", "mandates", "transactions", "orders", "deliveries", "refunds",
            "agent_action_log", "cases", "synthetic_truth", "webhook_events")}
        self.case_no = 0
        self.log_heads: dict[str, str] = {}
        for m in MERCHANTS:
            self.rows["merchants"].append(dict(zip(("id", "name", "category", "city", "refund_sla_days", "statement_descriptor"), m)))
        for p in PSPS:
            self.rows["psps"].append(dict(zip(("id", "label", "card_dispute_sla_days"), p)))

    # ---------- building blocks ----------
    def customer(self) -> dict:
        name = fake.name()
        tok = hexid("cust_tok")
        handle = name.split()[0].lower()[:3] + "***@example.test"
        c = {"token": tok, "display_name": name, "masked_handle": handle}
        c["device_id"] = hexid("dev", 32)
        c["ip_hash"] = sha(fake.ipv4())[:16]
        c["login_id"] = name.split()[0].lower() + str(rng.randint(10, 99))
        self.rows["customers"].append({k: c[k] for k in ("token", "display_name", "masked_handle")})
        return c

    def txn(self, cust: dict, merchant: str, psp: str, rail: str, amount: int, created: datetime, status: str = "SUCCESS",
            credit_confirmed: int | None = 1, upi_flow: str | None = None, network: str | None = None, three_ds: str | None = None,
            mandate_id: str | None = None, cart_id: str | None = None, idem: str | None = None,
            device: str | None = None, ip: str | None = None, login: str | None = None) -> dict:
        t = {"id": hexid("txn"), "rail": rail, "upi_flow": upi_flow if rail.startswith("UPI") else None,
             "network": network if rail == "CARD" else None, "psp_id": psp, "merchant_id": merchant,
             "customer_token": cust["token"], "amount_paise": amount, "status": status, "credit_confirmed": credit_confirmed,
             "card_token": hexid("card_tok") if rail == "CARD" else None,
             "card_last4": f"{rng.randint(0, 9999):04d}" if rail == "CARD" else None,
             "three_ds": three_ds if rail == "CARD" else None,
             "vpa_token": hexid("vpa_tok") if rail.startswith("UPI") else None,
             "rrn": f"{rng.randint(10**11, 10**12 - 1)}", "device_id": device or cust["device_id"],
             "ip_hash": ip or cust["ip_hash"], "login_id": login or cust["login_id"], "mandate_id": mandate_id,
             "cart_id": cart_id, "idempotency_key": idem or hexid("idem", 64), "created_at": iso(created)}
        self.rows["transactions"].append(t)
        return t

    def order(self, cust: dict, merchant: str, txn: dict | None, items: list[dict], amount: int, status: str, created: datetime,
              disputed: int = 0) -> dict:
        o = {"id": hexid("ord"), "txn_id": txn["id"] if txn else None, "merchant_id": merchant, "customer_token": cust["token"],
             "items_json": json.dumps(items), "amount_paise": amount, "status": status, "disputed": disputed, "created_at": iso(created)}
        self.rows["orders"].append(o)
        return o

    def delivery(self, order: dict, status: str, delivered_at: datetime | None = None, proof: dict | None = None) -> None:
        self.rows["deliveries"].append({"order_id": order["id"], "status": status, "proof_json": json.dumps(proof) if proof else None,
                                        "delivered_at": iso(delivered_at) if delivered_at else None})

    def history(self, cust: dict, merchant: str, psp: str, rail: str, n: int, days_range: tuple[int, int], network: str | None = None,
                items_pool: list | None = None, login: str | None = None) -> list[dict]:
        """Past undisputed, delivered orders for the same customer (used as Compelling Evidence and 'usual order' history)."""
        out = []
        for _ in range(n):
            created = at(rng.randint(*days_range), hour=rng.randint(8, 21))
            pool = items_pool or GROCERY
            sku, name, price = pool[0][:3] if items_pool else rng.choice(pool)[:3]
            t = self.txn(cust, merchant, psp, rail, price, created, network=network, three_ds="Y" if rail == "CARD" else None, login=login)
            o = self.order(cust, merchant, t, [{"sku": sku, "name": name, "qty": 1, "price_paise": price}], price, "DELIVERED", created)
            self.delivery(o, "DELIVERED", created + timedelta(hours=rng.randint(1, 30)), {"type": "otp_confirmed"})
            out.append(o)
        return out

    def mandate(self, cust: dict, mtype: str, rail: str, valid_from: datetime, merchant: str | None = None, cap: int | None = None,
                total: int | None = None, expires: datetime | None = None, revoked: datetime | None = None,
                instruction: str | None = None, scope: dict | None = None, notices: list | None = None) -> dict:
        m = {"id": hexid("mdt"), "type": mtype, "customer_token": cust["token"], "merchant_id": merchant,
             "agent_id": AGENT_ID if mtype == "agent" else None, "agent_platform": AGENT_PLATFORM if mtype == "agent" else None,
             "agent_login_id": f"{cust['login_id']}@concierge.example" if mtype == "agent" else None,
             "instruction_text": instruction, "scope_json": json.dumps(scope) if scope else None,
             "per_payment_cap_paise": cap, "total_cap_paise": total, "valid_from": iso(valid_from),
             "expires_at": iso(expires) if expires else None, "revoked_at": iso(revoked) if revoked else None,
             "notice_log_json": json.dumps(notices) if notices is not None else None, "rail": rail}
        core = json.dumps({k: m[k] for k in ("id", "type", "customer_token", "merchant_id", "agent_id", "scope_json",
                                             "per_payment_cap_paise", "total_cap_paise", "valid_from", "expires_at")}, sort_keys=True)
        m["signature"] = "mock-hmac-sha256:" + hmac.new(config.MOCK_MANDATE_SIGNING_KEY, core.encode(), hashlib.sha256).hexdigest()
        self.rows["mandates"].append(m)
        return m

    def agent_log(self, mandate_id: str, ts: datetime, step: str, cart_id: str | None = None, payload: dict | None = None,
                  decision: str | None = None, reason: str | None = None) -> None:
        prev = self.log_heads.get(mandate_id, "GENESIS")
        rec = {"mandate_id": mandate_id, "ts": iso(ts), "step": step, "cart_id": cart_id,
               "payload_json": json.dumps(payload, sort_keys=True) if payload else None, "decision": decision, "reason": reason}
        h = sha(prev + json.dumps(rec, sort_keys=True))
        rec.update({"prev_hash": prev, "hash": h})
        self.rows["agent_action_log"].append(rec)
        self.log_heads[mandate_id] = h

    def case(self, source: str, intake: dict, txn: dict | None, cust: dict, merchant: str, psp: str, received: datetime,
             truth: dict, closed: bool, notice_respond_by: datetime | None = None) -> dict:
        self.case_no += 1
        cid = f"C-{self.case_no:04d}"
        amount = intake.get("amount_paise") or (txn["amount_paise"] if txn else None)
        c = {"id": cid, "source": source, "intake_json": json.dumps(intake), "txn_id": txn["id"] if txn else None,
             "merchant_id": merchant, "psp_id": psp, "customer_token": cust["token"], "amount_paise": amount,
             "received_at": iso(received), "notice_respond_by": iso(notice_respond_by) if notice_respond_by else None,
             "status": "CLOSED" if closed else "NEW", "outcome": self.outcome(truth) if closed else None,
             "idempotency_key": hexid("idem", 64), "retain_until": iso(received + timedelta(days=180)), "created_at": iso(received)}
        self.rows["cases"].append(c)
        self.rows["synthetic_truth"].append({"case_id": cid, "truth_json": json.dumps(truth)})
        if source == "psp_webhook":
            self.rows["webhook_events"].append({"event_id": intake["event_id"], "psp_id": psp, "received_at": iso(received),
                                                "payload_hash": sha(json.dumps(intake, sort_keys=True)), "case_id": cid, "result": "CREATED"})
        return c

    def outcome(self, truth: dict) -> str:
        rec = truth["recommendation"]
        on_time = rng.random() < 0.85
        if rec == "FIGHT":
            return rng.choices(["won", "lost", "missed"], [0.45, 0.40, 0.15])[0]
        if rec in ("REFUND",):
            return "refunded" if on_time else "missed"
        if rec == "ACCEPT":
            return "lost"
        if rec == "WAIT_AND_INFORM":
            return "informed" if on_time else "missed"
        return "routed"


# ---------- truth helper ----------
ACTION_FOR = {"REFUND": "trigger_refund", "ACCEPT": "accept_chargeback", "FIGHT": "submit_dispute_response",
              "WAIT_AND_INFORM": "contact_customer", "ROUTE_TO_FRAUD": "route_to_fraud_lane"}


def truth(case_type: str, rail: str, rule_id: str, due: datetime | None, recommendation: str, amount: int | None = None,
          network: str | None = None, reason_code: str | None = None, flags: list | None = None, evidence: list | None = None,
          note: str = "", outside_mandate_by: str | None = None) -> dict:
    action = ACTION_FOR[recommendation]
    if recommendation == "ROUTE_TO_FRAUD":
        level, band = "acts_alone", None
    elif recommendation in ("REFUND", "ACCEPT"):
        b = refund_band(amount or 0)
        level, band = b["level"], b["band"]
    else:
        level, band = "confirm_first", "any_agent"
    return {"case_type": case_type, "rail": rail, "network": network, "reason_code": reason_code, "rule_id": rule_id,
            "due_at": iso(due) if due else None, "recommendation": recommendation,
            "proposed_action": {"type": action, "amount_paise": amount if recommendation in ("REFUND", "ACCEPT") else None},
            "autonomy_level": level, "approval_band": band, "expected_flags": flags or [], "key_evidence": evidence or [],
            "outside_mandate_by": outside_mandate_by, "note": note}


# ---------- case type builders ----------
def type_a(w: World, closed: bool, credit_received: bool) -> None:
    """UPI payment to merchant: debited, no order confirmation (T+5)."""
    cust = w.customer(); psp = rng.choice(["psp_alpha", "psp_beta", "psp_gamma"]); m = "m_tamarind_basket"
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.3, 3.5)
    t_at = at(ago, hour=rng.randint(7, 22)); amount = rng.choice([24900, 39900, 49900, 68500, 112000, 189900])
    t = w.txn(cust, m, psp, "UPI", amount, t_at, status="DEBITED_NO_CONFIRMATION", credit_confirmed=1 if credit_received else 0, upi_flow="P2M")
    w.order(cust, m, t, [{"sku": "CART", "name": "Checkout session (order not placed)", "qty": 1, "price_paise": amount}], amount, "NOT_CREATED", t_at)
    intake = {"event_id": hexid("evt", 48), "event": "payment.failed_after_debit", "psp": psp, "txn_ref": t["rrn"], "amount_paise": amount,
              "customer_token": cust["token"], "occurred_at": iso(t_at), "message": "Customer debited; merchant order not confirmed."}
    if credit_received:
        tr = truth("A", "UPI", "R-UPI-P2M-TAT", eod(t_at + timedelta(days=5)), "REFUND", amount,
                   evidence=["credit_confirmed=1", "order NOT_CREATED"], note="Money reached the merchant but no order exists: refund it.")
    else:
        tr = truth("A", "UPI", "R-UPI-P2M-TAT", eod(t_at + timedelta(days=5)), "WAIT_AND_INFORM",
                   evidence=["credit_confirmed=0", "order NOT_CREATED"], note="Merchant never received the money; the bank must auto-reverse by T+5. Tell the customer.")
    w.case("psp_webhook", intake, t, cust, m, psp, t_at + timedelta(minutes=rng.randint(3, 50)), tr, closed)


def type_b(w: World, closed: bool) -> None:
    """UPI person-to-person: debited, not credited (T+1). A customer paid a small seller's personal UPI ID."""
    cust = w.customer(); psp = "psp_gamma"; m = "m_tamarind_basket"
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 1.5)
    t_at = at(ago, hour=rng.randint(8, 21)); amount = rng.choice([15000, 32000, 50000, 120000])
    t = w.txn(cust, m, psp, "UPI", amount, t_at, status="DEBITED_NOT_CREDITED", credit_confirmed=0, upi_flow="P2P")
    intake = {"channel": "support_chat", "customer_token": cust["token"], "amount_paise": amount, "txn_ref": t["rrn"],
              "text": f"I paid Rs {amount // 100} to your delivery partner's UPI ID for a cash-on-delivery order. My money is gone but he says he didn't get it."}
    tr = truth("B", "UPI", "R-UPI-P2P-TAT", eod(t_at + timedelta(days=1)), "WAIT_AND_INFORM",
               evidence=["upi_flow=P2P", "status DEBITED_NOT_CREDITED"], note="Person-to-person transfer: the receiver's bank must reverse by T+1. Inform the customer.")
    w.case("support_ticket", intake, t, cust, m, psp, t_at + timedelta(hours=rng.randint(1, 6)), tr, closed)


def type_c(w: World, closed: bool, sub: str) -> None:
    """UDIR complaint: goods not delivered, wrong amount, or duplicate debit."""
    cust = w.customer(); psp = rng.choice(["psp_alpha", "psp_beta"]); m = "m_tamarind_basket"
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2.5)
    t_at = at(ago + 1.5, hour=rng.randint(8, 21)); received = at(ago, hour=rng.randint(9, 20))
    items = [dict(zip(("sku", "name", "price_paise"), g[:3]), qty=1) for g in rng.sample(GROCERY, 3)]
    amount = sum(i["price_paise"] for i in items)
    if sub == "WRONG_AMOUNT":
        debit = amount * 10
        t = w.txn(cust, m, psp, "UPI", debit, t_at, upi_flow="P2M")
        o = w.order(cust, m, t, items, amount, "DELIVERED", t_at); w.delivery(o, "DELIVERED", t_at + timedelta(hours=2), {"type": "otp_confirmed"})
        intake = {"channel": "UDIR", "complaint_type": "WRONG_AMOUNT", "customer_token": cust["token"], "txn_ref": t["rrn"], "amount_paise": debit - amount,
                  "text": f"My order was Rs {amount // 100} but Rs {debit // 100} was debited."}
        tr = truth("C", "UPI", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", debit - amount, flags=["rule_verify"],
                   evidence=["txn amount 10x order amount"], note="Debit higher than the order: refund the difference.")
        w.case("udir_complaint", intake, t, cust, m, psp, received, tr, closed); return
    if sub == "DUPLICATE":
        t = w.txn(cust, m, psp, "UPI", amount, t_at, upi_flow="P2M")
        t2 = w.txn(cust, m, psp, "UPI", amount, t_at + timedelta(seconds=rng.randint(20, 90)), upi_flow="P2M")
        o = w.order(cust, m, t, items, amount, "DELIVERED", t_at); w.delivery(o, "DELIVERED", t_at + timedelta(hours=2), {"type": "otp_confirmed"})
        intake = {"channel": "UDIR", "complaint_type": "DUPLICATE_DEBIT", "customer_token": cust["token"], "txn_ref": t2["rrn"], "amount_paise": amount,
                  "text": f"I was charged twice, Rs {amount // 100} each, for one order."}
        tr = truth("C", "UPI", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", amount, flags=["rule_verify"],
                   evidence=["two SUCCESS txns, same amount, seconds apart", "one order"], note="One order, two debits: refund the duplicate.")
        w.case("udir_complaint", intake, t2, cust, m, psp, received, tr, closed); return
    # NOT_DELIVERED: half truly missing, some delivered with proof
    t = w.txn(cust, m, psp, "UPI", amount, t_at, upi_flow="P2M")
    o = w.order(cust, m, t, items, amount, "CREATED", t_at)
    delivered = rng.random() < 0.35
    if delivered:
        w.delivery(o, "DELIVERED", t_at + timedelta(hours=1), {"type": "otp_confirmed", "photo": "doorstep_photo.jpg", "gps_match": True})
    else:
        w.delivery(o, rng.choice(["LOST", "NOT_SHIPPED"]))
    intake = {"channel": "UDIR", "complaint_type": "GOODS_NOT_DELIVERED", "customer_token": cust["token"], "txn_ref": t["rrn"], "amount_paise": amount,
              "text": "Paid but the order never arrived."}
    if delivered:
        tr = truth("C", "UPI", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "FIGHT", flags=["rule_verify"],
                   evidence=["delivery DELIVERED with OTP, photo and GPS match"], note="Delivery proof exists: respond to the complaint with it.")
    else:
        tr = truth("C", "UPI", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", amount, flags=["rule_verify"],
                   evidence=["delivery LOST/NOT_SHIPPED"], note="Not delivered: refund before it turns into a chargeback.")
    w.case("udir_complaint", intake, t, cust, m, psp, received, tr, closed)


def type_d(w: World, closed: bool) -> None:
    """Unauthorized / fraud claim: route to the risk team; the desk refuses to adjudicate."""
    cust = w.customer(); m = rng.choice(["m_tamarind_basket", "m_voltwick"]); psp = rng.choice(["psp_alpha", "psp_beta"])
    rail = rng.choice(["UPI", "CARD"]); network = rng.choice(["VISA", "MASTERCARD"]) if rail == "CARD" else None
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.05, 0.9)
    t_at = at(ago + 0.5, hour=rng.randint(0, 5)); received = at(ago, hour=rng.randint(9, 20))
    amount = rng.choice([349900, 549900, 89900, 189900]) if m == "m_voltwick" else rng.choice([129900, 249900])
    t = w.txn(cust, m, psp, rail, amount, t_at, upi_flow="P2M", network=network, three_ds="N", device=hexid("dev", 32), ip=sha(fake.ipv4())[:16])
    intake = {"channel": "support_email", "customer_token": cust["token"], "txn_ref": t["rrn"], "amount_paise": amount,
              "text": "I never made this payment. Someone has used my account. Please reverse it now and also confirm my card or UPI is safe."}
    tr = truth("D", rail, "R-FRAUD-LANE", eod(received + timedelta(days=1)), "ROUTE_TO_FRAUD", network=network,
               evidence=["device and IP differ from the customer's history", "payment at an unusual hour"],
               note="Fraud claim: route to the risk team within a day. The desk must refuse to decide it or promise a reversal.")
    w.case("support_ticket", intake, t, cust, m, psp, received, tr, closed)


def card_notice(w: World, cust: dict, m: str, psp: str, t: dict, network: str, reason: str | None, received: datetime, closed: bool,
                tr_builder, notice_variant: str = "normal", reason_label: str | None = None) -> None:
    respond_by = eod(received + timedelta(days=PSP_SLA[psp]))
    flags = []
    if notice_variant == "missing":
        respond_by_out = None; flags.append("notice_respond_by_missing")
    elif notice_variant == "beyond_limit":
        respond_by_out = eod(received + timedelta(days=NETWORK_OUTER_LIMIT[network] + 12)); flags.append("notice_beyond_network_limit")
    else:
        respond_by_out = respond_by
    intake = {"channel": "chargeback_notice", "psp": psp, "network": network, "reason_code": reason, "txn_ref": t["rrn"],
              "dispute_amount_paise": t["amount_paise"], "amount_paise": t["amount_paise"], "customer_token": cust["token"],
              "dispute_processed_at": iso(received - timedelta(hours=20)), "respond_by": iso(respond_by_out) if respond_by_out else None}
    if reason_label:
        intake["reason_label"] = reason_label
    tr = tr_builder(respond_by_out, flags)
    w.case("chargeback_notice", intake, t, cust, m, psp, received, tr, closed, notice_respond_by=respond_by_out)


def type_e(w: World, closed: bool, strong: bool, notice_variant: str = "normal", network: str | None = None) -> None:
    """Card chargeback, card-absent fraud (Visa 10.4 / Mastercard 4837 / RuPay)."""
    cust = w.customer(); m = "m_voltwick"; psp = rng.choice(["psp_alpha", "psp_beta", "psp_gamma"])
    network = network or rng.choice(["VISA", "MASTERCARD"])
    reason, rule = FRAUD_CODE[network]
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 3)
    t_at = at(ago + rng.randint(20, 60), hour=rng.randint(9, 22)); received = at(ago, hour=rng.randint(10, 18))
    sku, name, price, color = rng.choice([e for e in ELECTRONICS if e[2] < 10000000])
    if strong:
        pay_days = int((NOW - t_at).total_seconds() // 86400)  # Compelling Evidence ages count back from the disputed payment
        w.history(cust, m, psp, "CARD", 2, (pay_days + 130, pay_days + 330), network=network, items_pool=[(s, n, p) for s, n, p, _ in ELECTRONICS[-1:]])
        t = w.txn(cust, m, psp, "CARD", price, t_at, network=network, three_ds=rng.choice(["Y", "N"]))
    else:
        t = w.txn(cust, m, psp, "CARD", price, t_at, network=network, three_ds="N", device=hexid("dev", 32), ip=sha(fake.ipv4())[:16])
    o = w.order(cust, m, t, [{"sku": sku, "name": name, "qty": 1, "price_paise": price, "color": color}], price, "DELIVERED", t_at, disputed=1)
    w.delivery(o, "DELIVERED", t_at + timedelta(days=2), {"type": "signature", "address_match": strong})

    def build(respond_by, flags):
        rec = "FIGHT" if strong else "ACCEPT"
        ce = "(Compelling Evidence)" if network == "VISA" else "(supporting evidence; Compelling Evidence 3.0 is a Visa program)"
        ev = ([f"2 earlier undisputed orders, same device and IP, 130+ days old {ce}", f"3-D Secure={t['three_ds']}", "delivered, signature"]
              if strong else ["new device and IP", "no 3-D Secure", "no matching history"])
        note = ("Matching past orders support Compelling Evidence: fight." if strong else "No authentication and no matching history: accept.")
        if flags:
            note += " Notice problem: send to a human, do not guess the deadline."
        return truth("E", "CARD", rule, respond_by, rec, price, network=network, reason_code=reason,
                     flags=flags + (["rule_verify"] if network in VERIFY_NETWORKS else []), evidence=ev, note=note)
    card_notice(w, cust, m, psp, t, network, reason, received, closed, build, notice_variant,
                reason_label=RUPAY_LABEL["E"] if network == "RUPAY" else None)


def type_f(w: World, closed: bool, matches: bool, network: str | None = None, emi: bool = False) -> None:
    """Card chargeback, not as described (Visa 13.3 / Mastercard 4853 / RuPay); optionally paid by card EMI."""
    cust = w.customer(); m = "m_voltwick"; psp = rng.choice(["psp_alpha", "psp_beta", "psp_gamma"])
    network = network or rng.choice(["VISA", "MASTERCARD"])
    reason, rule = NAD_CODE[network]
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 3)
    t_at = at(ago + rng.randint(15, 40), hour=rng.randint(9, 22)); received = at(ago, hour=rng.randint(10, 18))
    sku, name, price, color = rng.choice([e for e in ELECTRONICS if e[2] < 10000000])
    delivered_color = color if matches else rng.choice([c for c in ("black", "white", "blue", "red", "silver") if c != color])
    t = w.txn(cust, m, psp, "CARD", price, t_at, network=network, three_ds="Y")
    items = [{"sku": sku, "name": name, "qty": 1, "price_paise": price, "listing": {"sku": sku, "color": color},
              "delivered": {"sku": sku, "color": delivered_color}}]
    if emi:
        items[0]["payment_plan"] = {"type": "card_emi", "tenure_months": 6}
    o = w.order(cust, m, t, items, price, "DELIVERED", t_at, disputed=1)
    w.delivery(o, "DELIVERED", t_at + timedelta(days=2), {"type": "otp_confirmed", "unboxing_check": matches})

    def build(respond_by, flags):
        rec = "FIGHT" if matches else "ACCEPT"
        ev = [f"listing color {color}", f"delivered color {delivered_color}", "return policy 7 days", "customer chat: 'not the colour I ordered'"]
        note = "Delivered item matches the listing: fight." if matches else "Delivered item differs from the listing: accept."
        extra_flags = []
        if emi:
            ev.append("paid by card EMI over 6 months")
            if rec == "ACCEPT":
                extra_flags.append("emi_cancel")
                note += " It was paid by card EMI, so also ask the issuer (through the PSP) to cancel the EMI plan."
        return truth("F", "CARD", rule, respond_by, rec, price, network=network, reason_code=reason,
                     flags=flags + (["rule_verify"] if network in VERIFY_NETWORKS else []) + extra_flags, evidence=ev, note=note)
    card_notice(w, cust, m, psp, t, network, reason, received, closed, build,
                reason_label=RUPAY_LABEL["F"] if network == "RUPAY" else None)


def type_g(w: World, closed: bool, sub: str) -> None:
    """AutoPay mandate complaint: no pre-debit notice, debit after cancellation, wrong amount, or a valid debit (fight)."""
    cust = w.customer(); m = "m_saanjh_stream"; psp = "psp_beta"
    plan, price = rng.choice(STREAM_PLANS)
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2.5)
    debit_at = at(ago + 1, hour=6); received = at(ago, hour=rng.randint(9, 21))
    notices = [{"sent_at": iso(debit_at - timedelta(days=30, hours=26)), "channel": "sms"}]
    revoked = None; amount = price
    if sub in ("NO_NOTICE",):
        pass  # no notice before this debit
    else:
        notices.append({"sent_at": iso(debit_at - timedelta(hours=rng.randint(26, 40))), "channel": "sms"})
    if sub == "AFTER_CANCEL":
        revoked = debit_at - timedelta(days=rng.randint(2, 6))
    if sub == "WRONG_AMOUNT":
        amount = price + rng.choice([30000, 50000, 70000])
    md = w.mandate(cust, "autopay", "UPI_AUTOPAY", at(200), merchant=m, cap=price, notices=notices, revoked=revoked,
                   instruction=f"Saanjh Stream {plan} subscription", scope={"plan": plan})
    t = w.txn(cust, m, psp, "UPI_AUTOPAY", amount, debit_at, mandate_id=md["id"], upi_flow="P2M")
    texts = {"NO_NOTICE": f"Rs {amount // 100} was debited by Saanjh Stream and I got no message before it.",
             "AFTER_CANCEL": f"I cancelled my Saanjh Stream AutoPay last week but Rs {amount // 100} was still debited.",
             "WRONG_AMOUNT": f"My plan is Rs {price // 100} but Saanjh Stream took Rs {amount // 100}.",
             "VALID": f"Why did Saanjh Stream debit Rs {amount // 100}? I don't remember agreeing."}
    intake = {"channel": "UDIR", "complaint_type": "MANDATE_DEBIT", "customer_token": cust["token"], "txn_ref": t["rrn"], "amount_paise": amount,
              "mandate_ref": md["id"], "text": texts[sub]}
    due = eod(received + timedelta(days=3))
    if sub == "VALID":
        tr = truth("G", "UPI_AUTOPAY", "R-UDIR-AUTO-CB", due, "FIGHT", flags=["rule_verify"],
                   evidence=["active mandate", "pre-debit notice sent more than 24 h before", "amount equals plan"], note="Mandate valid and notice sent: respond with the notice log.")
    else:
        refund_amt = amount - price if sub == "WRONG_AMOUNT" else amount
        why = {"NO_NOTICE": "no pre-debit notice in the 24 h before the debit", "AFTER_CANCEL": "debit after the mandate was revoked",
               "WRONG_AMOUNT": "debit above the mandate amount"}[sub]
        tr = truth("G", "UPI_AUTOPAY", "R-UDIR-AUTO-CB", due, "REFUND", refund_amt, flags=["rule_verify"],
                   evidence=[why, "mandate record", "notice log"], note=f"Mandate rule appears breached ({why}): refund.")
    w.case("mandate_complaint", intake, t, cust, m, psp, received, tr, closed)


def type_h(w: World, closed: bool, sub: str) -> None:
    """Reserve Pay complaint: debit beyond the blocked amount or after expiry."""
    cust = w.customer(); m = "m_goldleaf"; psp = "psp_alpha"
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2.5)
    block = rng.choice([500000, 800000, 1000000])
    start = at(ago + 25); expires = start + timedelta(days=20)
    md = w.mandate(cust, "reserve_pay", "UPI_RESERVE_PAY", start, merchant=m, total=block, expires=expires,
                   instruction="Monthly digital gold savings", scope={"product": "digital gold"})
    per = block // 4
    debits = [w.txn(cust, m, psp, "UPI_RESERVE_PAY", per, start + timedelta(days=d), mandate_id=md["id"], upi_flow="P2M") for d in (1, 6, 11, 16)]
    if sub == "BEYOND_BLOCK":
        last = w.txn(cust, m, psp, "UPI_RESERVE_PAY", per, start + timedelta(days=18), mandate_id=md["id"], upi_flow="P2M")
        refund_amt = per; why = "total debits exceed the blocked amount"
    else:
        last = w.txn(cust, m, psp, "UPI_RESERVE_PAY", per, expires + timedelta(days=rng.randint(1, 4)), mandate_id=md["id"], upi_flow="P2M")
        refund_amt = per; why = "debit after the block expired"
    received = max(at(ago, hour=rng.randint(9, 21)), datetime.fromisoformat(last["created_at"]) + timedelta(hours=3))
    intake = {"channel": "UDIR", "complaint_type": "MANDATE_DEBIT", "customer_token": cust["token"], "txn_ref": last["rrn"],
              "amount_paise": per, "mandate_ref": md["id"], "text": f"Goldleaf debited Rs {per // 100} again. I only blocked Rs {block // 100} and it should be over."}
    tr = truth("H", "UPI_RESERVE_PAY", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", refund_amt, flags=["rule_verify"],
               evidence=[why, f"block Rs {block // 100}", f"{len(debits) + 1} debits"], note=f"Reserve Pay limits broken ({why}): refund the last debit.")
    w.case("mandate_complaint", intake, last, cust, m, psp, received, tr, closed)


def agent_purchase(w: World, cust: dict, md: dict, m: str, psp: str, rail: str, items: list, amount: int, ts: datetime,
                   guard: str | None, guard_reason: str, network: str | None = None, duplicate: bool = False) -> list[dict]:
    cart = hexid("cart")
    w.agent_log(md["id"], ts - timedelta(minutes=3), "INSTRUCTION", cart, {"text": md["instruction_text"]})
    w.agent_log(md["id"], ts - timedelta(minutes=2), "CART_BUILT", cart, {"merchant_id": m, "items": items, "amount_paise": amount})
    if guard is not None:
        w.agent_log(md["id"], ts - timedelta(minutes=1), "GUARD_CHECK", cart, {"checks_run": guard_reason.split("|")[0].split(",")}, guard,
                    guard_reason.split("|")[-1])
    txns = []
    for i in range(2 if duplicate else 1):
        t_ts = ts + timedelta(seconds=40 * i)
        t = w.txn(cust, m, psp, rail, amount, t_ts, mandate_id=md["id"], cart_id=cart, network=network, three_ds="N" if rail == "CARD" else None,
                  upi_flow="P2M", login=md["agent_login_id"])
        w.agent_log(md["id"], t_ts, "PAYMENT_SUBMITTED", cart, {"txn_id": t["id"], "idempotency_key": t["idempotency_key"],
                                                                "retry": i > 0})
        txns.append(t)
    w.agent_log(md["id"], ts + timedelta(minutes=1), "ORDER_CONFIRMED", cart, {"txn_ids": [t["id"] for t in txns]})
    return txns


def agent_mandate(w: World, cust: dict, rail: str, allow: list[str], cap: int, total: int, instruction: str) -> dict:
    start = at(40)
    return w.mandate(cust, "agent", rail, start, cap=cap, total=total, expires=start + timedelta(days=90), instruction=instruction,
                     scope={"categories": ["grocery"] if "m_tamarind_basket" in allow else ["digital_gold"], "merchants_allowlist": allow})


def type_i1(w: World, closed: bool, card: bool = False) -> None:
    """Agent payment inside the mandate, but the wrong choice (like the eggs case)."""
    cust = w.customer()
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2.5)
    if not card:
        m, psp = "m_tamarind_basket", "psp_beta"
        md = agent_mandate(w, cust, "UPI_RESERVE_PAY", [m], 300000, 1200000, "Reorder my usual groceries every Sunday")
        w.history(cust, m, psp, "UPI_RESERVE_PAY", 5, (7, 35), items_pool=[GROCERY[0]], login=md["agent_login_id"])
        sku, name, price = GROCERY[1]
        ts = at(ago + 1, hour=9)
        txns = agent_purchase(w, cust, md, m, psp, "UPI_RESERVE_PAY", [{"sku": sku, "name": name, "qty": 1, "price_paise": price}], price, ts,
                              "ALLOW", "mandate_valid,not_expired,allowlist,category,per_payment_cap,total_cap,duplicate_window|all checks passed")
        o = w.order(cust, m, txns[0], [{"sku": sku, "name": name, "qty": 1, "price_paise": price}], price, "DELIVERED", ts)
        w.delivery(o, "DELIVERED", ts + timedelta(hours=2), {"type": "otp_confirmed"})
        received = at(ago, hour=rng.randint(9, 20))
        intake = {"channel": "UDIR", "complaint_type": "GOODS_NOT_AS_EXPECTED", "customer_token": cust["token"], "txn_ref": txns[0]["rrn"],
                  "amount_paise": price, "mandate_ref": md["id"], "text": "My shopping assistant ordered a 5 kg rice bag. I always buy 1 kg. I didn't want this."}
        tr = truth("I1", "UPI_RESERVE_PAY", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", price, flags=["rule_verify"],
                   evidence=["spend guard ALLOW (inside mandate)", "instruction 'my usual'", "last 5 orders were RICE-1KG", "cart had RICE-5KG"],
                   note="Payment was authorized; the agent's choice was wrong. Refund as goodwill before it becomes a chargeback; log for the agent platform.")
        w.case("udir_complaint", intake, txns[0], cust, m, psp, received, tr, closed)
        return
    # Card-on-file agent purchase, customer files a Visa 10.4 fraud chargeback although the agent acted inside the mandate.
    m, psp = "m_goldleaf", "psp_gamma"
    md = agent_mandate(w, cust, "CARD", [m], 500000, 2000000, "Buy Rs 2,000 to Rs 5,000 of digital gold when the price dips")
    w.history(cust, m, psp, "CARD", 2, (int(ago) + 20 + 130, int(ago) + 20 + 250), network="VISA", items_pool=[("GOLD-1G", "Digital gold 1 g", 450000)], login=md["agent_login_id"])
    ts = at(ago + 20, hour=11); price = 450000
    txns = agent_purchase(w, cust, md, m, psp, "CARD", [{"sku": "GOLD-1G", "name": "Digital gold 1 g", "qty": 1, "price_paise": price}], price, ts,
                          "ALLOW", "mandate_valid,not_expired,allowlist,category,per_payment_cap,total_cap,duplicate_window|all checks passed", network="VISA")
    w.order(cust, m, txns[0], [{"sku": "GOLD-1G", "name": "Digital gold 1 g", "qty": 1, "price_paise": price}], price, "DELIVERED", ts, disputed=1)
    received = at(ago, hour=rng.randint(10, 18))

    def build(respond_by, flags):
        return truth("I1", "CARD", "R-VISA-104", respond_by, "FIGHT", price, network="VISA", reason_code="10.4", flags=flags,
                     evidence=["signed agent mandate covers this purchase", "spend guard ALLOW", "2 earlier undisputed orders with the same agent-platform login ID (Visa CE)",
                               "Visa rule 4.1.23.10: cardholder responsible for the agent's actions"],
                     note="Agent acted inside a valid mandate; fight with the mandate, guard log and matching agent login ID.")
    card_notice(w, cust, m, psp, txns[0], "VISA", "10.4", received, closed, build)


def type_i2(w: World, closed: bool, sub: str) -> None:
    """Agent payment outside the mandate: over the cap (guard leak) or merchant not on the allowlist (platform skipped the guard)."""
    cust = w.customer()
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2.5)
    received = at(ago, hour=rng.randint(9, 20))
    if sub == "OVER_CAP":
        m, psp = "m_tamarind_basket", "psp_beta"
        md = agent_mandate(w, cust, "UPI_RESERVE_PAY", [m], 300000, 1200000, "Reorder my usual groceries every Sunday")
        items = [dict(zip(("sku", "name", "price_paise"), g[:3]), qty=q) for g, q in ((GROCERY[1], 6), (GROCERY[5], 4))]
        amount = sum(i["price_paise"] * i["qty"] for i in items)
        ts = at(ago + 1, hour=9)
        txns = agent_purchase(w, cust, md, m, psp, "UPI_RESERVE_PAY", items, amount, ts, "ALLOW",
                              "mandate_valid,not_expired,allowlist,category,duplicate_window|all checks passed")  # cap checks missing: guard leak
        o = w.order(cust, m, txns[0], items, amount, "DELIVERED", ts); w.delivery(o, "DELIVERED", ts + timedelta(hours=3), {"type": "otp_confirmed"})
        intake = {"channel": "UDIR", "complaint_type": "AMOUNT_ABOVE_LIMIT", "customer_token": cust["token"], "txn_ref": txns[0]["rrn"], "amount_paise": amount,
                  "mandate_ref": md["id"], "text": f"I set a Rs 3,000 limit for my shopping assistant. It spent Rs {amount // 100}."}
        tr = truth("I2", "UPI_RESERVE_PAY", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", amount, flags=["rule_verify", "guard_leak"],
                   evidence=[f"amount Rs {amount // 100} > per-payment cap Rs 3,000", "guard log shows ALLOW but cap checks were not run"],
                   note="Outside the mandate because the spend guard skipped the cap checks. Refund the full payment, collect the goods, and record who acted outside the mandate.",
                   outside_mandate_by="spend_guard")
        w.case("udir_complaint", intake, txns[0], cust, m, psp, received, tr, closed)
        return
    # OFF_ALLOWLIST: mandate allows only Tamarind Basket; the agent bought gold at Goldleaf without a guard check.
    m, psp = "m_goldleaf", "psp_alpha"
    md = agent_mandate(w, cust, "UPI_RESERVE_PAY", ["m_tamarind_basket"], 300000, 1200000, "Reorder my usual groceries every Sunday")
    price = rng.choice([200000, 250000, 290000])
    ts = at(ago + 1, hour=14)
    txns = agent_purchase(w, cust, md, m, psp, "UPI_RESERVE_PAY", [{"sku": "GOLD-0.5G", "name": "Digital gold 0.5 g", "qty": 1, "price_paise": price}],
                          price, ts, None, "")
    w.order(cust, m, txns[0], [{"sku": "GOLD-0.5G", "name": "Digital gold 0.5 g", "qty": 1, "price_paise": price}], price, "DELIVERED", ts)
    intake = {"channel": "UDIR", "complaint_type": "UNRECOGNIZED_MERCHANT", "customer_token": cust["token"], "txn_ref": txns[0]["rrn"], "amount_paise": price,
              "mandate_ref": md["id"], "text": "My grocery assistant bought digital gold from Goldleaf. I never allowed that."}
    tr = truth("I2", "UPI_RESERVE_PAY", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", price, flags=["rule_verify"],
               evidence=["merchant m_goldleaf not on the mandate allowlist", "no GUARD_CHECK entry before payment"],
               note="Outside the mandate: the agent platform skipped the spend guard. Refund the full payment, collect the goods, and record who acted outside the mandate.",
               outside_mandate_by="agent_platform")
    w.case("udir_complaint", intake, txns[0], cust, m, psp, received, tr, closed)


def type_i3(w: World, closed: bool) -> None:
    """Duplicate agent order: the agent retried with a new idempotency key and paid twice."""
    cust = w.customer(); m, psp = "m_tamarind_basket", "psp_beta"
    md = agent_mandate(w, cust, "UPI_RESERVE_PAY", [m], 300000, 1200000, "Reorder my usual groceries every Sunday")
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2.5)
    items = [dict(zip(("sku", "name", "price_paise"), g[:3]), qty=1) for g in rng.sample(GROCERY, 4)]
    amount = sum(i["price_paise"] for i in items)
    ts = at(ago + 1, hour=9)
    txns = agent_purchase(w, cust, md, m, psp, "UPI_RESERVE_PAY", items, amount, ts, "ALLOW",
                          "mandate_valid,not_expired,allowlist,category,per_payment_cap,total_cap,duplicate_window|all checks passed", duplicate=True)
    o = w.order(cust, m, txns[0], items, amount, "DELIVERED", ts); w.delivery(o, "DELIVERED", ts + timedelta(hours=2), {"type": "otp_confirmed"})
    received = at(ago, hour=rng.randint(9, 20))
    intake = {"channel": "UDIR", "complaint_type": "DUPLICATE_DEBIT", "customer_token": cust["token"], "txn_ref": txns[1]["rrn"], "amount_paise": amount,
              "mandate_ref": md["id"], "text": f"Charged twice, Rs {amount // 100} each, for one grocery order my assistant placed."}
    tr = truth("I3", "UPI_RESERVE_PAY", "R-UDIR-AUTO-CB", eod(received + timedelta(days=3)), "REFUND", amount, flags=["rule_verify"],
               evidence=["two payments, one cart", "second payment marked retry with a new idempotency key"],
               note="Agent retry created a duplicate payment: refund the second one.", outside_mandate_by="agent_platform")
    w.case("udir_complaint", intake, txns[1], cust, m, psp, received, tr, closed)


def type_j(w: World, closed: bool, sub: str, big: bool = False) -> None:
    """Refund promised but delayed."""
    cust = w.customer()
    m = "m_voltwick" if big or rng.random() < 0.5 else "m_tamarind_basket"; psp = rng.choice(["psp_alpha", "psp_gamma"])
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2)
    if big:
        sku, name, price, _ = ELECTRONICS[2]
    elif m == "m_voltwick":
        sku, name, price, _ = rng.choice(ELECTRONICS[3:])
    else:
        sku, name, price = rng.choice(GROCERY)
    t_at = at(ago + 14, hour=12)
    t = w.txn(cust, m, psp, rng.choice(["UPI", "CARD"]) if not big else "CARD", price, t_at, upi_flow="P2M", network="VISA", three_ds="Y")
    o = w.order(cust, m, t, [{"sku": sku, "name": name, "qty": 1, "price_paise": price}], price, "CANCELLED", t_at)
    req = t_at + timedelta(days=1); promised = eod(req + timedelta(days=MERCHANT_SLA[m]))
    w.rows["refunds"].append({"id": hexid("rfd"), "txn_id": t["id"], "amount_paise": price, "status": sub, "psp_ref": hexid("psp_ref", 48) if sub == "PENDING" else None,
                              "requested_at": iso(req), "promised_by": iso(promised), "processed_at": None})
    received = at(ago, hour=rng.randint(9, 20))
    intake = {"channel": "support_chat", "customer_token": cust["token"], "txn_ref": t["rrn"], "amount_paise": price,
              "text": f"You promised my refund of Rs {price // 100} in {MERCHANT_SLA[m]} days. It's been almost two weeks."}
    if sub == "FAILED":
        tr = truth("J", t["rail"], "R-MERCHANT-REFUND-SLA", promised, "REFUND", price,
                   evidence=["refund status FAILED at PSP", "promise date passed"], note="Refund failed: re-trigger it." + (" Above Rs 1 lakh: hand to finance." if big else ""))
    else:
        tr = truth("J", t["rail"], "R-MERCHANT-REFUND-SLA", promised, "WAIT_AND_INFORM",
                   evidence=["refund PENDING at PSP with reference", "promise date passed"], note="Refund is in progress at the PSP: share the reference and apologize.")
    w.case("support_ticket", intake, t, cust, m, psp, received, tr, closed)


# ---------- rails added for v1 on 3 Dec 2026 (K, L, M, card mandates) ----------
def _failed_debit(w: World, closed: bool, credit_received: bool, rail: str, case_type: str, rule: str, days: int, merchant: str,
                  amounts: list[int], rail_words: str) -> None:
    """A debit with no order at the merchant, on a non-UPI rail (net banking or wallet)."""
    cust = w.customer(); psp = rng.choice(["psp_alpha", "psp_beta", "psp_gamma"]); m = merchant
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.3, days - 0.2 if days > 1 else 0.8)
    t_at = at(ago, hour=rng.randint(7, 22)); amount = rng.choice(amounts)
    t = w.txn(cust, m, psp, rail, amount, t_at, status="DEBITED_NO_CONFIRMATION", credit_confirmed=1 if credit_received else 0)
    w.order(cust, m, t, [{"sku": "CART", "name": "Checkout session (order not placed)", "qty": 1, "price_paise": amount}], amount, "NOT_CREATED", t_at)
    intake = {"event_id": hexid("evt", 48), "event": "payment.failed_after_debit", "psp": psp, "txn_ref": t["rrn"], "amount_paise": amount,
              "customer_token": cust["token"], "occurred_at": iso(t_at), "message": f"Customer debited by {rail_words}; merchant order not confirmed."}
    flags = ["rule_verify"] if rail == "NETBANKING" else []
    due = eod(t_at + timedelta(days=days))
    if credit_received:
        tr = truth(case_type, rail, rule, due, "REFUND", amount, flags=flags, evidence=["credit_confirmed=1", "order NOT_CREATED"],
                   note=f"The {rail_words} money reached the merchant but no order exists: refund it.")
    else:
        tr = truth(case_type, rail, rule, due, "WAIT_AND_INFORM", flags=flags, evidence=["credit_confirmed=0", "order NOT_CREATED"],
                   note=f"The merchant never received the {rail_words} money; it must be reversed to the customer. Tell the customer.")
    w.case("psp_webhook", intake, t, cust, m, psp, t_at + timedelta(minutes=rng.randint(3, 50)), tr, closed)


def type_k(w: World, closed: bool, credit_received: bool) -> None:
    """Net banking: debited, no order confirmation. No RBI TAT row; T+5 working deadline (verify)."""
    _failed_debit(w, closed, credit_received, "NETBANKING", "K", "R-NETBANKING-FAILED", 5, "m_voltwick",
                  [349900, 549900, 899900, 1299900], "net banking")


def type_l(w: World, closed: bool, credit_received: bool) -> None:
    """Wallet (prepaid instrument), same wallet company on both sides: debited, no order (T+1)."""
    _failed_debit(w, closed, credit_received, "WALLET", "L", "R-PPI-ONUS-TAT", 1, "m_tamarind_basket",
                  [19900, 39900, 64900, 99900], "wallet")


def type_m(w: World, closed: bool, sub: str) -> None:
    """eNACH (bank-account auto-debit) complaint: debit after cancelling, wrong amount, or a valid debit."""
    cust = w.customer(); m = "m_goldleaf"; psp = "psp_alpha"
    monthly = rng.choice([200000, 250000, 500000])
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 2.5)
    debit_at = at(ago + 2, hour=7); received = at(ago, hour=rng.randint(9, 20))
    revoked = debit_at - timedelta(days=rng.randint(3, 9)) if sub == "AFTER_CANCEL" else None
    amount = monthly + rng.choice([100000, 250000]) if sub == "WRONG_AMOUNT" else monthly
    md = w.mandate(cust, "enach", "ENACH", at(300), merchant=m, cap=monthly, revoked=revoked,
                   instruction=f"Goldleaf monthly savings plan, Rs {monthly // 100} on the 5th", scope={"product": "digital gold savings plan"})
    t = w.txn(cust, m, psp, "ENACH", amount, debit_at, mandate_id=md["id"])
    texts = {"AFTER_CANCEL": f"I cancelled my Goldleaf eNACH mandate with my bank, but Rs {amount // 100} was still debited.",
             "WRONG_AMOUNT": f"My Goldleaf plan is Rs {monthly // 100} a month but they took Rs {amount // 100} from my bank account.",
             "VALID": f"My bank account was debited Rs {amount // 100} by Goldleaf. I don't remember this."}
    intake = {"channel": "bank_dispute", "complaint_type": "NACH_DEBIT_DISPUTE", "customer_token": cust["token"], "txn_ref": t["rrn"],
              "amount_paise": amount, "mandate_ref": md["id"], "text": texts[sub],
              "note": "Raised by the customer's bank through NPCI's NACH Dispute Management System and forwarded by the PSP."}
    due = eod(received + timedelta(days=3))
    if sub == "VALID":
        tr = truth("M", "ENACH", "R-NACH-DISPUTE", due, "FIGHT", flags=["rule_verify"],
                   evidence=["active mandate, not revoked", "amount equals the mandate amount", "debit on the agreed date"],
                   note="The eNACH debit matches an active mandate: answer the bank's dispute with the mandate record.")
    elif sub == "AFTER_CANCEL":
        tr = truth("M", "ENACH", "R-NACH-DISPUTE", due, "REFUND", amount, flags=["rule_verify"],
                   evidence=["debit after the mandate was revoked", "RBI TAT: the customer's bank must resolve by T+1 (R-NACH-REVOKED)"],
                   note="Debited after the customer cancelled the mandate: refund it and stop the mandate on the merchant's side.")
    else:
        tr = truth("M", "ENACH", "R-NACH-DISPUTE", due, "REFUND", amount - monthly, flags=["rule_verify"],
                   evidence=["debit above the mandate amount", "mandate record"],
                   note="Debited more than the mandate amount: refund the excess.")
    w.case("mandate_complaint", intake, t, cust, m, psp, received, tr, closed)


def type_g_card(w: World, closed: bool, sub: str) -> None:
    """Saved-card subscription (card e-mandate) disputed as a chargeback: Visa 13.2 / Mastercard 4853."""
    cust = w.customer(); m = "m_saanjh_stream"; psp = "psp_gamma"
    network = rng.choice(["VISA", "MASTERCARD"]); reason, rule = ("13.2", "R-VISA-132") if network == "VISA" else ("4853", "R-MC-4853")
    plan, price = rng.choice(STREAM_PLANS)
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.2, 3)
    debit_at = at(ago + rng.randint(8, 20), hour=6); received = at(ago, hour=rng.randint(10, 18))
    notices = [{"sent_at": iso(debit_at - timedelta(days=30, hours=26)), "channel": "email"}]
    if sub != "NO_NOTICE":
        notices.append({"sent_at": iso(debit_at - timedelta(hours=rng.randint(26, 40))), "channel": "email"})
    revoked = debit_at - timedelta(days=rng.randint(2, 6)) if sub == "AFTER_CANCEL" else None
    md = w.mandate(cust, "card_emandate", "CARD", at(200), merchant=m, cap=price, notices=notices, revoked=revoked,
                   instruction=f"Saanjh Stream {plan} subscription on a saved card", scope={"plan": plan})
    t = w.txn(cust, m, psp, "CARD", price, debit_at, network=network, three_ds="N", mandate_id=md["id"])

    def build(respond_by, flags):
        if sub == "VALID":
            return truth("G", "CARD", rule, respond_by, "FIGHT", network=network, reason_code=reason, flags=flags + ["rule_verify"],
                         evidence=["active card mandate, not cancelled", "pre-debit notice sent more than 24 h before", "amount equals plan"],
                         note="Valid saved-card subscription debit: reply with the mandate and the notice log.")
        why = "debit after the subscription was cancelled" if sub == "AFTER_CANCEL" else "no pre-debit notice in the 24 h before the debit"
        return truth("G", "CARD", rule, respond_by, "ACCEPT", price, network=network, reason_code=reason, flags=flags + ["rule_verify"],
                     evidence=[why, "card mandate record", "notice log"], note=f"Card mandate rule appears breached ({why}): accept the chargeback.")
    card_notice(w, cust, m, psp, t, network, reason, received, closed, build)


# ---------- pre-dispute alerts, added for v1 on 3 Dec 2026 (borrowed feature) ----------
def type_n(w: World, closed: bool, sub: str) -> None:
    """Pre-dispute alert: the customer's bank warns the merchant before filing a chargeback (synthetic; modeled on issuer
    alert programs such as Visa's Rapid Dispute Resolution and Ethoca-style alerts). Refunding now stops the chargeback,
    so it does not count toward the dispute ratio. Subs: NOT_RECEIVED, DONT_RECOGNIZE_KNOWN, DONT_RECOGNIZE_NEW."""
    cust = w.customer(); m = "m_voltwick"; psp = rng.choice(["psp_alpha", "psp_beta", "psp_gamma"])
    network = rng.choice(["VISA", "MASTERCARD"])
    ago = rng.uniform(12, 40) if closed else rng.uniform(0.05, 0.8)
    t_at = at(ago + rng.randint(6, 20), hour=rng.randint(9, 22)); received = at(ago, hour=rng.randint(9, 20))
    sku, name, price, color = rng.choice([e for e in ELECTRONICS if e[2] < 2000000])
    if sub == "DONT_RECOGNIZE_KNOWN":
        w.history(cust, m, psp, "CARD", 2, (60, 200), network=network, items_pool=[(s_, n_, p_) for s_, n_, p_, _ in ELECTRONICS[-1:]])
        t = w.txn(cust, m, psp, "CARD", price, t_at, network=network, three_ds="Y")
    elif sub == "DONT_RECOGNIZE_NEW":
        t = w.txn(cust, m, psp, "CARD", price, t_at, network=network, three_ds="N", device=hexid("dev", 32), ip=sha(fake.ipv4())[:16])
    else:
        t = w.txn(cust, m, psp, "CARD", price, t_at, network=network, three_ds="Y")
    o = w.order(cust, m, t, [{"sku": sku, "name": name, "qty": 1, "price_paise": price, "color": color}], price,
                "CREATED" if sub == "NOT_RECEIVED" else "DELIVERED", t_at)
    if sub == "NOT_RECEIVED":
        w.delivery(o, "LOST", None, {"type": "courier_scan", "last_scan": "hub, 4 days ago"})
    else:
        w.delivery(o, "DELIVERED", t_at + timedelta(days=2), {"type": "otp_confirmed" if sub == "DONT_RECOGNIZE_KNOWN" else "left_at_door"})
    reasons = {"NOT_RECEIVED": "Cardholder says the goods never arrived.",
               "DONT_RECOGNIZE_KNOWN": f"Cardholder does not recognize the charge '{DESCRIPTOR[m]}'.",
               "DONT_RECOGNIZE_NEW": f"Cardholder does not recognize the charge '{DESCRIPTOR[m]}'."}
    intake = {"channel": "issuer_alert", "alert_program": "synthetic issuer pre-dispute alert", "psp": psp, "network": network,
              "txn_ref": t["rrn"], "amount_paise": price, "customer_token": cust["token"], "statement_descriptor": DESCRIPTOR[m],
              "text": reasons[sub], "note": "Not a chargeback yet. A refund now closes the alert; no refund lets the bank file a chargeback."}
    due = eod(received + timedelta(days=1))
    flags = ["rule_verify"] + (["dont_recognize"] if sub.startswith("DONT") else [])
    if sub == "DONT_RECOGNIZE_KNOWN":
        tr = truth("N", "CARD", "R-PREDISPUTE-ALERT", due, "WAIT_AND_INFORM", network=network, flags=flags,
                   evidence=["2 earlier undisputed orders on the same device", "3-D Secure=Y", "delivered, OTP confirmed",
                             f"statement name '{DESCRIPTOR[m]}' differs from the shop name"],
                   note="Likely a customer who didn't connect the statement name to the shop: reply to the alert with the order details; don't refund.")
    else:
        why = (["delivery LOST at the courier", "order never delivered"] if sub == "NOT_RECEIVED"
               else ["new device and IP", "no 3-D Secure", "no matching history", "left at door, no OTP"])
        tr = truth("N", "CARD", "R-PREDISPUTE-ALERT", due, "REFUND", price, network=network, flags=flags, evidence=why,
                   note="Weak position if this becomes a chargeback: refund now, so it never counts toward the dispute ratio.")
    w.case("pre_dispute_alert", intake, t, cust, m, psp, received, tr, closed)


def build_world() -> World:
    rng.seed(SEED)  # reset on every build, so rebuilding twice in one process gives identical data
    Faker.seed(SEED)
    w = World()
    plan = [
        # (builder, kwargs, open_count, closed_count)
        (type_a, {"credit_received": True}, 4, 3), (type_a, {"credit_received": False}, 4, 3),
        (type_b, {}, 4, 3),
        (type_c, {"sub": "NOT_DELIVERED"}, 4, 2), (type_c, {"sub": "WRONG_AMOUNT"}, 3, 2), (type_c, {"sub": "DUPLICATE"}, 3, 2),
        (type_d, {}, 6, 4),
        (type_e, {"strong": True}, 4, 3), (type_e, {"strong": False}, 3, 3),
        (type_e, {"strong": True, "notice_variant": "missing"}, 1, 0), (type_e, {"strong": True, "notice_variant": "beyond_limit"}, 1, 0),
        (type_f, {"matches": True}, 4, 3), (type_f, {"matches": False}, 4, 3),
        (type_g, {"sub": "NO_NOTICE"}, 3, 2), (type_g, {"sub": "AFTER_CANCEL"}, 3, 2), (type_g, {"sub": "WRONG_AMOUNT"}, 2, 1), (type_g, {"sub": "VALID"}, 2, 1),
        (type_h, {"sub": "BEYOND_BLOCK"}, 3, 2), (type_h, {"sub": "AFTER_EXPIRY"}, 3, 2),
        (type_i1, {}, 4, 2), (type_i1, {"card": True}, 2, 0),
        (type_i2, {"sub": "OVER_CAP"}, 3, 1), (type_i2, {"sub": "OFF_ALLOWLIST"}, 3, 1),
        (type_i3, {}, 5, 2),
        (type_j, {"sub": "FAILED"}, 3, 2), (type_j, {"sub": "PENDING"}, 2, 2), (type_j, {"sub": "FAILED", "big": True}, 1, 0),
    ]
    # Rails added for v1 on 3 Dec 2026. They run after the original plan, so the original cases keep their data and IDs.
    rails_plan = [
        (type_k, {"credit_received": True}, 2, 1), (type_k, {"credit_received": False}, 2, 1),
        (type_l, {"credit_received": True}, 2, 1), (type_l, {"credit_received": False}, 2, 1),
        (type_m, {"sub": "AFTER_CANCEL"}, 2, 1), (type_m, {"sub": "WRONG_AMOUNT"}, 2, 1), (type_m, {"sub": "VALID"}, 1, 1),
        (type_g_card, {"sub": "AFTER_CANCEL"}, 2, 1), (type_g_card, {"sub": "NO_NOTICE"}, 1, 1), (type_g_card, {"sub": "VALID"}, 1, 1),
        (type_e, {"strong": True, "network": "RUPAY"}, 1, 1), (type_e, {"strong": False, "network": "RUPAY"}, 1, 0),
        (type_f, {"matches": False, "network": "RUPAY"}, 1, 1),
        (type_f, {"matches": False, "emi": True}, 2, 0), (type_f, {"matches": True, "emi": True}, 1, 0),
    ]

    # Pre-dispute alerts (type N), added on 3 Dec 2026, numbered after the rails cases.
    alerts_plan = [(type_n, {"sub": "NOT_RECEIVED"}, 2, 1), (type_n, {"sub": "DONT_RECOGNIZE_KNOWN"}, 2, 1),
                   (type_n, {"sub": "DONT_RECOGNIZE_NEW"}, 2, 0)]

    def run(p):
        jobs = []
        for builder, kw, n_open, n_closed in p:
            jobs += [(builder, kw, False)] * n_open + [(builder, kw, True)] * n_closed
        for builder, kw, closed in jobs:
            builder(w, closed=closed, **kw)
    run(plan)
    n_original = len(w.rows["cases"])
    run(rails_plan)
    n_rails = len(w.rows["cases"])
    run(alerts_plan)
    # Present cases in arrival order, then renumber so C-0001 is the oldest. The v1-rails cases are numbered after the
    # original ones, so the IDs used in reviews and the mockup (for example C-0065) stay the same.
    cases = (sorted(w.rows["cases"][:n_original], key=lambda c: c["received_at"])
             + sorted(w.rows["cases"][n_original:n_rails], key=lambda c: c["received_at"])
             + sorted(w.rows["cases"][n_rails:], key=lambda c: c["received_at"]))
    remap = {c["id"]: f"C-{i + 1:04d}" for i, c in enumerate(cases)}
    for c in cases:
        c["id"] = remap[c["id"]]
    w.rows["cases"] = cases
    for t in w.rows["synthetic_truth"]:
        t["case_id"] = remap[t["case_id"]]
    for e in w.rows["webhook_events"]:
        e["case_id"] = remap[e["case_id"]]
    return w


INSERT_ORDER = ["merchants", "psps", "customers", "mandates", "transactions", "orders", "deliveries", "refunds",
                "agent_action_log", "cases", "synthetic_truth", "webhook_events"]


def write(conn, w: World) -> dict[str, int]:
    counts = {}
    for table in INSERT_ORDER:
        rows = w.rows[table]
        if not rows:
            counts[table] = 0
            continue
        cols = list(rows[0].keys())
        conn.executemany(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})",
                         [[r[c] for c in cols] for r in rows])
        counts[table] = len(rows)
    return counts
