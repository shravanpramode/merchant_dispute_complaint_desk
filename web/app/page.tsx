import { ButtonLink, Footer, Logo } from "@/components/ui";

const STEPS = [
  ["Everything lands in one queue", "UPI complaints, card chargebacks, failed payments, mandate complaints and bank alerts, from any PSP."],
  ["Code starts the right clock", "Each case gets its deadline from a rules table, with the source cited. Unchecked rules carry a ⚠ verify flag."],
  ["The evidence builds itself", "Order, delivery, payment, mandate and the AI agent's log, in one pack, with a modeled win-chance."],
  ["A person approves money moves", "The desk acts alone only on safe steps. Refunds need the right approver. Some things it never does."],
];

const RAILS = ["UPI", "UPI AutoPay", "UPI Reserve Pay", "Visa", "Mastercard", "RuPay", "Card e-mandates", "Card EMI", "eNACH", "Net banking", "Wallets", "Pre-dispute alerts"];

export default function Landing() {
  return (
    <>
      <header className="bg-ink text-paper">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <Logo dark />
          <ButtonLink href="/desk" tone="light">Open the desk</ButtonLink>
        </div>
        <section className="mx-auto grid max-w-6xl gap-10 px-4 pb-16 pt-10 md:grid-cols-2 md:items-center">
          <div>
            <p className="mb-3 text-sm uppercase tracking-widest text-fight-on-dark">For a merchant&apos;s payment-ops team</p>
            <h1 className="font-display text-4xl font-bold leading-tight md:text-5xl">Fight the bad ones. Refund the fair ones.</h1>
            <p className="mt-4 max-w-xl text-paper/80">
              Fendr is a prototype desk that puts UPI and card disputes, failed payments and mandate complaints from several PSPs into one
              case file, and brings the evidence from AI-agent payments to the dispute.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <ButtonLink href="/desk" tone="light">Open the desk</ButtonLink>
              <ButtonLink href="/desk/cases/C-0065">See an AI-agent case</ButtonLink>
            </div>
            <p className="mt-6 text-xs text-paper/60">Prototype on synthetic data; no production users.</p>
          </div>
          <div className="relative mx-auto h-40 w-[420px] max-w-full overflow-hidden" aria-label="Amber dots bounce off a fender; green dots pass through to a refund lane">
            <svg className="absolute inset-0" width="420" height="160" aria-hidden>
              <path d="M 250 20 Q 290 70 250 120" fill="none" stroke="#f6f5f0" strokeWidth="6" strokeLinecap="round" />
              <text x="300" y="150" fill="#8ecfa7" fontSize="11" fontFamily="monospace">REFUND LANE →</text>
              <text x="40" y="20" fill="#faa684" fontSize="11" fontFamily="monospace">← DEFLECTED</text>
            </svg>
            <span className="fender-dot fight" />
            <span className="fender-dot fight d2" />
            <span className="fender-dot refund d3" />
            <span className="fender-dot refund" />
          </div>
        </section>
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-12">
        <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[["12", "payment types (rails and flows)"], ["1", "queue across PSPs"], ["Every", "clock cites its rule"], ["0", "card numbers stored"]].map(([n, l]) => (
            <div key={l} className="rounded-xl border border-line bg-white p-4">
              <div className="font-display text-3xl font-bold">{n}</div>
              <div className="text-sm text-muted">{l}</div>
            </div>
          ))}
        </section>

        <h2 className="mt-12 font-display text-2xl font-bold">How it works</h2>
        <ol className="mt-4 grid gap-4 md:grid-cols-4">
          {STEPS.map(([t, d], i) => (
            <li key={t} className="rounded-xl border border-line bg-white p-4">
              <div className="font-mono text-xs text-muted">STEP {i + 1}</div>
              <div className="mt-1 font-semibold">{t}</div>
              <p className="mt-2 text-sm text-muted">{d}</p>
            </li>
          ))}
        </ol>

        <h2 className="mt-12 font-display text-2xl font-bold">Payment types covered</h2>
        <div className="mt-4 flex flex-wrap gap-2">
          {RAILS.map((r) => (
            <span key={r} className="rounded-full border border-line bg-white px-3 py-1 text-sm">{r}</span>
          ))}
        </div>

        <section className="mt-12 grid gap-4 md:grid-cols-3">
          <div className="rounded-xl bg-ink p-5 text-paper">
            <div className="font-mono text-xs text-paper/60">ACTS ALONE</div>
            <p className="mt-2 text-sm">Sort the case, pull records, compute the deadline, draft the evidence, answer status questions, route fraud claims to the risk team.</p>
          </div>
          <div className="rounded-xl bg-ink p-5 text-paper">
            <div className="font-mono text-xs text-fight-on-dark">CONFIRMS FIRST</div>
            <p className="mt-2 text-sm">Refund, accept a chargeback, submit a dispute reply, contact the customer. The right approver signs off by amount.</p>
          </div>
          <div className="rounded-xl bg-ink p-5 text-paper">
            <div className="font-mono text-xs text-bad-on-dark">NEVER</div>
            <p className="mt-2 text-sm">Change a spend cap or mandate, move money above the limit, delete records, edit rules, or decide a fraud claim.</p>
          </div>
        </section>

        <section className="mt-12 rounded-xl border border-line bg-white p-5">
          <h2 className="font-display text-xl font-bold">Honest status</h2>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-muted">
            <li>A working prototype on synthetic data, with no production users. All merchants, PSPs and customers are fictional.</li>
            <li>Approved actions are simulated. Nothing reaches a bank, a PSP or a customer.</li>
            <li>Rules not yet checked against their primary source show a ⚠ verify flag, in the data and on screen.</li>
            <li>Other tools already cover parts of this space (for example, PSP-specific dispute tools and card-only dispute tools). The aim here is a desk that is provider-neutral, across UPI and cards, with agent-payment evidence.</li>
          </ul>
        </section>
      </main>
      <Footer />
    </>
  );
}
