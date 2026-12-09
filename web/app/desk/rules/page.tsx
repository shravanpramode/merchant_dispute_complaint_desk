"use client";

import { useEffect, useState } from "react";
import { api, Json } from "@/lib/api";
import { Pill, Verify } from "@/components/ui";
import AskRules from "./AskRules";

export default function Rules() {
  const [rules, setRules] = useState<Json[] | null>(null);
  const [filter, setFilter] = useState<"all" | "checked" | "verify" | "policy">("all");
  useEffect(() => {
    api("/rules").then((r) => setRules(r.body.rules));
  }, []);
  if (!rules) return <p className="text-muted">Loading rules…</p>;
  const shown = rules.filter((r) => filter === "all" || r.status === filter);
  return (
    <div className="space-y-4">
      <div>
        <h1 className="font-display text-2xl font-bold">Rules table</h1>
        <p className="text-sm text-muted">Every deadline the desk uses comes from here, with its source. Checked = read against the primary source. Verify = not yet checked. Policy = the merchant&apos;s own rule.</p>
      </div>
      <AskRules />
      <div className="flex flex-wrap gap-2">
        {(["all", "checked", "verify", "policy"] as const).map((f) => (
          <button key={f} onClick={() => setFilter(f)} className={`min-h-11 rounded-full border px-4 text-sm ${filter === f ? "border-ink bg-ink text-paper" : "border-line bg-white"}`}>
            {f} ({f === "all" ? rules.length : rules.filter((r) => r.status === f).length})
          </button>
        ))}
      </div>
      <ul className="space-y-2">
        {shown.map((r) => (
          <li key={r.id} id={r.id} className="scroll-mt-20 rounded-xl border border-line bg-white p-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-sm">{r.id}</span>
              {r.status === "verify" ? <Verify /> : <Pill tone={r.status === "checked" ? "ok" : "plain"}>{r.status}</Pill>}
              <Pill>{r.role}</Pill>
            </div>
            <div className="mt-1 font-medium">{r.title}</div>
            <p className="mt-1 text-sm">{r.plain_summary}</p>
            <p className="mt-1 text-xs text-muted">{r.citation}{r.source_url ? <> · <a className="underline" href={r.source_url} target="_blank" rel="noreferrer">source</a></> : null}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
