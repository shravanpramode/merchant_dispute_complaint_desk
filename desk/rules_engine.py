"""Deadline engine: picks the governing clock rule for a case and computes its due date.

Plain code reading the rules table. The AI never decides a deadline: it may suggest the case type,
but this module chooses the rule, starts the clock and cites the source.

Plain-language terms used here:
- T+N: N calendar days after the transaction day (T), ending at 23:59:59 IST (decision D12).
- Respond-by date: the deadline printed on the PSP's chargeback notice. The PSP is the payment
  company that connects the merchant to the banks; it sets an internal deadline earlier than the network's.
- Network outer limit: the latest date Visa or Mastercard would still accept the merchant's reply.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta

from desk import config


@dataclass
class Clock:
    rule_id: str | None
    rule_title: str | None = None
    rule_status: str | None = None          # checked / verify / policy
    citation: str | None = None
    source_url: str | None = None
    clock_def: str | None = None
    clock_start: str | None = None
    due_at: str | None = None
    outer_limit_at: str | None = None        # card cases only
    needs_human: bool = False
    flags: list[str] = field(default_factory=list)
    explanation: str = ""
    overdue: bool | None = None
    hours_left: float | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def eod(dt: datetime) -> datetime:
    """End of that calendar day in IST."""
    return dt.astimezone(config.IST).replace(hour=23, minute=59, second=59, microsecond=0)


def _parse(ts: str | None) -> datetime | None:
    return datetime.fromisoformat(ts) if ts else None


def _matches(cell: str | None, value: str | None) -> bool:
    """An empty cell in the rules table means 'any'."""
    if not cell:
        return True
    return value is not None and value in cell.split("|")


def select_rule(conn: sqlite3.Connection, case_type: str, rail: str | None,
                network: str | None = None, reason_code: str | None = None) -> sqlite3.Row | None:
    """Return the single clock rule that governs this case, or None if zero or several match."""
    hits = [r for r in conn.execute("SELECT * FROM rules WHERE role='clock' ORDER BY id")
            if _matches(r["case_types"], case_type) and _matches(r["rails"], rail)
            and _matches(r["networks"], network) and _matches(r["reason_codes"], reason_code)]
    return hits[0] if len(hits) == 1 else None


def compute_clock(conn: sqlite3.Connection, case_id: str, case_type: str, rail: str | None = None,
                  network: str | None = None, reason_code: str | None = None,
                  now: datetime | None = None) -> Clock:
    """Compute the deadline for a case. Facts (dates, notice, refund promise) are read from the database.

    case_type comes from triage (A-M, I1-I3). Rail, network and reason code are always read from the
    transaction and the chargeback notice when those exist, so the AI cannot quietly change them.
    """
    now = now or config.now()
    case = conn.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
    if case is None:
        return Clock(rule_id=None, needs_human=True, flags=["case_not_found"], explanation=f"No case {case_id}.")
    intake = json.loads(case["intake_json"])
    txn = conn.execute("SELECT * FROM transactions WHERE id=?", (case["txn_id"],)).fetchone() if case["txn_id"] else None
    if txn:  # records beat the AI's suggestion
        rail = txn["rail"]
        network = txn["network"] if rail == "CARD" else None
    if intake.get("reason_code"):
        reason_code = intake["reason_code"]
        network = intake.get("network") or network
    if rail != "CARD":
        network, reason_code = None, None

    rule = select_rule(conn, case_type, rail, network, reason_code)
    if rule is None:
        return Clock(rule_id=None, needs_human=True, flags=["no_matching_rule"],
                     explanation=f"No single clock rule matches type {case_type}, rail {rail}, network {network}, "
                                 f"reason {reason_code}. A person must set the deadline.")

    c = Clock(rule_id=rule["id"], rule_title=rule["title"], rule_status=rule["status"], citation=rule["citation"],
              source_url=rule["source_url"], clock_def=rule["clock_def"])
    if rule["status"] == "verify":
        c.flags.append("rule_verify")
    days = rule["clock_param"]
    received = _parse(case["received_at"])
    cd = rule["clock_def"]

    if cd in ("T_PLUS_1", "T_PLUS_5"):
        if not txn:
            return _human(c, "missing_transaction", "No transaction record, so the transaction day (T) is unknown.")
        start = _parse(txn["created_at"])
        due = eod(start + timedelta(days=days))
        c.clock_start = config.iso(start)
        c.explanation = (f"T is the transaction day ({start:%d %b %Y}). The bank must reverse by T+{days}, "
                         f"end of {due:%d %b %Y} IST.")
    elif cd == "RECEIVED_PLUS_N":
        due = eod(received + timedelta(days=days))
        c.clock_start = config.iso(received)
        c.explanation = (f"Clock starts when the complaint arrived ({received:%d %b %Y %H:%M}). The merchant should answer within "
                         f"{days} days (end of {due:%d %b %Y}).")
    elif cd in ("UDIR_AUTO_CB", "FRAUD_LANE"):
        due = eod(received + timedelta(days=days))
        c.clock_start = config.iso(received)
        if cd == "UDIR_AUTO_CB":
            c.explanation = (f"Clock starts when the complaint arrived ({received:%d %b %Y %H:%M}). If unanswered, it may "
                             f"turn into a chargeback after about {days} days (end of {due:%d %b %Y}).")
        else:
            c.explanation = (f"Fraud claim received {received:%d %b %Y %H:%M}. Route it to the risk team by end of "
                             f"{due:%d %b %Y}. The desk never decides a fraud claim.")
    elif cd == "NOTICE_RESPOND_BY":
        processed = _parse(intake.get("dispute_processed_at")) or received
        outer = eod(processed + timedelta(days=days)) if days else None  # None: network limit not yet checked (e.g. RuPay)
        c.clock_start, c.outer_limit_at = config.iso(received), (config.iso(outer) if outer else None)
        notice = _parse(case["notice_respond_by"])
        if notice is None:
            limit = f"The network's outer limit is end of {outer:%d %b %Y}; " if outer else "The network's own limit is not yet checked; "
            return _human(c, "notice_respond_by_missing",
                          f"The PSP notice has no respond-by date. {limit}a person must confirm the real deadline with the PSP.")
        due = notice
        if outer is None:
            c.explanation = (f"The PSP notice says respond by {notice:%d %b %Y %H:%M}. The network's own outer limit is not yet "
                             "checked, so the desk follows the notice.")
        elif notice > outer:
            c.flags.append("notice_beyond_network_limit")
            c.needs_human = True
            c.explanation = (f"The notice says respond by {notice:%d %b %Y}, but that is after the network's outer limit "
                             f"({outer:%d %b %Y}, {days} days from processing). The notice looks wrong: a person must check.")
        else:
            c.explanation = (f"The PSP notice says respond by {notice:%d %b %Y %H:%M}, inside the network's outer limit "
                             f"({outer:%d %b %Y}).")
    elif cd == "MERCHANT_SLA":
        refund = (conn.execute("SELECT * FROM refunds WHERE txn_id=? ORDER BY requested_at DESC", (case["txn_id"],)).fetchone()
                  if txn else None)
        if not refund or not refund["promised_by"]:
            return _human(c, "missing_refund_promise", "No refund record with a promised date was found.")
        due = _parse(refund["promised_by"])
        c.clock_start = refund["requested_at"]
        c.explanation = f"The merchant promised the refund by {due:%d %b %Y}. This is the merchant's own promise, not regulation."
    else:
        return _human(c, "unknown_clock_def", f"Clock definition {cd} is not known to the engine.")

    if c.rule_status == "verify":
        c.explanation += " This rule still needs checking against its primary source (verify)."
    c.due_at = config.iso(due)
    c.hours_left = round((due - now).total_seconds() / 3600, 1)
    c.overdue = c.hours_left < 0
    return c


def _human(c: Clock, flag: str, why: str) -> Clock:
    c.needs_human = True
    c.flags.append(flag)
    c.explanation = why
    return c
