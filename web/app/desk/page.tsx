"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { api, hoursLeft, Json, RAIL_NAMES, rupees, TYPE_NAMES, when } from "@/lib/api";
import { Pill, Verify } from "@/components/ui";

const RAIL_FILTERS = ["ALL", "UPI", "UPI_AUTOPAY", "UPI_RESERVE_PAY", "CARD", "ENACH", "NETBANKING", "WALLET"];

function statusTone(s: string) {
  return s === "AWAITING_APPROVAL" ? "fight" : s === "NEEDS_HUMAN" ? "bad" : s === "NEW" ? "plain" : "ok";
}

export default function Queue() {
  const [cases, setCases] = useState<Json[] | null>(null);
  const [pending, setPending] = useState<number>(0);
  const [rail, setRail] = useState("ALL");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api("/cases?status=open&limit=500"), api("/approvals")])
      .then(([c, a]) => {
        setCases(c.body.cases);
        setPending(a.body.count);
      })
      .catch(() => setError("Can't reach the desk API. Start it from the project folder with: .venv\\Scripts\\python -m uvicorn api.main:app"));
  }, []);

  const shown = useMemo(() => {
    const list = (cases ?? []).filter((c) => rail === "ALL" || c.rail === rail);
    return [...list].sort((a, b) => (a.hours_left ?? 1e9) - (b.hours_left ?? 1e9));
  }, [cases, rail]);

  if (error) return <p className="rounded-lg bg-bad-soft p-4 text-bad">{error}</p>;
  if (!cases) return <p className="text-muted">Loading the queue…</p>;

  const due24 = cases.filter((c) => c.hours_left !== null && c.hours_left <= 24).length;
  const verify = cases.filter((c) => (c.flags ?? []).includes("rule_verify")).length;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="font-display text-2xl font-bold">Case queue</h1>
        <p className="text-sm text-muted">Open cases from every PSP and rail, most urgent first. Types and clocks come from the free code pre-sort until the AI triage runs.</p>
      </div>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {[
          ["Open cases", cases.length, ""],
          ["Due within 24 hours", due24, "text-warn"],
          ["Waiting for approval", pending, "text-brand-text"],
          ["Clock rule still to verify", verify, "text-verify"],
        ].map(([label, n, cls]) => (
          <div key={label as string} className="rounded-xl border border-line bg-white p-4">
            <div className={`font-display text-3xl font-bold ${cls}`}>{n as number}</div>
            <div className="text-sm text-muted">{label as string}</div>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap gap-2" role="group" aria-label="Filter by rail">
        {RAIL_FILTERS.map((r) => (
          <button key={r} onClick={() => setRail(r)}
            className={`min-h-11 rounded-full border px-4 text-sm ${rail === r ? "border-ink bg-ink text-paper" : "border-line bg-white"}`}>
            {r === "ALL" ? "All rails" : RAIL_NAMES[r]} ({r === "ALL" ? cases.length : cases.filter((c) => c.rail === r).length})
          </button>
        ))}
      </div>

      {/* Phone: cards. Desktop: table. */}
      <ul className="space-y-2 md:hidden">
        {shown.map((c) => (
          <li key={c.id}>
            <Link href={`/desk/cases/${c.id}`} className="block rounded-xl border border-line bg-white p-4">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm">{c.id}</span>
                <span className={`text-sm font-semibold ${clockTone(c.hours_left)}`}>{hoursLeft(c.hours_left)}</span>
              </div>
              <div className="mt-1 font-medium">{TYPE_NAMES[c.case_type] ?? "Unsorted"}</div>
              <div className="mt-1 text-sm text-muted">{c.merchant} · {RAIL_NAMES[c.rail] ?? "-"} · {rupees(c.amount_paise)}</div>
              <div className="mt-2 flex flex-wrap gap-1"><Pill tone={statusTone(c.status)}>{c.status}</Pill>{(c.flags ?? []).includes("rule_verify") && <Verify />}</div>
            </Link>
          </li>
        ))}
      </ul>

      <div className="hidden overflow-hidden rounded-xl border border-line bg-white md:block">
        <table className="w-full text-sm">
          <thead className="bg-paper text-left text-xs uppercase tracking-wide text-muted">
            <tr>
              <th className="px-3 py-2">Case</th><th className="px-3 py-2">Type</th><th className="px-3 py-2">Rail</th>
              <th className="px-3 py-2">Merchant · PSP</th><th className="px-3 py-2 text-right">Amount</th>
              <th className="px-3 py-2">Due</th><th className="px-3 py-2">Rule</th><th className="px-3 py-2">Status</th>
            </tr>
          </thead>
          <tbody>
            {shown.map((c) => (
              <tr key={c.id} className="border-t border-line hover:bg-paper">
                <td className="whitespace-nowrap px-3 py-2 font-mono"><Link className="text-brand-text underline" href={`/desk/cases/${c.id}`}>{c.id}</Link></td>
                <td className="px-3 py-2">{TYPE_NAMES[c.case_type] ?? "Unsorted"} <span className="text-xs text-muted">({c.case_type})</span></td>
                <td className="px-3 py-2">{RAIL_NAMES[c.rail] ?? "-"}{c.network ? ` · ${c.network[0]}${c.network.slice(1).toLowerCase()}` : ""}</td>
                <td className="px-3 py-2">{c.merchant}<div className="text-xs text-muted">{c.psp}</div></td>
                <td className="px-3 py-2 text-right font-mono">{rupees(c.amount_paise)}</td>
                <td className={`px-3 py-2 ${clockTone(c.hours_left)}`}>
                  {hoursLeft(c.hours_left)}<div className="text-xs font-normal text-muted">{when(c.due_at)}</div>
                </td>
                <td className="px-3 py-2"><span className="font-mono text-xs">{c.rule_id ?? "-"}</span> {(c.flags ?? []).includes("rule_verify") && <Verify />}</td>
                <td className="px-3 py-2"><Pill tone={statusTone(c.status)}>{c.status}</Pill></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// Overdue = red, due within 24 hours = ochre. The words ("overdue", "left") always show next to the color.
function clockTone(h: number | null | undefined) {
  if (h === null || h === undefined) return "";
  if (h < 0) return "font-semibold text-bad";
  if (h <= 24) return "font-semibold text-warn";
  return "";
}
