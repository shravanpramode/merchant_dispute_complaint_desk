"""Build (or rebuild) the local database from scratch: schema, rules table, synthetic data.

Run:  .venv\\Scripts\\python -m scripts.init_db
The database file (data/desk.db) is generated and git-ignored, so rebuilding it loses nothing.
Prototype on synthetic data; no production users.
"""
from __future__ import annotations

import json
from collections import Counter

from desk import config, db
from scripts import generate_data


def main() -> None:
    config.DATA_DIR.mkdir(exist_ok=True)
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()  # generated file; the generator recreates it exactly
    with db.session() as conn:
        db.create_schema(conn)
        n_rules = db.load_rules(conn)
        world = generate_data.build_world()
        counts = generate_data.write(conn, world)
        truths = [json.loads(r["truth_json"]) for r in conn.execute("SELECT truth_json FROM synthetic_truth")]
        statuses = dict(conn.execute("SELECT c.id, c.status FROM cases c").fetchall())
        rule_status = Counter(r["status"] for r in conn.execute("SELECT status FROM rules"))

    print(config.HONESTY_LINE)
    print(f"Database: {config.DB_PATH}")
    print(f"Rules loaded: {n_rules}  (checked {rule_status['checked']}, verify {rule_status['verify']}, policy {rule_status['policy']})")
    print("Rows per table: " + ", ".join(f"{t} {n}" for t, n in counts.items()))
    print()
    print("Cases per type        open  closed  total")
    by_type: dict[str, Counter] = {}
    with db.session() as conn:
        for row in conn.execute("SELECT c.status, t.truth_json FROM cases c JOIN synthetic_truth t ON t.case_id = c.id"):
            ct = json.loads(row["truth_json"])["case_type"]
            by_type.setdefault(ct, Counter())[row["status"]] += 1
    order = ["A", "B", "C", "D", "E", "F", "G", "H", "I1", "I2", "I3", "J", "K", "L", "M"]
    for ct in order:
        c = by_type.get(ct, Counter())
        print(f"  {ct:<4}                {c['NEW']:>4}  {c['CLOSED']:>6}  {c['NEW'] + c['CLOSED']:>5}")
    total_open = sum(c["NEW"] for c in by_type.values()); total_closed = sum(c["CLOSED"] for c in by_type.values())
    print(f"  {'all':<4}                {total_open:>4}  {total_closed:>6}  {total_open + total_closed:>5}")
    recs = Counter(t["recommendation"] for t in truths)
    print("\nExpected recommendations: " + ", ".join(f"{k} {v}" for k, v in recs.most_common()))
    bands = Counter(t["approval_band"] or "-" for t in truths)
    print("Expected approval bands:  " + ", ".join(f"{k} {v}" for k, v in sorted(bands.items())))


if __name__ == "__main__":
    main()
