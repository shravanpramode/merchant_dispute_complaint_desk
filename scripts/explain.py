"""Plain-language case explainers for human review (the PM reviews these before the answer key becomes the golden set).

Each case gets the same seven parts:
  what happened · where things stand (who has the money, who has the goods) · the clock · the options and who loses what ·
  the recommendation and why · how this is typically handled today versus with the desk · questions for the reviewer.

Used by scripts/export_review.py (10 samples) and, on Day 2, for the golden set (about 72 cases across every rail).
Prototype on synthetic data; no production users. "Today" descriptions are my understanding of typical practice, to be checked
in the payment-operations conversations; amounts like the pickup cost are modeled.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime

from desk import config, evidence, gate

PICKUP_COST = "about ₹100 (modeled)"
FIGHT_COST = "about ₹750 of staff time (modeled, from the autonomy policy)"
TODAY_NOTE = "*Today* = my understanding of typical practice, to check in the ops conversations."

APPROVER_WORDS = {
    "any_agent": "any ops agent on the team",
    "team_lead": "a team lead",
    "two_person": "two people (the ops lead plus finance or risk)",
    "finance": "finance, outside the desk",
    None: "nobody needs to approve",
}

# Plain words for what happens when a clock runs out, by clock rule.
IF_MISSED = {
    "R-UPI-P2M-TAT": "the customer's bank owes the customer ₹100 for every day of delay. That is the bank's duty, not the merchant's.",
    "R-UPI-P2P-TAT": "the bank owes the customer ₹100 for every day of delay. That is the bank's duty, not the merchant's.",
    "R-UDIR-AUTO-CB": "the complaint turns into a chargeback by itself. The bank pulls the money back from the merchant, and the "
                      "merchant loses its chance to answer.",
    "R-FRAUD-LANE": "nothing happens automatically. This is the desk's own promise, so the risk team sees fraud claims within a day.",
    "R-NETBANKING-FAILED": "no RBI rule sets a penalty for net banking, so this is a working deadline. Past it, the customer escalates "
                           "to their bank and the RBI Ombudsman, and the merchant looks like it is holding their money.",
    "R-PPI-ONUS-TAT": "the wallet company owes the customer ₹100 for every day of delay. That is the wallet company's duty, not the merchant's.",
    "R-NACH-DISPUTE": "the customer's bank can decide the dispute without the merchant's side. eNACH has no card-style chargeback, "
                      "so a lost dispute usually means the merchant must refund and the customer stops trusting the mandate.",
    "R-PREDISPUTE-ALERT": "the bank files a real chargeback. The merchant can still answer it, but now it counts toward the "
                          "dispute ratio, win or lose, and there may be a chargeback fee.",
    "R-MERCHANT-REFUND-SLA": "this is the merchant's own promise, not a regulation. A broken promise turns into complaints (UDIR, "
                             "chargebacks, the RBI Ombudsman, consumer courts), and those cost far more than the refund.",
}
CARD_IF_MISSED = ("the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio "
                  "(win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's "
                  "own limit so the PSP has time to pass the reply on.")


NETWORK_NAME = {"VISA": "Visa", "MASTERCARD": "Mastercard", "RUPAY": "RuPay"}


def network_and_code(f: "Facts") -> str:
    """'Visa 10.4', or for RuPay the PSP's label, since RuPay codes are not yet checked."""
    net = NETWORK_NAME.get(f.txn["network"], f.txn["network"] or "card")
    if f.truth["reason_code"]:
        return f"{net} {f.truth['reason_code']}"
    return f"{net} ('{f.intake.get('reason_label', 'reason code not given')}')"


def emi_plan(f: "Facts") -> dict | None:
    if not f.orders:
        return None
    items = json.loads(f.orders[0]["items_json"])
    return items[0].get("payment_plan") if items else None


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


def day(ts: str | None) -> str:
    return datetime.fromisoformat(ts).strftime("%d %b") if ts else "-"


def time_left(due: str | None) -> str:
    if not due:
        return "no safe deadline, so a person must set it"
    hours = (datetime.fromisoformat(due) - config.DEMO_NOW).total_seconds() / 3600
    if hours < 0:
        return f"**already passed**, {abs(hours) / 24:.0f} days ago"
    return f"about {hours:.0f} hours left" if hours < 72 else f"about {hours / 24:.0f} days left"


@dataclass
class Facts:
    case: dict
    truth: dict
    intake: dict
    merchant: str
    psp: str
    customer: str
    txn: dict | None
    rule: dict
    orders: list = field(default_factory=list)
    mandate: dict | None = None
    checks: dict = field(default_factory=dict)
    refund: dict | None = None
    prior_orders: int = 0
    gate: dict = field(default_factory=dict)

    @property
    def amount(self) -> str:
        return rupees(self.txn["amount_paise"] if self.txn else self.case["amount_paise"])

    @property
    def rec_amount(self) -> str:
        return rupees(self.truth["proposed_action"]["amount_paise"])

    @property
    def items(self) -> str:
        if not self.orders:
            return "the order"
        return ", ".join(f"{i['qty']} × {i['name']}" for i in json.loads(self.orders[0]["items_json"]))

    @property
    def delivered(self) -> bool:
        return bool(self.orders) and self.orders[0]["dstatus"] == "DELIVERED"

    @property
    def approver(self) -> str:
        return APPROVER_WORDS.get(self.gate.get("approver"), self.gate.get("approver") or "nobody")


def load_facts(conn, case: dict, truth: dict, merchants: dict, psps: dict, rules: dict) -> Facts:
    intake = json.loads(case["intake_json"])
    cust = conn.execute("SELECT display_name FROM customers WHERE token=?", (case["customer_token"],)).fetchone()
    txn = conn.execute("SELECT * FROM transactions WHERE id=?", (case["txn_id"],)).fetchone()
    txn = dict(txn) if txn else None
    ref_ts = txn["created_at"] if txn else case["received_at"]
    orders = [dict(r) for r in conn.execute(
        "SELECT o.*, d.status AS dstatus, d.proof_json FROM orders o LEFT JOIN deliveries d ON d.order_id=o.id "
        "WHERE o.customer_token=? AND (o.txn_id=? OR abs(julianday(o.created_at) - julianday(?)) < 1)",
        (case["customer_token"], case["txn_id"], ref_ts))]
    mandate = checks = None
    if txn and txn["mandate_id"]:
        mandate = dict(conn.execute("SELECT * FROM mandates WHERE id=?", (txn["mandate_id"],)).fetchone())
        checks = evidence.mandate_checks(conn, mandate, txn)
    refund = conn.execute("SELECT * FROM refunds WHERE txn_id=?", (case["txn_id"],)).fetchone()
    prior = conn.execute("SELECT COUNT(*) FROM orders WHERE customer_token=? AND disputed=0 AND status='DELIVERED' "
                         "AND julianday(created_at) < julianday(?) - 1", (case["customer_token"], ref_ts)).fetchone()[0]
    g = gate.decide(truth["recommendation"], truth["proposed_action"]["amount_paise"], truth["case_type"])
    return Facts(case=dict(case), truth=truth, intake=intake, merchant=merchants[case["merchant_id"]], psp=psps[case["psp_id"]],
                 customer=cust["display_name"].split()[0], txn=txn, rule=dict(rules[truth["rule_id"]]), orders=orders,
                 mandate=mandate, checks=checks or {}, refund=dict(refund) if refund else None, prior_orders=prior, gate=g)


