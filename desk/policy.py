"""Reads policy/autonomy.yaml and answers 'which approval band does this amount fall in?'.

The hard limits (the never-list) also live in code in desk/gate.py, so editing the YAML cannot weaken them.
"""
from __future__ import annotations

from functools import lru_cache

import yaml

from desk import config


@lru_cache(maxsize=1)
def load_policy() -> dict:
    with config.POLICY_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def refund_band(amount_paise: int) -> dict:
    """Return the approval band for money the merchant gives up (a refund or an accepted chargeback).

    Above the top band the answer is NEVER: the desk prepares the pack and hands the case to finance.
    """
    for band in load_policy()["refund_bands"]:
        if amount_paise <= band["max_paise"]:
            return {"band": band["band"], "approver": band["approver"], "level": "confirm_first"}
    return {"band": "NEVER", "approver": "finance_outside_desk", "level": "never"}
