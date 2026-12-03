"""Database access. SQLite locally; a Postgres (Supabase) adapter is added for the hosted demo on Day 2."""
from __future__ import annotations

import csv
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from desk import config

RULE_COLUMNS = [
    "id", "role", "title", "case_types", "rails", "networks", "reason_codes", "value",
    "clock_def", "clock_param", "source_name", "source_url", "citation", "status",
    "last_checked", "plain_summary", "notes",
]


def connect(path: Path | None = None) -> sqlite3.Connection:
    # check_same_thread=False: the web server may open a request's connection on one worker thread and close it on
    # another. Each request still gets its own connection, so nothing is shared between requests.
    conn = sqlite3.connect(path or config.DB_PATH, check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def session(path: Path | None = None) -> Iterator[sqlite3.Connection]:
    conn = connect(path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(config.SCHEMA_PATH.read_text(encoding="utf-8"))


def load_rules(conn: sqlite3.Connection, csv_path: Path | None = None) -> int:
    """Load data/rules.csv into the rules table. The CSV is the editable source of truth."""
    path = csv_path or config.RULES_CSV
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        missing = [c for c in ("id", "role", "title", "value", "source_name", "citation", "status", "plain_summary") if not r.get(c)]
        if missing:
            raise ValueError(f"Rule {r.get('id')!r} is missing {missing}")
        if r["role"] == "clock" and not r.get("clock_def"):
            raise ValueError(f"Clock rule {r['id']} has no clock_def")
    conn.execute("DELETE FROM rules")
    conn.executemany(
        f"INSERT INTO rules ({', '.join(RULE_COLUMNS)}) VALUES ({', '.join('?' for _ in RULE_COLUMNS)})",
        [[(r.get(c) or None) if c != "clock_param" else (int(r[c]) if r.get(c) else None) for c in RULE_COLUMNS] for r in rows],
    )
    return len(rows)
