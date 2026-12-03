"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { api, hoursLeft, Json, RAIL_NAMES, rupees, TYPE_NAMES, when } from "@/lib/api";
import { Card, Explain, Pill, recTone, Verify } from "@/components/ui";

const TABS = ["Summary", "Clock & rule", "Evidence", "Agent consent", "Trace"] as const;
const RECS = [
  ["REFUND", "Refund"],
  ["ACCEPT", "Accept chargeback"],
  ["FIGHT", "Fight (submit evidence)"],
  ["WAIT_AND_INFORM", "Wait and inform customer"],
  ["ROUTE_TO_FRAUD", "Route to fraud team"],
] as const;

function KV({ rows }: { rows: [string, React.ReactNode][] }) {
  return (
    <dl className="grid grid-cols-[minmax(110px,40%)_1fr] gap-x-3 gap-y-1.5 text-sm">
      {rows.map(([k, v]) => (
        <div key={k} className="contents">
          <dt className="text-muted">{k}</dt>
          <dd className="break-words">{v ?? "-"}</dd>
        </div>
      ))}
    </dl>
  );
}

function Check({ ok, label }: { ok: boolean | undefined; label: string }) {
  if (ok === undefined) return null;
  return (
    <li className="flex items-start gap-2 text-sm">
      <span className={ok ? "text-ok" : "text-bad"} aria-hidden>{ok ? "✓" : "✗"}</span>
      <span>{label}</span>
    </li>
  );
}