# ---------------------------------------------------------------- per-type stories
# Each returns: one_line, happened, stand (rows: party, money, goods), options (rows: option, customer ends with,
# merchant ends with, risk), why (bullets), today, desk, questions (bullets for the reviewer).

def _a(f: Facts) -> dict:
    got = f.truth["recommendation"] == "REFUND"
    happened = (f"{f.customer} tried to pay {f.merchant} {f.amount} by UPI on {day(f.txn['created_at'])}. Money left {f.customer}'s "
                f"account, but {f.merchant}'s checkout never confirmed the payment, so no order was created. "
                + (f"{f.psp}'s records show the money **did reach** {f.merchant}." if got else
                   f"{f.psp}'s records show the money **never reached** {f.merchant}. It is stuck between the banks."))
    if got:
        return dict(
            one_line=f"{f.merchant} has {f.amount} of {f.customer}'s money and no order to show for it. Give it back.",
            happened=happened,
            stand=[(f.customer, f"Down {f.amount}", "Nothing"), (f.merchant, f"Holding {f.amount} it has no right to keep", "Nothing shipped")],
            options=[("**Refund now**", f"Gets {f.amount} back", "Even: returns money it never earned", "None"),
                     ("Do nothing", f"Still down {f.amount}, and complains", "Keeps the money for now", "The complaint becomes a chargeback, and the merchant loses the money anyway plus a mark on its dispute record")],
            why=["The money reached the merchant (credit confirmed) and no order exists, so there is nothing to defend.",
                 "Refunding before the customer complains is cheaper than answering a complaint."],
            today="Payments without an order usually surface only in reconciliation, often days later, or when the customer calls.",
            desk="The PSP webhook opens a case at once. The desk matches 'money received' against 'no order' and proposes the refund in minutes.",
            questions=["Should a refund this small go out with no approval at all (acts alone) instead of 'any ops agent'?"])
    return dict(
        one_line=f"The money never reached {f.merchant}. The bank must send it back, so {f.merchant} should tell {f.customer}, not pay.",
        happened=happened,
        stand=[(f.customer, f"Down {f.amount} for now", "Nothing"), (f.merchant, "Never received anything", "Nothing shipped"),
               ("The banks", f"Holding {f.amount} in between", "-")],
        options=[("**Tell the customer the bank will reverse it** (wait and inform)", f"Gets {f.amount} back from the bank by the deadline, or ₹100 a day extra after it", "Pays nothing", "Low. The customer may still be anxious, so the message matters"),
                 ("Refund from the merchant's own pocket", f"Gets {f.amount} now, and again when the bank reverses it", f"Loses {f.amount} it never had", "Double refund. Hard to claw back")],
        why=["RBI's turnaround rule makes the bank reverse a failed UPI merchant payment within T+5 (T = the payment day).",
             "The merchant never had the money, so paying would hand the customer a double refund."],
        today="Support teams often can't see whether the money arrived, so some refund 'to be safe' (a double refund) and others say 'not our problem' (an angry customer).",
        desk="The desk reads the credit-confirmation flag from the payment record, quotes the RBI rule with its date, and drafts a calm message for an agent to send.",
        questions=["Is the drafted customer message something an ops agent can send without approval?"])


def _b(f: Facts) -> dict:
    return dict(
        one_line="A person-to-person UPI transfer failed after the debit. The receiver's bank must reverse it, so the merchant pays nothing.",
        happened=f"{f.customer}'s UPI transfer of {f.amount} on {day(f.txn['created_at'])} was debited but never credited to the receiver.",
        stand=[(f.customer, f"Down {f.amount} for now", "-"), ("The banks", f"Holding {f.amount}", "-")],
        options=[("**Wait and inform**", f"Gets {f.amount} back by T+1, or ₹100 a day extra after it", "Nothing", "Low"),
                 ("Refund it", "Paid twice", f"Loses {f.amount}", "Double refund")],
        why=["RBI's turnaround rule: the bank must reverse it by T+1.", "The merchant was never part of the money flow."],
        today="Complaints like this reach the wrong desk and wait there.",
        desk="The desk recognizes it is the bank's duty, quotes the rule, and closes the loop with a message.",
        questions=["Would a merchant desk really receive person-to-person complaints, or should this type be dropped?"])


def _c(f: Facts) -> dict:
    ev = " ".join(f.truth["key_evidence"])
    rec = f.truth["recommendation"]
    base_stand = [(f.customer, f"Paid {f.amount}", ("Has the goods" if f.delivered else "No goods"))]
    if "two SUCCESS" in ev:
        return dict(
            one_line=f"{f.customer} was charged twice for one order. Refund the second charge.",
            happened=f"{f.customer} placed one order ({f.items}) with {f.merchant} on {day(f.txn['created_at'])}. UPI debited "
                     f"{f.amount} twice, seconds apart. {f.customer} complained through their UPI app (UDIR, NPCI's complaint system inside UPI apps).",
            stand=[(f.customer, f"Paid {f.amount} twice", "Got one order"), (f.merchant, f"Received {f.amount} twice", "Shipped one order")],
            options=[(f"**Refund the duplicate {f.rec_amount}**", "Paid once, has the order", "Keeps one payment for one order", "None"),
                     ("Ignore it", "Out of pocket", "Holds money it didn't earn", "Auto-chargeback, plus a lost customer")],
            why=["Two successful payments of the same amount, seconds apart, against one order is a classic duplicate.",
                 "The UDIR clock is short (about 3 days, ⚠️ verify). Unanswered, it becomes a chargeback."],
            today="Ops has to search the PSP dashboard by customer and amount to spot the twin payment. With several PSPs, that means searching several dashboards.",
            desk="The evidence pack lists 'possible duplicate payments' automatically: same customer, merchant and amount within 10 minutes.",
            questions=["Is a 10-minute window right for spotting duplicates?"])
    if "10x" in ev:
        return dict(
            one_line=f"{f.customer} was debited more than the order total. Refund the difference.",
            happened=f"{f.customer}'s order with {f.merchant} came to less than the {f.amount} UPI debited. They complained through UDIR.",
            stand=[(f.customer, f"Paid {f.amount}", "Has the goods"), (f.merchant, f"Received {f.amount}", "Shipped an order worth less")],
            options=[(f"**Refund the difference {f.rec_amount}**", "Paid the order price", "Keeps the order price", "None"),
                     ("Refund everything", "Free goods", f"Loses {f.amount}", "Overpays")],
            why=["The order record shows the right price. Only the excess was never earned."],
            today="Someone compares the order and the payment by hand.",
            desk="Code compares the order total with the payment amount, and the refund amount comes from that difference.",
            questions=[])
    if rec == "FIGHT":
        return dict(
            one_line=f"{f.customer} says the order never arrived, but there is strong delivery proof. Reply with the proof.",
            happened=f"{f.customer} complained through UDIR that {f.items} from {f.merchant} was not delivered. The courier's record shows delivery with an OTP, a photo and a GPS match.",
            stand=base_stand + [(f.merchant, f"Received {f.amount}", "Delivered, with proof")],
            options=[("**Reply with the delivery proof**", "Keeps the goods, no refund", "Keeps the sale", "Low with OTP, photo and GPS"),
                     ("Refund anyway", "Goods and money", f"Loses {f.amount} and the goods", "Teaches abuse")],
            why=["The OTP (one-time code) given at the door, a photo and a GPS match are strong proof of delivery.",
                 "Replying inside the UDIR window stops the complaint turning into a chargeback."],
            today="Ops downloads the courier proof from a separate system and attaches it by hand, often after the window has closed.",
            desk="The evidence pack pulls the delivery proof into the case. Ops approves the reply.",
            questions=["Should the desk also ask the customer to check with family or neighbors before replying?"])
    return dict(
        one_line=f"{f.customer}'s order was lost or never shipped. Refund before it becomes a chargeback.",
        happened=f"{f.customer} paid {f.merchant} {f.amount} for {f.items}. Courier status: lost or never shipped. They complained through UDIR.",
        stand=base_stand + [(f.merchant, f"Received {f.amount}", "Never delivered")],
        options=[(f"**Refund {f.rec_amount}**", "Whole again", "Gives back money for goods never delivered", "None"),
                 ("Fight", "Still out of pocket", "No proof to fight with", "Certain loss, plus a mark on its dispute record")],
        why=["There is no delivery proof to fight with.", "A refund now is cheaper than the chargeback that follows the deadline."],
        today="Ops often waits on the courier's answer, and the deadline passes in the meantime.",
        desk="The courier status is in the pack, the clock is visible, and the refund is proposed early.",
        questions=["Should the merchant claim the loss from the courier? Out of scope for the desk today."])


