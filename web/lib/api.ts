// Talks to the desk's REST API (FastAPI). The web app never holds business logic: rules, clocks and permissions
// all live in the Python core, so Postman, n8n and this app always agree.
// Prototype on synthetic data; no production users.

/* eslint-disable @typescript-eslint/no-explicit-any */
export type Json = any;

export const API = "/api/desk"; // forwarded to the FastAPI server by next.config.ts

export async function api(path: string, init?: RequestInit): Promise<{ status: number; body: Json }> {
  const res = await fetch(API + path, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    cache: "no-store",
  });
  let body: Json = null;
  try {
    body = await res.json();
  } catch {
    body = null;
  }
  return { status: res.status, body };
}

// Money is stored in paise (Rs 1 = 100 paise). Indian digit grouping: 1,00,000.
export function rupees(paise: number | null | undefined): string {
  if (paise === null || paise === undefined) return "-";
  const r = paise / 100;
  return "₹" + r.toLocaleString("en-IN", { minimumFractionDigits: r % 1 ? 2 : 0, maximumFractionDigits: 2 });
}

export function when(ts: string | null | undefined): string {
  if (!ts) return "-";
  const d = new Date(ts);
  return d.toLocaleString("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "Asia/Kolkata" });
}

export function hoursLeft(h: number | null | undefined): string {
  if (h === null || h === undefined) return "no clock";
  if (h < 0) return `${Math.round(-h / 24)}d overdue`;
  if (h < 48) return `${Math.round(h)}h left`;
  return `${Math.round(h / 24)}d left`;
}

export const TYPE_NAMES: Record<string, string> = {
  A: "UPI debit, no order",
  B: "UPI transfer not credited",
  C: "UPI complaint (UDIR)",
  D: "Fraud claim",
  E: "Card fraud chargeback",
  F: "Card: not as described",
  G: "Mandate / subscription",
  H: "Reserve Pay complaint",
  I1: "AI agent: poor choice",
  I2: "AI agent: outside mandate",
  I3: "AI agent: duplicate",
  J: "Refund delayed",
  K: "Net banking debit, no order",
  L: "Wallet debit, no order",
  M: "eNACH dispute",
  N: "Pre-dispute alert",
};

export const RAIL_NAMES: Record<string, string> = {
  UPI: "UPI",
  UPI_AUTOPAY: "UPI AutoPay",
  UPI_RESERVE_PAY: "UPI Reserve Pay",
  CARD: "Card",
  ENACH: "eNACH",
  NETBANKING: "Net banking",
  WALLET: "Wallet",
};

export const HONESTY = "Prototype on synthetic data; no production users. No real money moves: approved actions are simulated.";
