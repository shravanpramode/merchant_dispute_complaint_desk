"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api, Json, TYPE_NAMES } from "@/lib/api";
import { Card, Explain, Pill } from "@/components/ui";

const SAMPLES = [
  "I don't recognize this charge from VWK RETAIL PVT PUNE on my card.",
  "Money was debited by UPI but the order never got placed.",
  "I never made this payment. Someone has used my account.",
];

export default function Intake() {
  const [text, setText] = useState(SAMPLES[0]);
  const [txnRef, setTxnRef] = useState("");
  const [key, setKey] = useState("");
  useEffect(() => setKey("ticket-" + Math.random().toString(36).slice(2, 10)), []); // a fresh key per visit, made in the browser
  const [log, setLog] = useState<{ status: number; body: Json }[]>([]);

  async function send() {
    const body: Json = { source: "support_ticket", channel: "helpdesk_email", text };
    if (txnRef.trim()) body.txn_ref = txnRef.trim();
    const r = await api("/cases", { method: "POST", body: JSON.stringify(body), headers: { "Idempotency-Key": key } });
    setLog((l) => [r, ...l]);
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="font-display text-2xl font-bold">New case from a ticket</h1>
        <p className="text-sm text-muted">This is what the n8n intake workflow (or a helpdesk) does: send the customer&apos;s words to the desk, which opens a case once and pre-sorts it.</p>
      </div>
      <Card title="Ticket">
        <div className="space-y-3">
          <label className="block text-sm">What the customer wrote
            <textarea className="mt-1 w-full rounded-lg border border-line px-3 py-2" rows={3} value={text} onChange={(e) => setText(e.target.value)} />
          </label>
          <div className="flex flex-wrap gap-2">
            {SAMPLES.map((s) => <button key={s} onClick={() => setText(s)} className="rounded-full border border-line px-3 py-1 text-xs">{s.slice(0, 32)}…</button>)}
          </div>
          <label className="block text-sm">Payment reference (RRN), if the customer gave one
            <input className="mt-1 w-full rounded-lg border border-line px-3 py-2 font-mono" value={txnRef} onChange={(e) => setTxnRef(e.target.value)} placeholder="optional" />
          </label>
          <label className="block text-sm">Idempotency-Key
            <div className="mt-1 flex gap-2">
              <input className="w-full rounded-lg border border-line px-3 py-2 font-mono" value={key} onChange={(e) => setKey(e.target.value)} />
              <button onClick={() => setKey("ticket-" + Math.random().toString(36).slice(2, 10))} className="rounded-lg border border-line px-3 text-sm">New key</button>
            </div>
          </label>
          <button onClick={send} className="min-h-11 rounded-lg bg-ink px-4 font-medium text-paper">Send to the desk</button>
          <Explain term="an Idempotency-Key">A unique label for this request. Press Send twice with the same key: the desk returns the same case instead of opening a second one. Change the text but keep the key, and the desk refuses (409), because the same key must mean the same request.</Explain>
        </div>
      </Card>
      {log.map((r, i) => (
        <div key={i} className={`rounded-xl border p-4 text-sm ${r.status === 201 ? "border-ok/30 bg-ok-soft" : r.status === 200 ? "border-brand-text/30 bg-brand-soft" : "border-bad/30 bg-bad-soft"}`}>
          <div className="flex flex-wrap items-center gap-2">
            <strong>{r.status}</strong>
            {r.body?.case_id && <Link className="font-mono underline" href={`/desk/cases/${r.body.case_id}`}>{r.body.case_id}</Link>}
            {r.body?.repeat && <Pill tone="refund">repeat: no new case</Pill>}
            {r.body?.dont_recognize && <Pill tone="warn">“don&apos;t recognize” flag</Pill>}
            {r.body?.presort && <Pill>pre-sort: {r.body.presort.case_type ? `${r.body.presort.case_type} · ${TYPE_NAMES[r.body.presort.case_type]}` : "unsorted"} ({r.body.presort.confidence})</Pill>}
          </div>
          <p className="mt-1">{r.body?.note ?? r.body?.message ?? ""}</p>
        </div>
      ))}
    </div>
  );
}
