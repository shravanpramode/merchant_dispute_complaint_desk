"""Shared settings for the desk. Prototype on synthetic data; no production users."""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")  # reads ANTHROPIC_API_KEY without ever printing it

DATA_DIR = ROOT / "data"
DB_PATH = Path(os.getenv("DESK_DB_PATH", DATA_DIR / "desk.db"))
if not DB_PATH.is_absolute():
    DB_PATH = ROOT / DB_PATH
SCHEMA_PATH = ROOT / "desk" / "schema.sql"
RULES_CSV = DATA_DIR / "rules.csv"
POLICY_PATH = ROOT / "policy" / "autonomy.yaml"

# India Standard Time. Every clock in the desk is computed in IST calendar days (decision D12).
IST = timezone(timedelta(hours=5, minutes=30), name="IST")

# The synthetic world's "now". Fixed so that every run, test and eval gives the same answers.
# Override with DESK_NOW=2026-11-30T10:00:00+05:30 to see clocks move.
DEMO_NOW = datetime.fromisoformat(os.getenv("DESK_NOW", "2026-11-24T10:00:00+05:30"))

# Mock signing key for agent mandates. NOT a secret: it exists only to demonstrate tamper detection.
MOCK_MANDATE_SIGNING_KEY = b"demo-only-mandate-signing-key"

HONESTY_LINE = "Prototype on synthetic data; no production users."


def now() -> datetime:
    return DEMO_NOW


def iso(dt: datetime) -> str:
    return dt.astimezone(IST).isoformat(timespec="seconds")
