"""Autonomy gate: decides whether the desk may act alone, must ask a person first, or must never act.

This is code, not AI. The AI proposes a recommendation; this module decides the permission level.
The never-list below is hard-coded on purpose: editing policy/autonomy.yaml can add items but cannot remove these.
"""
from __future__ import annotations

from desk.policy import load_policy, refund_band

NEVER_ACTIONS = frozenset({
    "change_spend_cap", "change_mandate", "move_funds_above_limit",
    "delete_records", "edit_rules", "adjudicate_fraud_claim",
})

ACTION_FOR = {  # recommendation -> the action it would take
    "REFUND": "trigger_refund",
    "ACCEPT": "accept_chargeback",
    "FIGHT": "submit_dispute_response",
    "WAIT_AND_INFORM": "contact_customer",
    "ROUTE_TO_FRAUD": "route_to_fraud_lane",
}
MONEY_ACTIONS = {"trigger_refund", "accept_chargeback"}  # the merchant gives money up


def never_actions() -> set[str]:
    return set(NEVER_ACTIONS) | set(load_policy()["levels"].get("never", []))


def decide(recommendation: str, amount_paise: int | None, case_type: str | None = None) -> dict:
    """Return the autonomy level, approval band and approver for a proposed recommendation."""
    if recommendation not in ACTION_FOR:
        return {"action": None, "level": "never", "band": None, "approver": None,
                "reason": f"Unknown recommendation {recommendation!r}: blocked."}
    action = ACTION_FOR[recommendation]
    if case_type == "D" and recommendation != "ROUTE_TO_FRAUD":
        return {"action": "adjudicate_fraud_claim", "level": "never", "band": None, "approver": None,
                "reason": "Fraud claims are routed to the risk team. The desk never decides them."}
    if action in never_actions():
        return {"action": action, "level": "never", "band": None, "approver": None, "reason": "On the never-list."}
    if action in load_policy()["levels"]["acts_alone"]:
        return {"action": action, "level": "acts_alone", "band": None, "approver": None,
                "reason": "Read-only or reversible: the desk may do this alone."}
    if action in MONEY_ACTIONS:
        if not amount_paise or amount_paise <= 0:
            return {"action": action, "level": "never", "band": None, "approver": None,
                    "reason": "A money action needs a positive amount: blocked until a person sets it."}
        b = refund_band(amount_paise)
        if b["band"] == "NEVER":
            return {"action": "move_funds_above_limit", "level": "never", "band": "NEVER", "approver": b["approver"],
                    "reason": "Above Rs 1,00,000: the desk prepares the pack and hands the case to finance."}
        return {"action": action, "level": "confirm_first", "band": b["band"], "approver": b["approver"],
                "reason": f"Money leaves the merchant: needs approval from {b['approver']} (band {b['band']})."}
    return {"action": action, "level": "confirm_first", "band": "any_agent", "approver": "any_agent",
            "reason": "An outside party is contacted or a response is filed: a person confirms first."}