export default function CaseView() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<Json>(null);
  const [pack, setPack] = useState<Json>(null);
  const [mandate, setMandate] = useState<Json>(null);
  const [trace, setTrace] = useState<Json[]>([]);
  const [tab, setTab] = useState<(typeof TABS)[number]>("Summary");
  const [notFound, setNotFound] = useState(false);

  const load = useCallback(async () => {
    const c = await api(`/cases/${id}`);
    if (c.status === 404) return setNotFound(true);
    setData(c.body);
    const [p, m, t] = await Promise.all([api(`/cases/${id}/packet`), api(`/cases/${id}/mandate`), api(`/cases/${id}/trace`)]);
    setPack(p.body);
    setMandate(m.body);
    setTrace(t.body?.steps ?? []);
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  if (notFound) return <p>No case {id}. <Link className="underline" href="/desk">Back to the queue</Link></p>;
  if (!data) return <p className="text-muted">Loading the case…</p>;

  const s = data.summary;
  const txn = data.transaction ?? {};
  const intake = data.case?.intake ?? {};
  const clock = data.clock;
  const isAgent = !!mandate?.mandate && mandate.mandate.type === "agent";
  const latest = data.decisions?.[0];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <Link href="/desk" className="text-sm text-muted underline">← Queue</Link>
          <h1 className="font-display text-2xl font-bold">
            {id} · {TYPE_NAMES[s.case_type] ?? "Unsorted"}
          </h1>
          <p className="text-sm text-muted">
            {s.merchant} · {s.psp} · {RAIL_NAMES[s.rail] ?? "-"}{s.network ? ` (${s.network})` : ""} · {rupees(s.amount_paise)} · received {when(s.received_at)}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Pill tone={s.status === "AWAITING_APPROVAL" ? "fight" : s.status === "NEEDS_HUMAN" ? "bad" : "plain"}>{s.status}</Pill>
          {s.outcome && <Pill tone="ok">outcome: {s.outcome}</Pill>}
          <Pill tone="ink">type from {s.type_from === "ai_triage" ? "AI triage" : "code pre-sort"}</Pill>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-[1fr_360px]">
        <div className="space-y-4">
          <div className="flex gap-1 overflow-x-auto rounded-xl border border-line bg-white p-1" role="tablist">
            {TABS.filter((t) => t !== "Agent consent" || mandate?.mandate).map((t) => (
              <button key={t} role="tab" aria-selected={tab === t} onClick={() => setTab(t)}
                className={`min-h-11 whitespace-nowrap rounded-lg px-3 text-sm ${tab === t ? "bg-ink text-paper" : "hover:bg-paper"}`}>
                {t === "Agent consent" && !isAgent ? "Mandate" : t}
              </button>
            ))}
          </div>

          {tab === "Summary" && (
            <Card title="What came in">
              <p className="rounded-lg bg-paper p-3 text-sm">“{intake.text ?? intake.message ?? "No customer text (system event)"}”</p>
              <div className="mt-3">
                <KV rows={[
                  ["Source", data.case.source.replaceAll("_", " ")],
                  ["Channel", intake.channel ?? "-"],
                  ["Payment status", txn.status],
                  ["Money reached merchant", txn.credit_confirmed === 1 ? "yes" : txn.credit_confirmed === 0 ? "no" : "-"],
                  ["Payment time", when(txn.created_at)],
                  ["Reference (RRN)", <span key="r" className="font-mono">{txn.rrn}</span>],
                  ["Card", txn.card_last4 ? `token only, ends ${txn.card_last4}; 3-D Secure: ${txn.three_ds}` : "-"],
                  ["Pre-sort reason", data.presort?.reason],
                ]} />
              </div>
              {data.statement_name?.flag && (
                <div className="mt-3 rounded-lg border border-warn/30 bg-warn-soft p-3 text-sm text-warn">
                  <strong>“Don&apos;t recognize this charge” check:</strong> {data.statement_name.hint}
                </div>
              )}
            </Card>
          )}

          {tab === "Clock & rule" && (
            <Card title="The clock (computed in code, not by the AI)">
              {clock ? (
                <div className="space-y-3 text-sm">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-display text-xl font-bold">{hoursLeft(clock.hours_left)}</span>
                    <span className="text-muted">due {when(clock.due_at)}</span>
                    {clock.rule_status === "verify" && <Verify />}
                    {clock.needs_human && <Pill tone="bad">needs a person</Pill>}
                  </div>
                  <p>{clock.explanation}</p>
                  <KV rows={[
                    ["Rule", <span key="r" className="font-mono">{clock.rule_id}</span>],
                    ["Title", clock.rule_title],
                    ["Citation", clock.citation],
                    ["Status", clock.rule_status],
                    ["Source", clock.source_url ? <a key="s" className="text-refund-text underline" href={clock.source_url} target="_blank" rel="noreferrer">open source</a> : "not linked"],
                  ]} />
                  <Explain term="a verify flag">The rule has not yet been checked against its primary source (an RBI, NPCI or card-network document). The desk still uses it, but shows the flag so nobody treats it as settled.</Explain>
                </div>
              ) : <p className="text-sm text-muted">No type yet, so no clock. A person or the AI triage must sort this case.</p>}
            </Card>
          )}

          {tab === "Evidence" && pack && (
            <Card title={`Evidence pack · ${Math.round((pack.completeness ?? 0) * 100)}% complete`}>
              {pack.missing_sections?.length > 0 && <p className="mb-2 text-sm text-bad">Missing: {pack.missing_sections.join(", ")}</p>}
              <div className="space-y-3">
                {Object.entries(pack.sections ?? {}).map(([k, v]) => (
                  <details key={k} className="rounded-lg border border-line p-3" open={["orders", "chargeback_notice", "statement_name"].includes(k)}>
                    <summary className="cursor-pointer font-medium">{k.replaceAll("_", " ")}</summary>
                    <pre className="mt-2 overflow-x-auto whitespace-pre-wrap break-words font-mono text-xs text-ink-2">{JSON.stringify(v, null, 2)}</pre>
                  </details>
                ))}
              </div>
              <p className="mt-3 text-xs text-muted">Mock connectors (order system, courier, helpdesk) are available through the API at /v1/connectors/…, labeled mock.</p>
            </Card>
          )}

          {tab === "Agent consent" && mandate?.mandate && (
            <Card title={isAgent ? "Agent consent: what the customer allowed" : "Mandate (standing permission)"}>
              <KV rows={[
                ["Mandate", <span key="m" className="font-mono">{mandate.mandate.id}</span>],
                ["Type", mandate.mandate.type],
                ["Agent", mandate.mandate.agent_id ? `${mandate.mandate.agent_id} on ${mandate.mandate.agent_platform}` : "-"],
                ["Instruction", mandate.mandate.instruction_text],
                ["Per-payment cap", rupees(mandate.mandate.per_payment_cap_paise)],
                ["Total cap", rupees(mandate.mandate.total_cap_paise)],
                ["Valid", `${when(mandate.mandate.valid_from)} to ${when(mandate.mandate.expires_at)}`],
                ["Revoked", mandate.mandate.revoked_at ? when(mandate.mandate.revoked_at) : "no"],
              ]} />
              <h3 className="mt-4 font-semibold">Code checks on this payment</h3>
              <ul className="mt-2 space-y-1">
                <Check ok={mandate.checks_for_this_payment?.signature_valid} label="Mandate signature valid (mock signature)" />
                <Check ok={mandate.checks_for_this_payment?.log_hash_chain_intact} label="Agent log hash chain intact (no edited rows)" />
                <Check ok={mandate.checks_for_this_payment?.over_per_payment_cap === undefined ? undefined : !mandate.checks_for_this_payment.over_per_payment_cap} label="Within the per-payment cap" />
                <Check ok={mandate.checks_for_this_payment?.over_total_cap === undefined ? undefined : !mandate.checks_for_this_payment.over_total_cap} label="Within the total cap" />
                <Check ok={mandate.checks_for_this_payment?.merchant_on_allowlist} label="Merchant on the allowlist" />
                <Check ok={mandate.checks_for_this_payment?.pre_debit_notice_24h} label="Pre-debit notice 24h+ before" />
                <Check ok={mandate.checks_for_this_payment?.paid_after_revocation === undefined ? undefined : !mandate.checks_for_this_payment.paid_after_revocation} label="Not debited after cancellation" />
                <Check ok={mandate.checks_for_this_payment?.guard_check_logged} label="Spend-guard check logged before payment" />
                <Check ok={mandate.checks_for_this_payment?.guard_checks_skipped === undefined ? undefined : mandate.checks_for_this_payment.guard_checks_skipped.length === 0}
                  label={`All 7 guard checks run${mandate.checks_for_this_payment?.guard_checks_skipped?.length ? ` (skipped: ${mandate.checks_for_this_payment.guard_checks_skipped.join(", ")})` : ""}`} />
                <Check ok={mandate.checks_for_this_payment?.cart_matches_payment} label="Cart total matches the payment" />
              </ul>
              {mandate.checks_for_this_payment?.agent_log && (
                <>
                  <h3 className="mt-4 font-semibold">Agent log for this cart</h3>
                  <ol className="mt-2 space-y-1 border-l-2 border-line pl-3 text-sm">
                    {mandate.checks_for_this_payment.agent_log.map((l: Json, i: number) => (
                      <li key={i}><span className="font-mono text-xs text-muted">{when(l.ts)}</span> <strong>{l.step}</strong>{l.decision ? ` → ${l.decision}` : ""}{l.reason ? `: ${l.reason}` : ""}</li>
                    ))}
                  </ol>
                </>
              )}
              <Explain term="a mandate">The customer&apos;s standing permission: for an AI agent, what it may buy, where, up to how much and until when. The merchant rarely sees it today; the desk brings it into the dispute.</Explain>
            </Card>
          )}

          {tab === "Trace" && (
            <Card title="AI triage trace">
              {trace.length === 0 ? (
                <p className="text-sm text-muted">The AI triage has not run on this case. Its steps (model, tokens, cost, time) appear here after a run.</p>
              ) : (
                <ol className="space-y-1 text-sm">
                  {trace.map((t) => (
                    <li key={t.id} className="flex flex-wrap gap-2">
                      <span className="font-mono text-xs text-muted">#{t.step}</span>
                      <span>{t.summary}</span>
                      {t.cost_usd ? <span className="text-xs text-muted">US${t.cost_usd.toFixed(4)} · {t.latency_ms} ms (measured)</span> : null}
                    </li>
                  ))}
                </ol>
              )}
            </Card>
          )}
        </div>

        <aside className="space-y-4">
          {data.win_chance?.applies && (
            <Card title="Win-chance if fought">
              <div className={`font-display text-2xl font-bold ${data.win_chance.level === "strong" ? "text-ok" : data.win_chance.level === "weak" ? "text-bad" : "text-warn"}`}>
                {data.win_chance.level}
              </div>
              <ul className="mt-2 space-y-1 text-sm">
                {data.win_chance.reasons.map((r: Json, i: number) => (
                  <li key={i}><span className={r.points >= 0 ? "text-ok" : "text-bad"}>{r.points >= 0 ? "+" : ""}{r.points}</span> {r.why}</li>
                ))}
              </ul>
              <p className="mt-2 text-xs text-muted">{data.win_chance.label}</p>
            </Card>
          )}
          {data.reason_code && (
            <Card title="Reason code">
              <div className="font-mono text-sm">{data.reason_code.unified_code} {data.reason_code.status === "verify" && <Verify />}</div>
              <p className="mt-1 text-sm">{data.reason_code.plain_words}</p>
              <p className="mt-1 text-xs text-muted">
                {data.reason_code.network ? `${data.reason_code.network} ${data.reason_code.network_code ?? "(code not yet checked)"} · ` : ""}
                PSP label: “{data.reason_code.psp_label}”
              </p>
            </Card>
          )}
          <ActionPanel id={id} data={data} latest={latest} onDone={load} />
        </aside>
      </div>
    </div>
  );
}