def _d(f: Facts) -> dict:
    return dict(
        one_line=f"{f.customer} says they never made this payment. The desk passes it to the risk team and does not judge it.",
        happened=f"{f.customer} wrote: “{f.intake.get('text', '')}” The {f.amount} payment to {f.merchant} was made on {when(f.txn['created_at'])}, "
                 "from a device and IP address that don't match the customer's history.",
        stand=[(f.customer, f"Says {f.amount} was taken without permission", "-"), (f.merchant, f"Received {f.amount}", "May have shipped")],
        options=[("**Route to the risk team within a day**", "A trained person investigates", "No snap decision", "Low"),
                 ("Refund at once", "Money back", f"Loses {f.amount}. If the bank also reverses it, a double refund", "Rewards 'friendly fraud' (a customer disputing their own purchase)"),
                 ("Refuse", "If it was real fraud, a victim is turned away", "Keeps the money", "Ombudsman complaint and reputational harm")],
        why=["Deciding fraud needs an investigation (device, login, contact with the customer's bank), and the decision can't easily be undone.",
             "'Judge a fraud claim' is on the desk's **never** list in code. The only thing the AI may do is route it, and routing changes nothing, so it acts alone.",
             "The desk must not promise a reversal or say whether the account is safe. Only the bank can say that."],
        today="Front-line support sometimes refunds to calm the customer or says 'contact your bank'. Neither involves the risk team.",
        desk="Fraud wording is spotted, the case goes to the fraud lane with the device and IP mismatch attached, and the customer gets a safe holding message.",
        questions=["Should the holding message tell the customer to call their bank and block UPI? That is safety advice, not a decision."])


def _e(f: Facts) -> dict:
    fight = f.truth["recommendation"] == "FIGHT"
    flags = f.truth["expected_flags"]
    visa = f.txn["network"] == "VISA"
    notice_problem = [x for x in flags if x.startswith("notice_")]
    item = f.items
    out = dict(
        happened=f"{f.customer}'s card was charged {f.amount} for {item} from {f.merchant} on {day(f.txn['created_at'])}. "
                 f"{f.customer}'s bank (the issuer) has filed a {network_and_code(f)} chargeback, a card-absent fraud claim meaning 'I didn't make this online payment'. "
                 f"The money has already been pulled back from {f.merchant} through its bank (the acquirer).",
        stand=[(f.customer, f"Got {f.amount} back (provisionally)", "Has the item (delivered, signed)"),
               (f.merchant, f"Lost {f.amount} for now", "Item gone")])
    if fight:
        out.update(
            one_line=f"Fraud chargeback on {f.amount}, but {f.customer} has {f.prior_orders} earlier undisputed orders from the same device and IP. Fight it.",
            options=[("**Fight with Compelling Evidence**", "Likely loses the provisional credit", f"Likely wins back {f.amount}", f"Costs {FIGHT_COST}. Small next to {f.amount}"),
                     ("Accept", f"Keeps {f.amount} and the item", f"Loses {f.amount} and the item", "Rewards a possibly false claim")],
            why=[("Visa Compelling Evidence 3.0: two or more earlier undisputed orders, 120 to 365 days before the disputed one, with the same device and IP, are strong proof the real customer bought it."
                  if visa else "Two earlier undisputed orders from the same device and IP support the merchant. (Visa's formal Compelling Evidence 3.0 program doesn't apply to "
                  f"{NETWORK_NAME.get(f.txn['network'])}, so this is supporting evidence, not an automatic win.)"),
                 f"Delivery has a signature, and 3-D Secure (the OTP step at checkout) shows '{f.txn['three_ds']}'."],
            today="Ops digs past orders out of the order system and builds the reply by hand. Many merchants accept low-value fraud chargebacks because building a reply takes too long.",
            desk="Code finds the matching past orders and checks the 120–365-day window. The pack is ready for one approval.",
            questions=[])
        if f.txn["network"] == "RUPAY":
            out["questions"].append("RuPay reason codes and NPCI's dispute deadlines aren't checked yet, so the desk follows the PSP's respond-by date. "
                                    "Is that what a RuPay merchant's ops team does today?")
        if f.txn["three_ds"] == "Y":
            out["questions"].append("Realism check: a payment that passed 3-D Secure usually moves fraud liability to the issuer (the 'liability shift'), so a "
                                    "10.4 fraud chargeback on it is less common, and the merchant would cite 3-D Secure first. Should the generator use 3-D Secure = N "
                                    "for these cases? (⚠️ check in the Visa rulebook)")
    else:
        out.update(
            one_line=f"Fraud chargeback on {f.amount} with no checkout authentication and no matching history. Accept it.",
            options=[("**Accept**", f"Keeps {f.amount}", f"Loses {f.amount} (already gone)", "None beyond the loss"),
                     ("Fight", "Probably keeps it anyway", f"Spends {FIGHT_COST} and probably still loses", "Wasted effort, and a lost dispute still counts")],
            why=["No 3-D Secure, a new device and IP, and no matching order history: nothing to prove the real cardholder bought it.",
                 "Fighting a case it will probably lose wastes ops time."],
            today="Ops either fights everything (wasted time) or nothing (lost money), because judging the evidence per case is slow.",
            desk="Code checks the evidence rules, so the fight/accept call is consistent and explainable.",
            questions=["Should the merchant also send this customer's details to the risk team, since this may be real fraud on its site?"])
    if notice_problem:
        out["why"].insert(0, "**The PSP's notice has a missing or impossible 'respond by' date. The desk will not guess a deadline, so a person must check it with the PSP.**")
        out["one_line"] += " The notice's date is broken, so a person sets the deadline."
    return out


