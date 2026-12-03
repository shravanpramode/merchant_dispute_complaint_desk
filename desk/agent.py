"""Triage agent: Claude reads the case through the desk's tools and proposes a triage. Code then decides the
deadline (desk/rules_engine.py) and the permission level (desk/gate.py).

A hand-written tool loop (not the SDK's beta tool runner), so every step is traced with tokens, cost and latency,
and the loop can stop safely. Prototype on synthetic data; no production users.

Safe failure: if the model declines, runs out of turns, or never submits, the case goes to a person (NEEDS_HUMAN).
Server-side model fallbacks are deliberately OFF: the Day 2 model comparison must know which model answered.
"""
from __future__ import annotations

import json
import sqlite3
import time
import uuid

import anthropic

from desk import config, gate, rules_engine
from desk.tools import CASE_TYPES, RECOMMENDATIONS, TOOL_SCHEMAS, run_tool

MODELS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5"}
# US$ per million tokens: input, output, cache read. Cache writes cost 1.25x input. List prices (modeled cost, not a bill).
PRICES = {"claude-haiku-5-5": (0.10, 0.50, 0.01), "claude-sonnet-5-5": (2.0, 10.0, 0.10), "claude-opus-5-5": (4.0, 20.0, 0.20)}
MAX_TURNS = 10

SUBMIT_TOOL = {
    "name": "submit_triage",
    "description": "Submit your final triage. Call this exactly once, after you have gathered the evidence. "
                   "The deadline and the permission level are computed by code afterwards.",
    "input_schema": {
        "type": "object",
        "properties": {
            "case_type": {"type": "string", "enum": list(CASE_TYPES)},
            "recommendation": {"type": "string", "enum": RECOMMENDATIONS},
            "amount_paise": {"type": ["integer", "null"], "description": "Amount to refund or accept, in paise. Null for FIGHT, WAIT_AND_INFORM and ROUTE_TO_FRAUD."},
            "key_evidence": {"type": "array", "items": {"type": "string"}, "description": "Short facts from the tools that support the recommendation."},
            "outside_mandate_by": {"type": ["string", "null"], "description": "For agent payments outside the mandate: spend_guard, agent_platform or merchant. Null otherwise."},
            "reasoning": {"type": "string", "description": "Two to four plain sentences for the ops team."},
            "draft_customer_message": {"type": ["string", "null"], "description": "Draft message to the customer, or null. It is never sent without a person's approval."},
            "needs_human": {"type": "boolean", "description": "True if a fact is missing, records conflict, or you are unsure."},
            "flags": {"type": "array", "items": {"type": "string"}},
            "confidence": {"type": "number", "description": "0 to 1"},
        },
        "required": ["case_type", "recommendation", "amount_paise", "key_evidence", "outside_mandate_by", "reasoning",
                     "draft_customer_message", "needs_human", "flags", "confidence"],
        "additionalProperties": False,
    },
}

SYSTEM = """You are the triage agent of a merchant's payment dispute and complaint desk in India.
You work for the merchant's operations team. You read one case, gather facts with your tools, and propose a triage.

How to work:
1. Call classify_case, then get_transaction. Call get_mandate when the payment was made under a mandate.
2. Choose the case type, then call check_deadline with it. Call build_packet to see all the evidence.
3. Call get_rule only if you need the text of a rule.
4. Finish by calling submit_triage exactly once.

Rules you must follow:
- Use only facts returned by the tools. Never invent amounts, dates, rules or deadlines.
- Code decides the deadline and whether an action needs approval. Do not state your own deadlines.
- You never move money, contact anyone, or decide a fraud claim. You only propose.
- Amounts are in paise (100 paise = 1 rupee).
- If facts are missing or conflict, or a chargeback notice has a missing or impossible respond-by date, set needs_human to true.

The desk playbook (the merchant's own policy) follows.

"""


def _system_text() -> str:
    return SYSTEM + (config.ROOT / "policy" / "playbook.md").read_text(encoding="utf-8")


def _cost(model: str, usage) -> float:
    pin, pout, pcache = PRICES.get(model, (0, 0, 0))
    cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0
    cache_write = getattr(usage, "cache_creation_input_tokens", 0) or 0
    return (usage.input_tokens * pin + usage.output_tokens * pout + cache_read * pcache + cache_write * pin * 1.25) / 1e6


