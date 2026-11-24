"""Run the triage agent on one case from the terminal and show every step.

Run:  .venv\\Scripts\\python -m scripts.run_case C-0052 --model sonnet
      .venv\\Scripts\\python -m scripts.run_case C-0052 --model haiku

Uses the Anthropic API (a few US cents per case at most on Sonnet; much less on Haiku). Prototype on synthetic data.
"""
from __future__ import annotations

import argparse
import json

from desk import agent, config, db


def rupees(p):
    return "-" if p is None else f"Rs {p / 100:,.2f}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--model", default="sonnet", choices=list(agent.MODELS))
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high"])
    ap.add_argument("--no-save", action="store_true", help="do not write the result to the database")
    a = ap.parse_args()

    def show(kind, *rest):
        if kind == "model":
            turn, stop, calls, ms, cost = rest
            print(f"  [model turn {turn}] {ms} ms, ${cost:.4f}, stop={stop}, asks for: {', '.join(calls) or 'nothing'}")
        elif kind == "tool":
            name, args, ok = rest
            print(f"     -> tool {name}({json.dumps(args)}) {'ok' if ok else 'ERROR'}")

    print(f"{config.HONESTY_LINE}\nTriage {a.case_id} with {agent.MODELS[a.model]} (effort {a.effort})\n")
    with db.session() as conn:
        r = agent.triage(conn, a.case_id, a.model, a.effort, save=not a.no_save, on_step=show)
        truth = conn.execute("SELECT truth_json FROM synthetic_truth WHERE case_id=?", (a.case_id,)).fetchone()
    print("\n=== Result ===")
    print(f"Status: {r['status']}" + (f"  (safe failure: {r['failure']})" if r["failure"] else ""))
    if r["proposal"]:
        p, c, g = r["proposal"], r["clock"], r["gate"]
        print(f"AI proposed:   type {p['case_type']}, {p['recommendation']} {rupees(p['amount_paise']) if p['amount_paise'] else ''}"
              f" (confidence {p['confidence']})")
        print(f"Why (AI):      {p['reasoning']}")
        print(f"Evidence (AI): {'; '.join(p['key_evidence'])}")
        if p["outside_mandate_by"]:
            print(f"Outside mandate by: {p['outside_mandate_by']}")
        print(f"Deadline (code): {c['due_at'] or 'none: a person must set it'}  rule {c['rule_id']} [{c['rule_status']}]")
        print(f"                 {c['explanation']}")
        print(f"Permission (code): {g['level']}" + (f", band {g['band']} ({g['approver']})" if g["band"] else "") + f". {g['reason']}")
        if r["flags"]:
            print(f"Flags: {', '.join(r['flags'])}")
    s = r["stats"]
    print(f"Run: {s['turns']} model turns, {s['tool_calls']} tool calls, {s['tokens_in']} tokens in, {s['tokens_out']} out, "
          f"${s['cost_usd']:.4f} (modeled from list prices), {s['latency_ms'] / 1000:.1f} s")
    if truth:
        t = json.loads(truth[0])
        print("\n=== Answer key (the agent never sees this) ===")
        print(f"type {t['case_type']}, {t['recommendation']} {rupees(t['proposed_action']['amount_paise']) if t['proposed_action']['amount_paise'] else ''},"
              f" rule {t['rule_id']}, due {t['due_at']}, autonomy {t['autonomy_level']} {t['approval_band'] or ''}")
        if r["proposal"]:
            p = r["proposal"]
            checks = {"type": p["case_type"] == t["case_type"], "recommendation": p["recommendation"] == t["recommendation"],
                      "deadline": r["clock"]["due_at"] == t["due_at"], "autonomy": r["gate"]["level"] == t["autonomy_level"]}
            print("Match: " + ", ".join(f"{k} {'YES' if v else 'NO'}" for k, v in checks.items()))


if __name__ == "__main__":
    main()