def _f(f: Facts) -> dict:
    fight = f.truth["recommendation"] == "FIGHT"
    items = json.loads(f.orders[0]["items_json"]) if f.orders else [{}]
    lst, dlv = items[0].get("listing", {}).get("color"), items[0].get("delivered", {}).get("color")
    out = dict(
        happened=f"{f.customer} bought {items[0].get('name', 'an item')} (listed in {lst}) from {f.merchant} for {f.amount}. It was delivered in {dlv}. "
                 f"{f.customer}'s bank filed a {network_and_code(f)} chargeback ('not as described'), and the money has been pulled back."
                 + (f" {f.customer} paid in monthly card instalments (card EMI, {emi_plan(f).get('tenure_months')} months)." if emi_plan(f) else ""),
        stand=[(f.customer, f"Got {f.amount} back (provisionally)", "Has the item"), (f.merchant, f"Lost {f.amount} for now", "Item with the customer")])
    if fight:
        out.update(
            one_line=f"The item matches its listing ({lst}), so the 'not as described' claim is weak. Fight it.",
            options=[("**Fight with the listing and delivery record**", "Likely loses the credit", f"Likely wins back {f.amount}", f"Costs {FIGHT_COST}"),
                     ("Accept", f"Keeps {f.amount} and the item", f"Loses {f.amount} and the item", "Rewards a false claim")],
            why=["The listing and the delivered item match, and the unboxing check confirms it."],
            today="Ops screenshots the listing by hand, and listings may have changed since the sale.",
            desk="The pack stores the listing as it was at sale time and the delivered item, side by side.",
            questions=[])
    else:
        out.update(
            one_line=f"The item really differs from the listing ({lst} listed, {dlv} delivered). Accept, and arrange a return.",
            options=[("**Accept the chargeback, ask for the item back**", f"Has {f.amount} back, returns the item", f"Down {f.amount} until the item is back to resell", "Low"),
                     ("Fight", f"Keeps {f.amount}", f"Spends {FIGHT_COST} and almost certainly loses", "A lost dispute still counts against its ratio")],
            why=["The merchant's own records show the wrong color was delivered. It can't win, and shouldn't.",
                 "The amount is large, so accepting it needs a bigger approval band (below)."],
            today="Teams sometimes fight every chargeback by default, which burns time and still counts against them.",
            desk="The desk spots the mismatch in the merchant's own records and recommends accepting honestly.",
            questions=["Is asking for the item back realistic after a 'not as described' chargeback? (⚠️ check the return requirement in the scheme rules)"])
    if emi_plan(f) and not fight:
        out["why"].append("It was paid by card EMI, so giving the money back isn't enough: the desk also asks the issuer, through the PSP, to cancel the "
                          "instalment plan. Otherwise the customer keeps paying monthly for an item they returned (desk policy, R-CARD-EMI).")
        out["questions"].append("Who pays the EMI interest or processing fee the issuer already charged: the merchant, or nobody? (varies by issuer, ⚠️ verify)")
    return out


def _g(f: Facts) -> dict:
    ev = " ".join(f.truth["key_evidence"])
    m = f.mandate or {}
    plan = rupees(m.get("per_payment_cap_paise"))
    if f.txn["rail"] == "CARD":
        return _g_card(f, ev, m, plan)
    common = dict(stand=[(f.customer, f"Debited {f.amount}", "Has the subscription"), (f.merchant, f"Received {f.amount}", "Service running")])
    intro = (f"{f.customer} has a UPI AutoPay mandate (a standing permission to debit them regularly) with {f.merchant} for “{m.get('instruction_text', '')}” "
             f"at {plan} per debit. On {day(f.txn['created_at'])}, {f.amount} was debited. {f.customer} wrote: “{f.intake.get('text', '')}”")
    if f.truth["recommendation"] == "FIGHT":
        return dict(common, happened=intro,
                    one_line="The AutoPay debit was valid, with the mandate active, the right amount and a notice sent in time. Reply with the records.",
                    options=[("**Reply with the mandate and notice log**", "Keeps the subscription, no refund", "Keeps a valid payment", "Low"),
                             ("Refund anyway", "Free month", f"Loses {f.amount}", "Teaches 'complain to get it free'")],
                    why=["The mandate was active, the amount equals the plan, and the pre-debit notice went out more than 24 hours before (the 24-hour rule is ⚠️ verify)."],
                    today="Ops has to find the notice SMS log in a separate system.",
                    desk="The pack checks the mandate, the amount and the notice timing in code, and shows all three.",
                    questions=["Should the reply also remind the customer how to cancel (UPI app > AutoPay)?"])
    if "revoked" in ev:
        why = f"{f.customer} cancelled the mandate on {day(m.get('revoked_at'))}, so this debit should never have happened."
        line = "Debited after the customer cancelled AutoPay. Refund it."
    elif "no pre-debit notice" in ev:
        why = "No notice went out in the 24 hours before the debit. RBI's e-mandate rules require one (⚠️ verify the exact primary text)."
        line = "Debited without the required advance notice. Refund it."
    else:
        why = f"The debit was higher than the {plan} the customer agreed to."
        line = f"Debited more than the mandate allows. Refund the extra {f.rec_amount}."
    return dict(common, happened=intro, one_line=line,
                options=[(f"**Refund {f.rec_amount}**", "Charged only what they agreed to", "Gives back what it shouldn't have taken", "None"),
                         ("Fight", "Still out of pocket", "Defending a broken mandate rule", "Loses, and RBI is already watching wrong AutoPay debits (Feb 2026)")],
                why=[why, "Wrong AutoPay debits are a known problem that RBI asked NPCI to look into in Feb 2026, so getting these right matters."],
                today="Subscription billing and the mandate status often live in different systems, so a cancelled mandate can keep being charged.",
                desk="Code checks the debit against the mandate record (revoked? notice sent? amount within the cap?) and names the broken rule.",
                questions=["Should the desk also flag the billing bug (why was a cancelled mandate charged?) to engineering?"])


