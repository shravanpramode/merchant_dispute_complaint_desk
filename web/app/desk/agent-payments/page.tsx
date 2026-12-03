"use client";

import { useCallback, useEffect, useState } from "react";
import { api, Json, rupees, when } from "@/lib/api";
import { Card, Explain, Pill } from "@/components/ui";

const MERCHANTS = [["m_tamarind_basket", "Tamarind Basket (grocery)"], ["m_voltwick", "Voltwick Electronics"], ["m_goldleaf", "Goldleaf Savings Co. (digital gold)"], ["m_saanjh_stream", "Saanjh Stream"]];

export default function AgentPayments() {
  const [mandates, setMandates] = useState<Json[]>([]);
  const [customer, setCustomer] = useState("");
  const [form, setForm] = useState({ instruction: "Reorder my usual groceries every Sunday", cap: "3000", total: "12000", days: "30", allow: "m_tamarind_basket", category: "grocery" });
  const [created, setCreated] = useState<Json>(null);
  const [check, setCheck] = useState({ mandate: "", merchant: "m_tamarind_basket", amount: "2500", category: "grocery" });
  const [guard, setGuard] = useState<Json>(null);

  const load = useCallback(async () => {
    const r = await api("/mandates?type=agent&limit=30");
    setMandates(r.body.mandates ?? []);
    if (!customer && r.body.mandates?.length) setCustomer(r.body.mandates[0].customer_token);
  }, [customer]);
  useEffect(() => {
    load();
  }, [load]);

  async function create() {
    const r = await api("/mandates", {
      method: "POST",
      body: JSON.stringify({
        customer_token: customer, agent_id: "agent_concierge_ai_01", agent_platform: "Concierge-AI", instruction: form.instruction,
        per_payment_cap_paise: Math.round(parseFloat(form.cap) * 100), total_cap_paise: Math.round(parseFloat(form.total) * 100),
        valid_days: parseInt(form.days), merchants_allowlist: [form.allow], categories: form.category ? [form.category] : [],
      }),
    });
    setCreated(r);
    if (r.status === 201) setCheck((c) => ({ ...c, mandate: r.body.mandate_id }));
    load();
  }

  async function runGuard() {
    const r = await api("/spend-guard/check", {
      method: "POST",
      body: JSON.stringify({ mandate_id: check.mandate, merchant_id: check.merchant, amount_paise: Math.round(parseFloat(check.amount) * 100), category: check.category || null }),
    });
    setGuard(r);
  }

  const input = "mt-1 w-full rounded-lg border border-line px-3 py-2";
  return (
    <div className="space-y-5">
      <div>
        <h1 className="font-display text-2xl font-bold">Agent payments</h1>
        <p className="text-sm text-muted">Permission first, then payments. Capture what the customer allowed an AI agent to do, then check every proposed payment against it.</p>
        <Explain term="the spend guard">A check that runs before each agent payment: is the mandate valid and unexpired, is the merchant and category allowed, is it under both caps, is it a duplicate? It answers ALLOW or BLOCK and issues a signed receipt. It never changes the mandate; only the customer can.</Explain>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="1. Capture a mandate">
          <div className="space-y-2 text-sm">
            <label className="block">Customer token
              <select className={input} value={customer} onChange={(e) => setCustomer(e.target.value)}>
                {[...new Map(mandates.map((m) => [m.customer_token, m.customer])).entries()].map(([t, n]) => <option key={t} value={t}>{n} ({t.slice(0, 18)}…)</option>)}
              </select>
            </label>
            <label className="block">Instruction<input className={input} value={form.instruction} onChange={(e) => setForm({ ...form, instruction: e.target.value })} /></label>
            <div className="grid grid-cols-3 gap-2">
              <label>Per payment ₹<input className={input} value={form.cap} onChange={(e) => setForm({ ...form, cap: e.target.value })} /></label>
              <label>Total ₹<input className={input} value={form.total} onChange={(e) => setForm({ ...form, total: e.target.value })} /></label>
              <label>Days<input className={input} value={form.days} onChange={(e) => setForm({ ...form, days: e.target.value })} /></label>
            </div>
            <label className="block">Allowed merchant
              <select className={input} value={form.allow} onChange={(e) => setForm({ ...form, allow: e.target.value })}>
                {MERCHANTS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
            </label>
            <label className="block">Allowed category<input className={input} value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} /></label>
            <button onClick={create} className="min-h-11 rounded-lg bg-ink px-4 font-medium text-paper">Capture mandate</button>
            {created && <p className={`rounded-lg p-2 ${created.status === 201 ? "bg-ok-soft text-ok" : "bg-bad-soft text-bad"}`}>{created.status === 201 ? `Created ${created.body.mandate_id} (mock-signed)` : created.body.message}</p>}
          </div>
        </Card>

        <Card title="2. Check a proposed payment">
          <div className="space-y-2 text-sm">
            <label className="block">Mandate
              <select className={input} value={check.mandate} onChange={(e) => setCheck({ ...check, mandate: e.target.value })}>
                <option value="">Choose…</option>
                {mandates.map((m) => <option key={m.mandate_id} value={m.mandate_id}>{m.mandate_id} · {m.customer} · cap {rupees(m.per_payment_cap_paise)}</option>)}
              </select>
            </label>
            <label className="block">Merchant
              <select className={input} value={check.merchant} onChange={(e) => setCheck({ ...check, merchant: e.target.value })}>
                {MERCHANTS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
            </label>
            <div className="grid grid-cols-2 gap-2">
              <label>Amount ₹<input className={input} value={check.amount} onChange={(e) => setCheck({ ...check, amount: e.target.value })} /></label>
              <label>Category<input className={input} value={check.category} onChange={(e) => setCheck({ ...check, category: e.target.value })} /></label>
            </div>
            <button disabled={!check.mandate} onClick={runGuard} className="min-h-11 rounded-lg bg-ink px-4 font-medium text-paper disabled:opacity-50">Run the spend guard</button>
            {guard?.body?.decision && (
              <div className="rounded-lg border border-line p-3">
                <Pill tone={guard.body.decision === "ALLOW" ? "ok" : "bad"}>{guard.body.decision}</Pill> <span>{guard.body.reason}</span>
                <ul className="mt-2 space-y-1">
                  {Object.entries(guard.body.checks).map(([k, v]: [string, Json]) => (
                    <li key={k}><span className={v.pass ? "text-ok" : "text-bad"}>{v.pass ? "✓" : "✗"}</span> <span className="font-mono text-xs">{k}</span>: {v.why}</li>
                  ))}
                </ul>
                <p className="mt-2 break-all font-mono text-xs text-muted">receipt {guard.body.receipt.receipt_id} · {guard.body.receipt.signature.slice(0, 40)}…</p>
              </div>
            )}
            {guard && !guard.body?.decision && <p className="rounded-lg bg-bad-soft p-2 text-bad">{guard.body?.message ?? guard.status}</p>}
          </div>
        </Card>
      </div>

      <Card title="Agent mandates on file">
        <ul className="divide-y divide-line text-sm">
          {mandates.map((m) => (
            <li key={m.mandate_id} className="py-2">
              <span className="font-mono">{m.mandate_id}</span> · {m.customer} · “{m.instruction}” · cap {rupees(m.per_payment_cap_paise)} / total {rupees(m.total_cap_paise)} ·
              allow {m.merchants_allowlist.join(", ") || "any"} · until {when(m.expires_at)}
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
