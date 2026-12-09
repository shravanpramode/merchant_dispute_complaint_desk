"""One small Claude call that must return JSON matching a schema (structured outputs), with its cost and time.

Used by tree-style search (to pick branches) and by the answer step. Low effort: these are short, factual steps.
Prices are list prices, so costs here are modeled from token counts, not read from a bill.
"""
from __future__ import annotations

import json
import time

import anthropic

from desk.agent import MODELS, _cost

_client: anthropic.Anthropic | None = None


def call(system: str, user: str, schema: dict, model: str = "haiku", effort: str = "low") -> tuple[dict | None, dict]:
    global _client
    _client = _client or anthropic.Anthropic()
    model_id = MODELS.get(model, model)
    t = time.perf_counter()
    resp = _client.messages.create(
        model=model_id, max_tokens=4000, system=system,
        messages=[{"role": "user", "content": user}],
        output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
    )
    stats = {"model": model_id, "ms": round((time.perf_counter() - t) * 1000),
             "cost_usd": _cost(model_id, resp.usage), "tokens_in": resp.usage.input_tokens,
             "tokens_out": resp.usage.output_tokens, "stop": resp.stop_reason}
    if resp.stop_reason in ("refusal", "max_tokens"):
        return None, stats  # safe failure: the caller treats this as "not found"
    text = next((b.text for b in resp.content if b.type == "text"), "")
    try:
        return json.loads(text), stats
    except json.JSONDecodeError:
        return None, stats