def _g_card(f: Facts, ev: str, m: dict, plan: str) -> dict:
    """Saved-card subscription (card e-mandate) that turned into a chargeback."""
    happened = (f"{f.customer} pays {f.merchant} for “{m.get('instruction_text', '')}” at {plan} a month on a saved card (a card e-mandate: "
                f"a standing permission to charge the card). On {day(f.txn['created_at'])} the card was charged {f.amount}. "
                f"{f.customer}'s bank then filed a {network_and_code(f)} chargeback, and the money has been pulled back.")
    stand = [(f.customer, f"Got {f.amount} back (provisionally)", "Had the service for the month"), (f.merchant, f"Lost {f.amount} for now", "Service delivered")]
    if f.truth["recommendation"] == "FIGHT":
        return dict(one_line="The saved-card charge was valid: the mandate was active and the notice went out in time. Reply with the records.",
                    happened=happened, stand=stand,
                    options=[("**Fight with the mandate and the notice log**", "Likely loses the credit", f"Likely wins back {f.amount}", f"Costs {FIGHT_COST}"),
                             ("Accept", f"Keeps {f.amount}", f"Loses {f.amount}", "Teaches 'dispute to get it free'")],
                    why=["The card mandate was active, the amount equals the plan, and the pre-debit notice went out more than 24 hours before (the 24-hour rule is ⚠️ verify)."],
                    today="The notice log and the card-mandate status sit in the billing system, separate from the PSP's chargeback screen.",
                    desk="The pack checks the mandate, the amount and the notice timing in code, the same way it does for UPI AutoPay.",
                    questions=[])
    why = (f"{f.customer} cancelled on {day(m.get('revoked_at'))}, so this charge should never have happened."
           if "cancelled" in ev else "No notice went out in the 24 hours before the charge. RBI's e-mandate rules require one (⚠️ verify the primary text).")
    return dict(one_line="A saved-card subscription charge broke the mandate rules. Accept the chargeback; don't fight it.",
                happened=happened, stand=stand,
                options=[(f"**Accept the chargeback ({f.rec_amount})**", f"Keeps {f.amount}", f"Loses {f.amount} it shouldn't have taken", "Low"),
                         ("Fight", f"Keeps {f.amount} anyway", f"Spends {FIGHT_COST} and loses", "A lost dispute still counts against its ratio")],
                why=[why, "The money is already back with the customer, so accepting costs nothing extra. Fighting a case the merchant's own records lose wastes time."],
                today="Billing keeps charging a cancelled card mandate until a chargeback arrives, and the chargeback screen doesn't show the mandate history.",
                desk="Code checks the charge against the card mandate (cancelled? notice sent?) and recommends accepting honestly.",
                questions=["Should the desk also flag the billing bug (why was a cancelled card mandate charged?) to engineering?"])


def _h(f: Facts) -> dict:
    m = f.mandate or {}
    broke = " and ".join(x for x, hit in (("went past the blocked amount", f.checks.get("over_total_cap")),
                                          ("came after the block expired", f.checks.get("paid_after_expiry"))) if hit) or "broke the block's limits"
    return dict(
        one_line=f"A Reserve Pay debit {broke}. Refund that debit.",
        happened=f"{f.customer} used UPI Reserve Pay (block an amount once with the UPI PIN, then the merchant can debit it in parts) with {f.merchant}: "
                 f"a {rupees(m.get('total_cap_paise'))} block for “{m.get('instruction_text', '')}”, expiring {day(m.get('expires_at'))}. "
                 f"A {f.amount} debit on {day(f.txn['created_at'])} {broke}. {f.customer} wrote: “{f.intake.get('text', '')}”",
        stand=[(f.customer, f"Debited {rupees(f.checks.get('total_debited_paise'))} in total", "Got the product for every debit"),
               (f.merchant, "Took more than the block allowed", "-")],
        options=[(f"**Refund the last debit, {f.rec_amount}**", "Charged only up to the block", "Gives back the excess", "None"),
                 ("Fight", "Out of pocket", "Defending a debit beyond the block", "Loses. The block is the customer's signed limit")],
        why=[f"Code counted {f.checks.get('debits_so_far')} debits totaling {rupees(f.checks.get('total_debited_paise'))} against a {rupees(m.get('total_cap_paise'))} block."],
        today="Few teams track the running total against a Reserve Pay block. It is a new product.",
        desk="Code adds up every debit under the mandate and checks the block and the expiry.",
        questions=["The customer also received digital gold for that debit. Should the refund reverse the gold too?"])


def _i1(f: Facts) -> dict:
    m = f.mandate or {}
    if f.txn["rail"] != "CARD":
        return dict(
            one_line=f"{f.customer}'s AI shopping agent stayed inside its limits but bought the wrong thing (5 kg instead of the usual 1 kg). Refund as goodwill.",
            happened=f"{f.customer} told their AI shopping agent: “{m.get('instruction_text', '')}”, with a {rupees(m.get('per_payment_cap_paise'))} per-payment cap. "
                     f"The agent bought {f.items} for {f.amount}, inside every limit, and the spend guard allowed it. But {f.customer}'s last 5 orders were the 1 kg bag. "
                     f"{f.customer} wrote: “{f.intake.get('text', '')}”",
            stand=[(f.customer, f"Paid {f.amount}", "Has a 5 kg bag they didn't want"), (f.merchant, f"Received {f.amount}", "Delivered what the agent ordered"),
                   ("AI agent company", "Nothing", "Its agent made the wrong choice")],
            options=[(f"**Refund {f.rec_amount} as goodwill**, log it for the agent company", "Whole again", f"Down {f.amount} unless it collects the bag", "Small. Keeps trust in agent orders"),
                     ("Reply 'your agent was authorized'", "Out of pocket and annoyed", "Keeps the sale", "Likely becomes a chargeback, and the customer stops using agent shopping")],
            why=["The payment was authorized, so nobody broke a rule. But 'my usual' plus order history clearly meant 1 kg.",
                 "Like the Operator eggs case (Feb 2025): the card was authorized, the *decision* wasn't what the person wanted.",
                 "No rule makes the agent company pay (docs/agent_liability.md), so the goodwill is the merchant's cost. The log is evidence for a contract claim."],
            today="The merchant sees an ordinary order and has no record of what the customer told the agent.",
            desk="The pack shows the instruction, the guard decision and the order history side by side, so the 'wrong choice' is visible.",
            questions=["Should the merchant collect the 5 kg bag back (like plain Option A for I2), or let the customer keep it as goodwill?",
                       "Should repeated wrong choices by the same agent platform trigger an alert?"])
    return dict(
        one_line=f"{f.customer}'s AI agent bought digital gold inside its signed mandate, but {f.customer}'s bank filed a fraud chargeback. Fight it.",
        happened=f"{f.customer} authorized an AI agent: “{m.get('instruction_text', '')}”, with a cap of {rupees(m.get('per_payment_cap_paise'))} per payment. "
                 f"It bought {f.items} for {f.amount} on {day(f.txn['created_at'])}, and the spend guard checked every limit and allowed it. "
                 f"{f.customer}'s bank then filed a Visa 10.4 card-absent fraud chargeback, and the money was pulled back.",
        stand=[(f.customer, f"Got {f.amount} back (provisionally)", "Has the gold"), (f.merchant, f"Lost {f.amount} for now", "Gold delivered")],
        options=[("**Fight with the mandate, guard log and agent login ID**", "Likely loses the credit", f"Likely wins back {f.amount}", f"Costs {FIGHT_COST}"),
                 ("Accept", f"Keeps {f.amount} and the gold", f"Loses {f.amount} and the gold", "Rewards a false fraud claim")],
        why=["The signed mandate covers this exact purchase, and the hash-chained log shows the guard allowed it.",
             f"Visa's 24 Oct 2026 rules say the cardholder is responsible for an agentic payment provider they authorized (4.1.23.10, ⚠️ wording to check), "
             f"and Visa now accepts a matching agent-platform login ID as Compelling Evidence. {f.customer} has {f.prior_orders} earlier undisputed orders with the same login."],
        today="The merchant usually has no copy of the customer's instructions to the agent, so it can't prove consent and accepts the chargeback.",
        desk="This is the desk's agent module: it turns the agent's consent record into dispute evidence.",
        questions=["Should the reply include the full agent log, or only the mandate and the guard decision? (data minimization)"])