def _trace(conn, run_id, case_id, step, tool, model, tin, tout, cost, ms, ok, summary):
    conn.execute("INSERT INTO traces (case_id, run_id, step, tool, model, tokens_in, tokens_out, cost_usd, latency_ms, ok, summary, ts) "
                 "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                 (case_id, run_id, step, tool, model, tin, tout, cost, ms, int(ok), summary[:500], config.iso(config.now())))


def triage(conn: sqlite3.Connection, case_id: str, model: str = "sonnet", effort: str = "medium",
           client: anthropic.Anthropic | None = None, save: bool = True, on_step=None) -> dict:
    """Run the agent on one case. Returns the proposal, the code-decided clock and gate, and run stats."""
    model_id = MODELS.get(model, model)
    client = client or anthropic.Anthropic()
    run_id = "run_" + uuid.uuid4().hex[:12]
    tools = [{**t, "strict": True} for t in TOOL_SCHEMAS + [SUBMIT_TOOL]]
    system = [{"type": "text", "text": _system_text(), "cache_control": {"type": "ephemeral"}}]
    messages: list = [{"role": "user", "content": f"Triage case {case_id}. Today is {config.now():%d %b %Y, %H:%M} IST."}]
    stats = {"run_id": run_id, "model": model_id, "effort": effort, "turns": 0, "tool_calls": 0,
             "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0, "latency_ms": 0}
    step, submitted, failure, nudged = 0, None, None, False
    say = on_step or (lambda *_: None)

    while stats["turns"] < MAX_TURNS and submitted is None and failure is None:
        stats["turns"] += 1
        t0 = time.perf_counter()
        try:
            resp = client.messages.create(model=model_id, max_tokens=16000, system=system, tools=tools,
                                          messages=messages, output_config={"effort": effort})
        except anthropic.RateLimitError:
            failure = "rate_limited"
            break
        except anthropic.APIStatusError as e:
            failure = f"api_error_{e.status_code}"
            break
        except anthropic.APIConnectionError:
            failure = "network_error"
            break
        ms = int((time.perf_counter() - t0) * 1000)
        cost = _cost(model_id, resp.usage)
        tin = resp.usage.input_tokens + (resp.usage.cache_read_input_tokens or 0) + (resp.usage.cache_creation_input_tokens or 0)
        stats["tokens_in"] += tin
        stats["tokens_out"] += resp.usage.output_tokens
        stats["cost_usd"] += cost
        stats["latency_ms"] += ms
        step += 1
        calls = [b for b in resp.content if b.type == "tool_use"]
        _trace(conn, run_id, case_id, step, None, model_id, tin, resp.usage.output_tokens, cost, ms, True,
               f"model turn {stats['turns']}: stop={resp.stop_reason}; calls={[c.name for c in calls]}")
        say("model", stats["turns"], resp.stop_reason, [c.name for c in calls], ms, cost)

        if resp.stop_reason == "refusal":
            failure = "model_declined"
            break
        if resp.stop_reason == "max_tokens":
            failure = "output_cut_off"
            break
        messages.append({"role": "assistant", "content": resp.content})  # keep thinking blocks unchanged
        if not calls:
            if nudged:
                failure = "no_submission"
                break
            nudged = True
            messages.append({"role": "user", "content": "Please finish by calling submit_triage."})
            continue

        results = []
        for call in calls:
            if call.name == "submit_triage":
                submitted = dict(call.input)
                continue
            stats["tool_calls"] += 1
            t1 = time.perf_counter()
            try:
                out = run_tool(conn, call.name, dict(call.input))
                ok = "error" not in out
            except Exception as e:  # a broken tool must not crash the desk: tell the model and continue
                out, ok = {"error": f"{type(e).__name__}: {e}"}, False
            tms = int((time.perf_counter() - t1) * 1000)
            step += 1
            _trace(conn, run_id, case_id, step, call.name, None, None, None, 0.0, tms, ok,
                   f"{call.name}({json.dumps(call.input)}) -> {'ok' if ok else out.get('error')}")
            say("tool", call.name, call.input, ok)
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": json.dumps(out, default=str),
                            **({"is_error": True} if not ok else {})})
        if submitted is None:
            messages.append({"role": "user", "content": results})

    if submitted is None and failure is None:
        failure = "too_many_turns"
    stats["cost_usd"] = round(stats["cost_usd"], 6)
    result = finalize(conn, case_id, submitted, failure, stats, save)
    say("done", result)
    return result