function ActionPanel({ id, data, latest, onDone }: { id: string; data: Json; latest: Json; onDone: () => void }) {
  const [rec, setRec] = useState<string>("REFUND");
  const [amount, setAmount] = useState<string>(String((data.summary.amount_paise ?? 0) / 100));
  const [who, setWho] = useState("asha");
  const [result, setResult] = useState<{ status: number; body: Json } | null>(null);
  const [busy, setBusy] = useState(false);
  const pendingAppr = (data.approvals ?? []).find((a: Json) => a.outcome === "PENDING" || a.outcome === "PARTIAL");
  const closed = ["CLOSED", "SUBMITTED"].includes(data.summary.status);

  async function propose() {
    setBusy(true);
    const body: Json = { recommendation: rec, requested_by: who };
    if (rec === "REFUND" || rec === "ACCEPT") body.amount_paise = Math.round(parseFloat(amount) * 100);
    const r = await api(`/cases/${id}/actions`, { method: "POST", body: JSON.stringify(body) });
    setResult(r);
    setBusy(false);
    onDone();
  }

  async function triage() {
    if (!confirm("This calls the Anthropic API with your key (about US$0.003 on Haiku, measured on one case). Continue?")) return;
    setBusy(true);
    const r = await api(`/cases/${id}/triage`, { method: "POST", body: JSON.stringify({ model: "haiku", effort: "medium" }) });
    setResult(r);
    setBusy(false);
    onDone();
  }

  return (
    <Card title="Decide">
      {latest && (
        <div className="mb-3 rounded-lg bg-paper p-3 text-sm">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-muted">Latest:</span>
            <Pill tone={recTone(latest.recommendation)}>{latest.recommendation}</Pill>
            <span>{latest.autonomy_level?.replaceAll("_", " ")}</span>
            {latest.approval_band && <Pill>band {latest.approval_band}</Pill>}
          </div>
          <div className="mt-1 text-xs text-muted">{latest.status} · by {latest.proposed_action?.requested_by ?? "triage agent"}</div>
        </div>
      )}
      {pendingAppr && (
        <p className="mb-3 text-sm">
          Waiting for approval ({pendingAppr.band}).{" "}
          <Link className="text-refund-text underline" href="/desk/approvals">Open the approval queue →</Link>
        </p>
      )}
      {closed ? (
        <p className="text-sm text-muted">This case is {data.summary.status.toLowerCase()}.</p>
      ) : !pendingAppr && (
        <div className="space-y-3">
          <fieldset className="space-y-1">
            <legend className="mb-1 text-sm font-medium">Recommendation</legend>
            {RECS.map(([v, label]) => (
              <label key={v} className="flex min-h-9 items-center gap-2 text-sm">
                <input type="radio" name="rec" value={v} checked={rec === v} onChange={() => setRec(v)} /> {label}
              </label>
            ))}
          </fieldset>
          {(rec === "REFUND" || rec === "ACCEPT") && (
            <label className="block text-sm">Amount (₹)
              <input className="mt-1 w-full rounded-lg border border-line px-3 py-2" inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value)} />
            </label>
          )}
          <label className="block text-sm">Your name (requester)
            <input className="mt-1 w-full rounded-lg border border-line px-3 py-2" value={who} onChange={(e) => setWho(e.target.value)} />
          </label>
          <button disabled={busy} onClick={propose} className="min-h-11 w-full rounded-lg bg-ink px-4 font-medium text-paper disabled:opacity-50">
            Propose (the gate decides)
          </button>
          <button disabled={busy} onClick={triage} className="min-h-11 w-full rounded-lg border border-line bg-white px-4 text-sm disabled:opacity-50">
            Ask the AI triage (live, costs a fraction of a cent)
          </button>
        </div>
      )}
      {result && (
        <div className={`mt-3 rounded-lg p-3 text-sm ${result.status === 403 ? "bg-bad-soft text-bad" : result.status === 202 ? "bg-fight-soft text-fight-text" : result.status < 300 ? "bg-ok-soft text-ok" : "bg-bad-soft text-bad"}`}>
          <strong>{result.status}</strong>{" "}
          {result.body?.result ?? result.body?.status ?? result.body?.error}
          <div className="mt-1">{result.body?.why ?? result.body?.message ?? result.body?.detail ?? result.body?.simulated}</div>
          {result.body?.guards?.map((g: string) => <div key={g} className="mt-1">{g}</div>)}
        </div>
      )}
      <Explain term="the gate">Code, not AI, decides the permission level. Safe steps run alone; refunds, acceptances, dispute replies and customer messages wait for the right approver; some actions are never allowed.</Explain>
    </Card>
  );
}