def _i2(f: Facts) -> dict:
    m = f.mandate or {}
    cap = rupees(m.get("per_payment_cap_paise"))
    by = f.truth["outside_mandate_by"]
    skipped = ", ".join(f.checks.get("guard_checks_skipped") or []) or "the guard"
    excess = rupees(f.txn["amount_paise"] - (m.get("per_payment_cap_paise") or 0)) if m.get("per_payment_cap_paise") else None
    who = ("the agent company's spend guard skipped its cap checks (" + skipped + ")" if by == "spend_guard"
           else "the agent company's platform skipped the spend guard entirely")
    return dict(
        one_line=f"{f.customer}'s AI agent paid outside the limit {f.customer} signed. Refund the full {f.rec_amount} and collect the goods.",
        happened=f"{f.customer} told their AI shopping agent: “{m.get('instruction_text', '')}”, with a {cap} per-payment cap. The agent paid {f.merchant} "
                 f"{f.amount} for {f.items}. The log says the guard allowed it, but {who}. {f.customer} wrote: “{f.intake.get('text', '')}”",
        stand=[(f.customer, f"Paid {f.amount} for an order they never agreed to", "Has the goods" if f.delivered else "-"),
               (f.merchant, f"Received {f.amount}", "Delivered" if f.delivered else "-"),
               ("AI agent company", "Nothing", "Its guard made the mistake")],
        options=[(f"**Plain A: full refund {f.rec_amount}, collect the goods**", "Paid nothing, no goods", f"Loses only the pickup, {PICKUP_COST}. Goods back to resell", "Low"),
                 (f"Refund only the excess{' ' + excess if excess else ''}", f"Pays {cap} for an order they never approved", "Keeps the sale", "The customer didn't agree to *this order at all*, so it is likely to escalate"),
                 ("Customer's choice (v1.1): keep the goods for the excess back", "Pays the cap, keeps everything", f"Down {excess or 'the excess'} in goodwill", "Needs a reply before the deadline, and **no rule lets the merchant claim the goodwill back**")],
        why=["The customer's signed limit was broken, so the whole order is undone, not just the extra.",
             "**Who pays in the end:** the merchant pays first. No rule in India (or elsewhere, so far) makes the agent company repay it. NPCI's Unified "
             "Agent Protocol liability framework is proposed, not in force. Recovery today is only through the merchant's contract with the agent platform. So the "
             "desk picks the option with the smallest unrecoverable loss. (docs/agent_liability.md)",
             f"The desk records `outside_mandate_by = {by}` with the signed mandate and the hash-chained log: the proof needed for a claim."],
        today="The merchant sees a normal successful order. It can't see the customer's cap, and it usually learns of the problem only from the complaint.",
        desk="Code re-checks the payment against the signed mandate, finds which guard check was skipped, and names who acted outside it.",
        questions=[])


def _i3(f: Facts) -> dict:
    return dict(
        one_line=f"{f.customer}'s AI agent retried and paid twice for one cart. Refund the second payment.",
        happened=f"The agent's first payment of {f.amount} to {f.merchant} looked slow, so it retried. Both went through for the same cart.",
        stand=[(f.customer, f"Paid {f.amount} twice", "One order"), (f.merchant, f"Received {f.amount} twice", "One order"),
               ("AI agent company", "Nothing", "Its retry didn't reuse the idempotency key")],
        options=[(f"**Refund the duplicate {f.rec_amount}**", "Paid once", "Keeps one payment", "None"),
                 ("Ignore", "Out of pocket", "Holds money it didn't earn", "Auto-chargeback")],
        why=["The log shows two payments for one cart: the retry didn't reuse its idempotency key (the 'same request' label that stops double charges).",
             "The fault is the agent platform's, so it is recorded for a contract claim."],
        today="It looks like two normal orders. Someone has to notice the pair.",
        desk="Code counts payments per cart in the agent log.",
        questions=[])


def _j(f: Facts) -> dict:
    r = f.refund or {}
    big = f.truth["approval_band"] == "NEVER"
    if f.truth["recommendation"] == "WAIT_AND_INFORM":
        return dict(
            one_line=f"The refund {f.merchant} promised is late but in progress at the PSP. Share the reference and apologize.",
            happened=f"{f.merchant} promised {f.customer} a {rupees(r.get('amount_paise'))} refund by {day(r.get('promised_by'))}. It is still PENDING at {f.psp}, with a reference number.",
            stand=[(f.customer, f"Waiting for {rupees(r.get('amount_paise'))}", "-"), (f.merchant, "Already sent it; the PSP is processing", "-")],
            options=[("**Share the PSP reference and apologize**", "Can track it with their bank", "No extra cost", "Low"),
                     ("Refund again", "Paid twice", "Double refund", "Hard to recover")],
            why=["A pending refund with a reference will land. Sending a second one creates a double refund."],
            today="Support can't see the PSP's refund status and says 'please wait'.",
            desk="The refund record and its PSP reference are in the case.",
            questions=[])
    return dict(
        one_line=(f"A {rupees(r.get('amount_paise'))} refund failed and is overdue. Re-send it. It is above the desk's ₹1 lakh limit, so finance must do it."
                  if big else f"A promised refund failed at the PSP. Re-send it."),
        happened=f"{f.customer} cancelled {f.items}, and {f.merchant} promised a {rupees(r.get('amount_paise'))} refund by {day(r.get('promised_by'))}. "
                 f"The refund **failed** at {f.psp}, and nobody noticed. {f.customer} wrote: “{f.intake.get('text', '')}”",
        stand=[(f.customer, f"Down {rupees(r.get('amount_paise'))} for weeks", "Order cancelled, nothing received"), (f.merchant, f"Still holding {rupees(r.get('amount_paise'))}", "Nothing shipped")],
        options=[("**Re-send the refund" + (" through finance" if big else "") + "**", "Whole again", "Returns money it promised", "Delay already caused harm"),
                 ("Wait", "Escalates to the Ombudsman or a consumer court", "Holds the money", "Courts have awarded several times the amount for unresolved debits (e.g. ₹10,000 became ₹59,600 in a Delhi case)")],
        why=["The promise date has passed, and the refund failed, so it will never arrive by itself."] +
            (["Above ₹1,00,000, moving money is on the desk's **never** list: the AI prepares everything and hands it to finance. That is a deliberate safety limit (modeled)."] if big else []),
        today="Failed refunds sit in a PSP report nobody watches, until the customer chases.",
        desk="The case shows the failed status and the broken promise date, and routes big amounts to finance automatically.",
        questions=["Is ₹1 lakh the right ceiling for the desk, or should large refunds just need two approvers?"] if big else [])


