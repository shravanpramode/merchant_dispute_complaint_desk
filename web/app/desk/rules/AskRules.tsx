"use client";

// "Ask the rules": a question in plain words, answered only from the rules table, with a citation for every answer.
// Search finds the rules (hybrid: meaning + keyword); one small AI call writes the answer from them. If the rules
// do not answer the question, it says "not found" instead of guessing.

import { useState } from "react";
import { api, Json } from "@/lib/api";
import { Card, Pill, Verify } from "@/components/ui";

const EXAMPLES = [
  "How long does a bank have to reverse a failed UPI payment to a merchant?",
  "The customer cancelled their auto-debit but was still charged. Who fixes it?",
  "If an AI shopping assistant buys with a Visa card, who is responsible?",
];

const LABELS: Record<string, string> = { Explicit: "Stated in the rule", Implied: "Follows from the rule", "Not found": "Not found" };

export default function AskRules() {
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<Json | null>(null);
  const [err, setErr] = useState<string | null>(null);

  async function ask(question: string) {
    if (question.trim().length < 3) return;
    setQ(question); setBusy(true); setErr(null); setRes(null);
    const r = await api("/rules/ask", { method: "POST", body: JSON.stringify({ question }) });
    setBusy(false);
    if (r.status === 200) setRes(r.body);
    else setErr(r.body?.detail ?? "The rules assistant did not answer. Browse the table below instead.");
  }

  const tone = res?.confidence === "Explicit" ? "ok" : res?.confidence === "Implied" ? "warn" : "plain";
  return (
    <Card title="Ask the rules">
      <form onSubmit={(e) => { e.preventDefault(); ask(q); }} className="flex flex-col gap-2 sm:flex-row">
        <label htmlFor="ask-rules" className="sr-only">Your question about a payment rule</label>
        <input id="ask-rules" value={q} onChange={(e) => setQ(e.target.value)} maxLength={500}
          placeholder="For example: when must a failed UPI payment be reversed?"
          className="min-h-11 flex-1 rounded-lg border border-line bg-white px-3 text-sm" />
        <button disabled={busy || q.trim().length < 3} className="min-h-11 rounded-lg bg-ink px-4 text-sm font-medium text-paper disabled:opacity-50">
          {busy ? "Looking it up…" : "Ask"}
        </button>
      </form>
      {!res && !busy && (
        <div className="mt-2 flex flex-wrap gap-2">
          {EXAMPLES.map((e) => (
            <button key={e} onClick={() => ask(e)} className="min-h-11 rounded-full border border-line bg-white px-3 text-left text-xs text-muted hover:text-ink">{e}</button>
          ))}
        </div>
      )}
      <p className="mt-2 text-xs text-muted">Answers come only from the rules table below and always cite a rule. If nothing fits, it says so. Each question uses one small AI call (about US$0.0003).</p>
      {err && <p role="alert" className="mt-3 text-sm text-bad">{err}</p>}
      {res && (
        <div className="mt-3 space-y-3" aria-live="polite">
          <div className="flex flex-wrap items-center gap-2">
            <Pill tone={tone}>{LABELS[res.confidence] ?? res.confidence}</Pill>
            <span className="text-xs text-muted">found by {res.method} search · {((res.search_ms + res.answer_ms) / 1000).toFixed(1)} s · US${res.cost_usd.toFixed(4)}</span>
          </div>
          <p className="text-sm leading-relaxed">{res.answer}</p>
          {res.citations.length > 0 && (
            <ul className="space-y-1">
              {res.citations.map((c: Json) => (
                <li key={c.id} className="flex flex-wrap items-center gap-2 text-xs">
                  <a href={`#${c.id}`} className="font-mono underline">{c.id}</a>
                  {c.status === "verify" ? <Verify /> : <Pill tone={c.status === "checked" ? "ok" : "plain"}>{c.status}</Pill>}
                  <span className="text-muted">{c.citation}</span>
                  {c.source_url && <a className="underline" href={c.source_url} target="_blank" rel="noreferrer">source</a>}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </Card>
  );
}
