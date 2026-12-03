"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { api, hoursLeft, Json, rupees, TYPE_NAMES, when } from "@/lib/api";
import { Card, Explain, Pill } from "@/components/ui";

const ROLES = ["ops_agent", "team_lead", "ops_lead", "finance", "risk"];
const BAND_WORDS: Record<string, string> = {
  R1: "up to ₹5,000 · any ops agent",
  R2: "up to ₹25,000 · team lead",
  R3: "up to ₹1,00,000 · two people (ops lead + finance or risk)",
  any_agent: "no money moves · any ops agent",
};

export default function Approvals() {
  const [pending, setPending] = useState<Json[] | null>(null);
  const [done, setDone] = useState<Json[]>([]);
  const [who, setWho] = useState("ravi");
  const [role, setRole] = useState("ops_agent");
  const [msg, setMsg] = useState<Record<string, { status: number; body: Json }>>({});

  const load = useCallback(async () => {
    const [p, d] = await Promise.all([api("/approvals?status=PENDING"), api("/approvals?status=DECIDED")]);
    setPending(p.body.approvals);
    setDone(d.body.approvals);
  }, []);
  useEffect(() => {
    load();
  }, [load]);

  async function decide(a: Json, outcome: "approve" | "reject" | "edit") {
    const body: Json = { outcome, approver: who, role };
    if (outcome !== "approve") {
      const reason = prompt(outcome === "reject" ? "Why are you rejecting this?" : "Why are you changing the amount?");
      if (!reason) return;
      body.reason = reason;
    }
    if (outcome === "edit") {
      const amt = prompt("New amount in rupees", String(a.amount_paise / 100));
      if (!amt) return;
      body.amount_paise = Math.round(parseFloat(amt) * 100);
    }
    const r = await api(`/approvals/${a.approval_id}/decision`, { method: "POST", body: JSON.stringify(body) });
    setMsg((m) => ({ ...m, [a.approval_id]: r }));
    load();
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="font-display text-2xl font-bold">Approval queue</h1>
        <p className="text-sm text-muted">Money moves and outside contact wait here for the right person. Approving runs a simulated action: nothing reaches a bank, PSP or customer.</p>
      </div>

      <Card title="You are approving as">
        <div className="flex flex-wrap gap-3">
          <label className="text-sm">Name
            <input className="ml-2 rounded-lg border border-line px-3 py-2" value={who} onChange={(e) => setWho(e.target.value)} />
          </label>
          <label className="text-sm">Role
            <select className="ml-2 rounded-lg border border-line px-3 py-2" value={role} onChange={(e) => setRole(e.target.value)}>
              {ROLES.map((r) => <option key={r} value={r}>{r.replace("_", " ")}</option>)}
            </select>
          </label>
        </div>
        <div className="mt-2"><Explain term="an approval band">The amount decides who may approve: R1 any ops agent, R2 a team lead, R3 two people. Nobody approves their own request, and an approver has a daily limit. These limits are modeled, set in policy/autonomy.yaml.</Explain></div>
      </Card>

      {!pending ? <p className="text-muted">Loading…</p> : pending.length === 0 ? (
        <p className="rounded-xl border border-line bg-white p-4 text-sm text-muted">Nothing waiting. Propose an action on a case to see it here.</p>
      ) : (
        <ul className="space-y-3">
          {pending.map((a) => (
            <li key={a.approval_id} className="rounded-xl border border-line bg-white p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <Link className="font-mono text-refund-text underline" href={`/desk/cases/${a.case_id}`}>{a.case_id}</Link>{" "}
                  <span className="font-medium">{a.action.replaceAll("_", " ")}</span>{" "}
                  {a.amount_paise ? <span className="font-mono">{rupees(a.amount_paise)}</span> : null}
                </div>
                <div className="flex flex-wrap gap-1">
                  <Pill tone="fight">{a.band}: {BAND_WORDS[a.band] ?? a.band}</Pill>
                  {a.outcome === "PARTIAL" && <Pill tone="warn">1 of 2 approvals ({a.decided_by})</Pill>}
                </div>
              </div>
              <div className="mt-1 text-sm text-muted">
                {TYPE_NAMES[a.case_type] ?? a.case_type} · {a.merchant} · asked by {a.requested_by} at {when(a.requested_at)} · {hoursLeft(a.hours_left)}
              </div>
              <div className="mt-3 flex flex-wrap gap-2">
                <button onClick={() => decide(a, "approve")} className="min-h-11 rounded-lg bg-ink px-4 text-sm font-medium text-paper">Approve</button>
                {(a.action === "trigger_refund" || a.action === "accept_chargeback") && (
                  <button onClick={() => decide(a, "edit")} className="min-h-11 rounded-lg border border-line px-4 text-sm">Edit amount</button>
                )}
                <button onClick={() => decide(a, "reject")} className="min-h-11 rounded-lg border border-bad/40 px-4 text-sm text-bad">Reject</button>
              </div>
              {msg[a.approval_id] && (
                <p className={`mt-2 rounded-lg p-2 text-sm ${msg[a.approval_id].status < 300 ? "bg-ok-soft text-ok" : "bg-bad-soft text-bad"}`}>
                  {msg[a.approval_id].status}: {msg[a.approval_id].body.message ?? msg[a.approval_id].body.simulated ?? msg[a.approval_id].body.result}
                </p>
              )}
            </li>
          ))}
        </ul>
      )}

      {Object.entries(msg).filter(([id]) => !pending?.some((p) => p.approval_id === id)).map(([id, r]) => (
        <p key={id} className={`rounded-lg p-2 text-sm ${r.status < 300 ? "bg-ok-soft text-ok" : "bg-bad-soft text-bad"}`}>
          {id}: {r.status} {r.body.result} {r.body.simulated ?? r.body.message}
        </p>
      ))}

      {done.length > 0 && (
        <Card title="Decided">
          <ul className="space-y-1 text-sm">
            {done.slice(-15).reverse().map((a) => (
              <li key={a.approval_id}>
                <span className="font-mono">{a.case_id}</span> {a.action.replaceAll("_", " ")} {a.amount_paise ? rupees(a.amount_paise) : ""} →{" "}
                <Pill tone={a.outcome === "APPROVED" ? "ok" : "bad"}>{a.outcome}</Pill> by {a.decided_by}{a.reason ? `: “${a.reason}”` : ""}
              </li>
            ))}
          </ul>
        </Card>
      )}
    </div>
  );
}