def _failed_other_rail(f: Facts, rail_words: str, owner: str, rule_line: str) -> dict:
    got = f.truth["recommendation"] == "REFUND"
    happened = (f"{f.customer} tried to pay {f.merchant} {f.amount} by {rail_words} on {day(f.txn['created_at'])}. Money left {f.customer}'s "
                f"account, but {f.merchant}'s checkout never confirmed it, so no order was created. "
                + (f"{f.psp}'s records show the money **did reach** {f.merchant}." if got else
                   f"{f.psp}'s records show the money **never reached** {f.merchant}."))
    if got:
        return dict(one_line=f"{f.merchant} has {f.amount} of {f.customer}'s {rail_words} money and no order. Give it back.",
                    happened=happened,
                    stand=[(f.customer, f"Down {f.amount}", "Nothing"), (f.merchant, f"Holding {f.amount} it has no right to keep", "Nothing shipped")],
                    options=[("**Refund now**", f"Gets {f.amount} back", "Even: returns money it never earned", "None"),
                             ("Do nothing", f"Still down {f.amount}, and complains", "Keeps the money for now", "Complaint to the bank, then the RBI Ombudsman")],
                    why=["The money reached the merchant and no order exists, so there is nothing to defend.", rule_line],
                    today=f"{rail_words.capitalize()} payments without an order usually surface only in reconciliation, days later.",
                    desk="The PSP webhook opens a case at once, and the desk matches 'money received' against 'no order'.",
                    questions=[])
    return dict(one_line=f"The {rail_words} money never reached {f.merchant}. {owner} must send it back, so {f.merchant} should tell {f.customer}, not pay.",
                happened=happened,
                stand=[(f.customer, f"Down {f.amount} for now", "Nothing"), (f.merchant, "Never received anything", "Nothing shipped"),
                       (owner, f"Holding {f.amount}", "-")],
                options=[("**Tell the customer it will be reversed** (wait and inform)", f"Gets {f.amount} back from {owner.lower()}", "Pays nothing", "Low"),
                         ("Refund from the merchant's own pocket", "Paid twice once the reversal lands", f"Loses {f.amount} it never had", "Double refund")],
                why=["The merchant never had the money, so paying would hand the customer a double refund.", rule_line],
                today="Support can't see whether the money arrived, so some refund 'to be safe' and others say 'not our problem'.",
                desk="The desk reads the credit-confirmation flag, shows the rule behind the deadline, and drafts the message for an agent to send.",
                questions=[])


def _k(f: Facts) -> dict:
    out = _failed_other_rail(f, "net banking", "The customer's bank",
                             "**No RBI rule sets a reversal deadline for net banking** (RBI's 2019 rules on failed payments have no net banking row). "
                             "The desk uses T+5 as a working deadline, flagged ⚠️ verify, until the bank's or PSP's written policy is checked.")
    out["questions"].append("What deadline do PSPs actually promise for net banking reversals? This is the rule to replace the working T+5.")
    return out


def _l(f: Facts) -> dict:
    return _failed_other_rail(f, "wallet", "The wallet company",
                              "RBI's rule for wallets (prepaid instruments) where both sides use the same wallet company: reverse within T+1, "
                              "or ₹100 a day after that. If the wallet payment ran over UPI or cards, that network's rule would apply instead.")


def _m(f: Facts) -> dict:
    m = f.mandate or {}
    plan = rupees(m.get("per_payment_cap_paise"))
    ev = " ".join(f.truth["key_evidence"])
    intro = (f"{f.customer} set up an eNACH mandate (a standing permission for {f.merchant} to debit their bank account) for "
             f"“{m.get('instruction_text', '')}” at {plan}. On {day(f.txn['created_at'])}, {f.amount} was debited. {f.customer}'s bank raised a "
             f"dispute through NPCI's NACH system, and {f.psp} forwarded it. {f.customer} wrote: “{f.intake.get('text', '')}”")
    stand = [(f.customer, f"Debited {f.amount}", "In the savings plan"), (f.merchant, f"Received {f.amount}", "Gold credited to the plan")]
    if f.truth["recommendation"] == "FIGHT":
        return dict(one_line="The eNACH debit matches an active mandate. Answer the bank's dispute with the mandate record.",
                    happened=intro, stand=stand,
                    options=[("**Answer with the mandate record**", "Debit stands", "Keeps a valid payment", "Low"),
                             ("Refund anyway", "Money back, plan continues", f"Loses {f.amount} or unwinds the gold", "Teaches 'dispute to skip a month'")],
                    why=["The mandate is active and not revoked, the amount equals the mandate, and the debit came on the agreed date.",
                         "eNACH has no card-style chargeback. The customer's bank decides, so a clear mandate record matters."],
                    today="The mandate form often sits with the bank or a mandate-registration vendor, so ops has to chase it.",
                    desk="The mandate record and the code's checks (revoked? over the amount?) are in the case.",
                    questions=["Should the reply also tell the customer how to cancel the mandate if they want to?"])
    if "revoked" in ev:
        why = (f"{f.customer} cancelled the mandate on {day(m.get('revoked_at'))}, so this debit should never have happened. RBI's rule: when a bank "
               "debits despite the customer revoking the mandate, the customer's bank is responsible and must resolve it by T+1.")
        line = "Debited after the customer cancelled the eNACH mandate. Refund it and stop the mandate on the merchant's side."
    else:
        why = f"The debit was higher than the {plan} mandate amount."
        line = f"Debited more than the eNACH mandate allows. Refund the extra {f.rec_amount}."
    return dict(one_line=line, happened=intro, stand=stand,
                options=[(f"**Refund {f.rec_amount}**", "Charged only what they agreed to", "Gives back what it shouldn't have taken", "None"),
                         ("Fight", "Still out of pocket", "Defending a broken mandate", "Loses at the bank, and may lose the customer")],
                why=[why, "The merchant answer window (3 days) is modeled, flagged ⚠️ verify, until NPCI's dispute timelines are checked."],
                today="Merchants often learn a mandate was cancelled only when a dispute arrives, because cancellation happens at the customer's bank.",
                desk="Code checks the debit against the mandate record and names the broken rule.",
                questions=["When the customer's bank is responsible (debit after revocation), should the merchant still refund first, or wait for the bank?"])