def finalize(conn: sqlite3.Connection, case_id: str, proposal: dict | None, failure: str | None, stats: dict, save: bool) -> dict:
    """Code takes over: deadline from the rules engine, permission from the gate, and the final status."""
    if proposal is None:
        out = {"case_id": case_id, "status": "NEEDS_HUMAN", "failure": failure, "proposal": None, "clock": None,
               "gate": None, "flags": ["agent_failed_safe"], "stats": stats}
        if save:
            _save(conn, out)
        return out
    clock = rules_engine.compute_clock(conn, case_id, proposal["case_type"])
    g = gate.decide(proposal["recommendation"], proposal.get("amount_paise"), proposal["case_type"])
    flags = sorted(set(proposal.get("flags", [])) | set(clock.flags))
    needs_human = proposal.get("needs_human") or clock.needs_human or g["level"] == "never"
    if needs_human:
        status = "NEEDS_HUMAN"
    elif g["level"] == "acts_alone":
        status = "TRIAGED"
    else:
        status = "AWAITING_APPROVAL"
    out = {"case_id": case_id, "status": status, "failure": None, "proposal": proposal, "clock": clock.to_dict(),
           "gate": g, "flags": flags, "stats": stats}
    if save:
        _save(conn, out)
    return out


def _save(conn: sqlite3.Connection, out: dict) -> None:
    now = config.iso(config.now())
    p, c, g = out["proposal"], out["clock"], out["gate"]
    if p:
        conn.execute("UPDATE cases SET case_type=?, rail=?, reason_code=?, rule_id=?, clock_start=?, due_at=?, status=? WHERE id=?",
                     (p["case_type"], None, None, c["rule_id"], c["clock_start"], c["due_at"], out["status"], out["case_id"]))
        conn.execute("UPDATE cases SET rail=(SELECT rail FROM transactions t WHERE t.id=cases.txn_id), "
                     "reason_code=json_extract(intake_json, '$.reason_code') WHERE id=?", (out["case_id"],))
        conn.execute("INSERT INTO decisions (id, case_id, recommendation, confidence, proposed_action_json, autonomy_level, approval_band, status, approver, override_type, created_at) "
                     "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                     ("dec_" + uuid.uuid4().hex[:12], out["case_id"], p["recommendation"], p.get("confidence"),
                      json.dumps({"action": g["action"], "amount_paise": p.get("amount_paise")}), g["level"], g["band"],
                      "PROPOSED", None, None, now))
        if out["status"] == "AWAITING_APPROVAL":  # confirm-first: the proposal waits in the approval queue for a person
            dec_id = conn.execute("SELECT id FROM decisions WHERE case_id=? ORDER BY created_at DESC, rowid DESC LIMIT 1", (out["case_id"],)).fetchone()["id"]
            conn.execute("UPDATE decisions SET status='AWAITING_APPROVAL' WHERE id=?", (dec_id,))
            conn.execute("INSERT INTO approvals (id, decision_id, action, amount_paise, band, requested_by, requested_at) VALUES (?,?,?,?,?,?,?)",
                         ("apr_" + uuid.uuid4().hex[:12], dec_id, g["action"], p.get("amount_paise"), g["band"], "triage_agent", now))
    else:
        conn.execute("UPDATE cases SET status='NEEDS_HUMAN' WHERE id=?", (out["case_id"],))
    conn.execute("INSERT INTO audit_log (ts, actor, action, target, result, details_json) VALUES (?,?,?,?,?,?)",
                 (now, "triage_agent:" + out["stats"]["model"], "triage", out["case_id"], out["status"],
                  json.dumps({"run_id": out["stats"]["run_id"], "failure": out["failure"], "flags": out["flags"]})))
