import Link from "next/link";
import { HONESTY } from "@/lib/api";

export function Logo({ dark = false }: { dark?: boolean }) {
  // Brand kit logo: an F of two fenders (the UPI and card rails) over an amber wheel (the payment at stake).
  return <img src={dark ? "/brand/fendr-horizontal-dark.svg" : "/brand/fendr-horizontal-light-sage.svg"} alt="Fendr" width={86} height={28} className="h-7 w-auto" />;
}

export function Footer() {
  return (
    <footer className="mt-auto border-t border-line bg-white px-4 py-4 text-xs text-muted">
      <div className="mx-auto max-w-6xl">{HONESTY} Merchants, PSPs and customers are fictional; tokens only, never card numbers.</div>
    </footer>
  );
}

export function Pill({ children, tone = "plain" }: { children: React.ReactNode; tone?: "plain" | "fight" | "refund" | "ok" | "bad" | "warn" | "verify" | "ink" }) {
  const tones: Record<string, string> = {
    plain: "bg-paper text-ink-2 border-line",
    fight: "bg-fight-soft text-fight-text border-fight/40",
    refund: "bg-refund-soft text-refund-text border-refund/40",
    ok: "bg-ok-soft text-ok border-ok/30",
    bad: "bg-bad-soft text-bad border-bad/30",
    warn: "bg-warn-soft text-warn border-warn/30",
    verify: "bg-verify-soft text-verify border-verify/30",
    ink: "bg-ink text-paper border-ink",
  };
  return <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium ${tones[tone]}`}>{children}</span>;
}

export function Verify() {
  return (
    <Pill tone="verify">
      <span aria-hidden>⚠</span> verify
    </Pill>
  );
}

export function Card({ title, children, right }: { title?: string; children: React.ReactNode; right?: React.ReactNode }) {
  return (
    <section className="rounded-xl border border-line bg-white p-4">
      {title && (
        <div className="mb-3 flex items-center justify-between gap-2">
          <h2 className="font-display text-sm font-semibold uppercase tracking-wide text-muted">{title}</h2>
          {right}
        </div>
      )}
      {children}
    </section>
  );
}

export function recTone(rec?: string | null): "fight" | "refund" | "plain" | "bad" {
  if (rec === "FIGHT") return "fight";
  if (rec === "REFUND" || rec === "ACCEPT") return "refund";
  if (rec === "ROUTE_TO_FRAUD") return "bad";
  return "plain";
}

export function Explain({ term, children }: { term: string; children: React.ReactNode }) {
  return (
    <details className="text-xs text-muted">
      <summary className="cursor-pointer select-none underline decoration-dotted">What is {term}?</summary>
      <p className="mt-1">{children}</p>
    </details>
  );
}

export function ButtonLink({ href, children, tone = "ink" }: { href: string; children: React.ReactNode; tone?: "ink" | "light" }) {
  const cls = tone === "ink" ? "bg-ink text-paper hover:bg-ink-2" : "bg-white text-ink border border-line hover:bg-paper";
  return (
    <Link href={href} className={`inline-flex min-h-11 items-center rounded-lg px-4 font-medium ${cls}`}>
      {children}
    </Link>
  );
}