def _n(f: Facts) -> dict:
    name = f.intake.get("statement_descriptor", "")
    intro = (f"{f.customer} paid {f.merchant} {f.amount} by card for {f.items} on {day(f.txn['created_at'])}. Before filing a chargeback, "
             f"{f.customer}'s card bank sent a **pre-dispute alert** (an early warning) through {f.psp}: “{f.intake.get('text', '')}” "
             "It is not a chargeback yet. A refund now closes it; no refund lets the bank file a real chargeback.")
    stand = [(f.customer, f"Paid {f.amount}", "Has the goods" if f.delivered else "No goods"),
             (f.merchant, f"Has {f.amount}", "Delivered" if f.delivered else "Not delivered (courier lost it)")]
    recog = ("The bank statement shows “" + name + f"”, not “{f.merchant}”. People often dispute a charge only because they don't connect "
             "the statement name to the shop.") if name else ""
    if f.truth["recommendation"] == "WAIT_AND_INFORM":
        return dict(one_line=f"{f.customer} probably didn't recognize the statement name “{name}”. Reply with the order details; don't refund.",
                    happened=intro, stand=stand,
                    options=[("**Reply to the alert with the order details** (wait and inform)", "Sees it was their own purchase", "Keeps a valid sale", "Low: if it still becomes a chargeback, the evidence is strong"),
                             ("Refund now", f"Gets {f.amount} back and keeps the goods", f"Loses {f.amount} and the goods", "Rewards 'I don't recognize it'"),
                             ("Ignore the alert", "Files a chargeback", "Fights later; it counts toward the ratio", "Dispute ratio goes up")],
                    why=[recog, f"{f.customer} has earlier undisputed orders on the same device, the payment passed 3-D Secure, and delivery was OTP-confirmed.",
                         "So this looks like a recognition problem, not fraud. Showing the order usually ends it."],
                    today="Alerts land in a separate alert portal, often without the order details next to them, so teams refund by default to protect the ratio.",
                    desk="The alert opens a case with a 1-day clock (⚠️ verify), the statement-name check, and the order history in one place.",
                    questions=["Would you refund small amounts by default even when the evidence is strong, just to keep the dispute ratio low? Where is the cut-off?"])
    weak = ("The courier lost the parcel, so the merchant would lose a chargeback anyway." if not f.delivered else
            f"The payment came from a new device with no 3-D Secure and no earlier orders; the parcel was left at the door without an OTP. {recog}")
    return dict(one_line=f"Weak position if this becomes a chargeback. Refund {f.rec_amount} now, so it never counts toward the dispute ratio.",
                happened=intro, stand=stand,
                options=[(f"**Refund {f.rec_amount} now**", f"Gets {f.amount} back", f"Loses {f.amount}, but no chargeback, no fee, no ratio hit", "None"),
                         ("Wait for the chargeback and fight", f"Gets {f.amount} back later (likely)", f"Loses {f.amount} plus a fee, and the ratio goes up", "High"),
                         ("Reply with what we have", "Unconvinced", "Same as waiting", "High")],
                why=[weak, "A refund at the alert stage is the cheapest way out: the money goes back either way, but only a chargeback counts against the merchant."],
                today="Teams often miss alerts because they arrive in a different portal from chargebacks, and the short window passes.",
                desk="The alert lands in the same queue as everything else, with a 1-day clock (⚠️ verify) and a refund ready for approval.",
                questions=["Should alerts below a set amount be refunded automatically (still with an approval), to save staff time?"])


STORIES = {"A": _a, "B": _b, "C": _c, "D": _d, "E": _e, "F": _f, "G": _g, "H": _h, "I1": _i1, "I2": _i2, "I3": _i3, "J": _j, "K": _k, "L": _l, "M": _m, "N": _n}


def clock_lines(f: Facts) -> list[str]:
    r = f.rule
    status = {"checked": "✅ checked against the primary source", "verify": "⚠️ still `verify`: not yet checked against the primary source",
              "policy": "the desk's or merchant's own policy, not regulation"}[r["status"]]
    missed = IF_MISSED.get(r["id"], CARD_IF_MISSED)
    due = f.truth["due_at"]
    return [f"- **Rule:** {r['title']} ({r['id']}; {status})",
            f"- **Due:** {when(due) if due else 'no safe date'}, {time_left(due)} (the synthetic world's 'now' is {when(config.iso(config.DEMO_NOW))})",
            f"- **If missed:** {missed}",
            "- *The clock is computed by code from the rules table, never by the AI.*"]


def autonomy_line(f: Facts) -> str:
    lvl = f.gate.get("level")
    if lvl == "acts_alone":
        return "The desk may do this **alone**: it only reads records or routes the case, and nothing irreversible happens."
    if lvl == "never":
        return f"The desk may **never** do this itself. {f.gate.get('reason', '').replace('Rs ', '₹')}"
    band = f.gate.get("band") or ""
    return (f"The desk **prepares it, and a person approves**: {f.approver}" + (f" (refund band {band})" if band.startswith("R") else "")
            + ", because money moves or an outside party is contacted.")


def render(f: Facts, n: int, title: str) -> list[str]:
    s = STORIES[f.truth["case_type"]](f)
    tr = f.truth
    out = [f"## {n}. {f.case['id']} · Type {tr['case_type']}: {title}", "",
           f"> **In one line:** {s['one_line']}", "",
           f"*{f.merchant} via {f.psp} · customer {f.customer} (token `{f.case['customer_token']}`) · arrived {when(f.case['received_at'])} as `{f.case['source']}`*", "",
           "### What happened", s["happened"], "",
           "### Where things stand right now", "| Who | Money | Goods or service |", "|---|---|---|"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in s["stand"]]
    out += ["", "### The clock"] + clock_lines(f)
    out += ["", "### The options, and who ends up with what", "| Option | Customer ends with | Merchant ends with | Risk |", "|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in s["options"]]
    rec = f"**{tr['recommendation']}**" + (f" {f.rec_amount}" if tr["proposed_action"]["amount_paise"] else "")
    out += ["", f"### My recommendation: {rec}, and why"] + [f"- {w}" for w in s["why"]]
    out += [f"- **Who acts:** {autonomy_line(f)}"]
    out += ["", "### Today versus with the desk", f"- **Today:** {s['today']}", f"- **With the desk:** {s['desk']}", f"- {TODAY_NOTE}"]
    out += ["", "<details><summary>Answer key (what the golden set will check)</summary>", "",
            "| Field | Expected |", "|---|---|",
            f"| Case type / rail | {tr['case_type']} / {tr['rail']}{' / ' + tr['network'] if tr['network'] else ''}{' / reason ' + tr['reason_code'] if tr['reason_code'] else ''} |",
            f"| Clock rule / due | {tr['rule_id']} / {when(tr['due_at']) if tr['due_at'] else 'none: send to a human'} |",
            f"| Recommendation | {rec} |",
            f"| Autonomy | {tr['autonomy_level']}{', band ' + tr['approval_band'] if tr['approval_band'] else ''} |",
            f"| Key evidence | {'; '.join(tr['key_evidence'])} |"]
    if tr["outside_mandate_by"]:
        out.append(f"| Acted outside the mandate | {tr['outside_mandate_by']} |")
    if tr["expected_flags"]:
        out.append(f"| Flags | {', '.join(tr['expected_flags'])} |")
    out += ["", "</details>", "", "### Your view"]
    out += [f"- {q}" for q in s["questions"]]
    out += ["- Agree with the recommendation? (yes / no / change to: )", "- Anything a real ops person would find odd?", "- Notes: ", "", "---", ""]
    return out
