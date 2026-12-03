# Merchant Dispute and Complaint Desk: Complete Product Brainstorm and Design Document

> **Name:** Fendr (decided 3 Dec 2026; earlier working title: Merchant Dispute and Complaint Desk, "the desk")
> **Updated 3 Dec 2026:** v1 now also covers RuPay, card e-mandates, eNACH (type M), net banking (K), wallets (L), a card EMI flag and pre-dispute alerts (N). This file keeps the original 24 Nov analysis; the current scope is in PRD.md v0.2 and docs/DECISIONS.md (D14 to D18).
> **Status:** Prototype on synthetic data. No production users. Nothing in this document has been validated with a real merchant yet.
> **Scope (MVP):** Indian merchants on one or more payment providers. Rails: UPI (including AutoPay and Reserve Pay mandates) and cards (Visa, Mastercard, RuPay patterns). Plus an agent-payment evidence module for payments an AI agent made.
> **Build:** Claude Code, 2-day sprint, Python core + FastAPI + Claude API + MCP; Next.js web app on Vercel; SQLite locally and Supabase Postgres when hosted; n8n workflows and a Postman collection.
> **Prepared:** 24 Nov 2026, from the analysis completed 14 to 23 Nov 2026. Where earlier notes differ, the 23 Nov 2026 revisions win.

**How to read the numbers in this file.** Every figure carries one of three labels:
- **reported**: from a cited public source (news, regulator, survey, vendor page). Vendor pages sell products in this space; they are used for what was launched or what rules say, not as neutral measurement.
- **modeled/targeted**: an assumption or a goal I set. Nothing here is a result.
- **measured**: from my own eval runs. There are none yet; they arrive on Day 2.

---

## 1. THE PROBLEM THE DESK SOLVES

### 1.1 Core problem statement

When a payment goes wrong in India, the merchant's operations team has to answer four questions fast: *what kind of problem is this, which rule and clock governs it, what proof do we have, and what should we do?* Today the answers are scattered:

- **Across rails.** UPI problems follow RBI's failed-transaction clocks and NPCI's UDIR complaint system. Card disputes follow Visa, Mastercard and RuPay reason codes and deadlines. AutoPay and Reserve Pay mandates add their own notice and limit rules. Each has its own vocabulary and its own deadline logic.
- **Across providers.** A mid-sized Indian merchant often uses two or three payment service providers (PSPs) for cost and uptime. Each PSP has its own dashboard, its own dispute screen and, increasingly, its own AI ops agent that only sees that PSP's transactions.
- **Across systems.** The proof sits in the order system, the delivery system, the PSP dashboard, the support tool and, for agent payments, the AI agent platform's logs.

So ops teams gather evidence by hand, miss clocks, refund when they could have won, fight when they should have refunded, and cannot see what an AI agent was actually allowed to buy.

**The new twist: agent-initiated payments.** AI agents now pay on a person's behalf inside a standing permission (a *mandate*: how much, where, until when). When such a purchase is disputed, the record of what the person allowed sits with the agent platform, not with the merchant who must prove the sale. Neither the card networks nor NPCI have written a dispute procedure for agent payments (reported, as of 23 Nov 2026).

### 1.2 Evidence that the pain is real (all reported)

| Signal | Figure | Source |
|---|---|---|
| UPI volume | 21.6 billion transactions in Dec 2025 | National Herald |
| AutoPay complaints | RBI asked NPCI (Feb 2026) to examine a rise in wrong AutoPay debits and hard-to-cancel mandates | Angel One |
| Card complaints to RBI Ombudsman | Up 20% to 50,811 in FY25; total Ombudsman complaints 13.34 lakh; mobile and electronic banking 49,951 | Business Standard |
| UPI fraud | 12.64 lakh incidents worth ₹981 crore in FY25; 10.64 lakh worth ₹805 crore in FY26 to November | Lok Sabha reply, 15 Dec 2025 |
| UPI technical declines | About 0.7–0.8% overall; some banks far higher (Baroda UP Bank 7.26%, Feb 2026) | Inc42; Outlook Money |
| UPI chargeback rule changes | NPCI changed chargeback handling twice in 2025 (auto accept/reject using TCC and RET from 15 Feb 2025; remitter-bank good-faith negative chargeback from 15 Jul 2025) | Angel One (verify against NPCI circulars) |
| Global chargebacks | Projected $36.9 billion in 2026 | Chargeflow, citing Mastercard |
| Agent dispute value case | 25% of consumers would stop using an agent if a purchase was hard to dispute; 42% of merchants testing agent commerce | Checkout.com, Agentic Commerce 2026 |
| Agent adoption | 53% of consumers used AI for shopping; 14% of AI users (about 9% of all consumers) let AI complete a purchase | McKinsey survey, ~21,000 consumers, 11 markets incl. India, June 2026 |

### 1.3 Why now

- **Today's pain is large and rising:** UPI scale, rising AutoPay complaints, rising card complaints, two NPCI chargeback rule changes in one year.
- **Missing a clock is expensive.** RBI's turnaround-time (TAT) rules make the bank pay the customer ₹100 a day after the deadline, and consumer courts add damages. A Delhi consumer commission turned an unreversed ₹10,000 ATM debit into a ₹59,600 payout (Sept 2026, reported).
- **Agent payments are live in India.** Pine Labs P3P has been live since 11 Jun 2026; Razorpay and NPCI piloted agent payments on ChatGPT (Oct 2025) and Claude (Feb 2026) using UPI Reserve Pay; NPCI's Unified Agent Protocol was reported in Sept 2026 but not launched (reported).
- **The rule-makers have not written agent dispute rules.** Visa's 24 Oct 2026 Core Rules make the cardholder responsible for an agent provider's actions but add no agent dispute procedure; Mastercard's rules say nothing about agents (reported via Chargeflow; verify). A Business Standard panel (Oct 2026) said liability sits with the human or the regulated entity, never the agent, and Juspay expects traceability standards in 12–18 months.

### 1.4 What happens today (status quo, as I understand it; to be validated in ops conversations)

1. A complaint arrives by one of many doors: a UDIR complaint routed through the merchant's bank and PSP, a chargeback notice in a PSP dashboard, a support ticket ("money cut, order not placed"), an email from a customer about an AutoPay debit.
2. A support or ops person works out what type of problem it is, often by opening two or three PSP dashboards.
3. They look up (or remember) the deadline. Card deadlines come from the PSP notice; UPI rules come from memory or a wiki.
4. They gather proof from the order system, the delivery partner, the PSP and old emails, and paste it into a response.
5. They decide to refund, accept or fight, often under time pressure and without a consistent policy.
6. For agent purchases, they usually have no record of what the customer allowed, so they cannot show the agent stayed inside its mandate.

**Pain this creates (modeled, to be validated):** missed clocks that turn into auto-chargebacks; inconsistent decisions; slow evidence assembly; no view across PSPs; no defence for agent purchases; dispute ratios creeping toward card-network monitoring thresholds (Visa VAMP 1.5% from 1 Apr 2026; Mastercard ECM 1.5–2.99%, reported via a vendor page, verify).

### 1.5 Real cases that show the stakes (reported)

| Case | What happened | What it teaches the desk |
|---|---|---|
| OpenAI Operator, "the $31 eggs", US, Feb 2025 | Asked to *find* cheap eggs, the agent *bought* them on Instacart for $31.43 on a saved card without asking | The card was authorized; the decision was not. No card reason code says "my agent went beyond what I asked". The desk must compare the instruction with the order |
| Punjab & Sind Bank, Delhi consumer commission, Sept 2026 | ₹10,000 ATM debit, no cash, not reversed; bank ordered to pay ₹59,600 in total | Missing an RBI clock multiplies the cost. Clocks must be computed by code, with the rule cited |
| HDFC Bank, Mumbai consumer commission, 30 Sept 2026 | ₹92,525 lost in nine fraudulent UPI payments after the customer asked for a block; repaid with 9% interest | Once told, slow action makes the loss yours. Fraud claims need fast routing to a fraud team |
| Federal Bank, Thiruvananthapuram consumer commission, 5 Aug 2026 | ₹9,854 unauthorized UPI debits; resolved five years later | Unclear evidence makes small disputes last years. One clean evidence pack shortens them |

---

## 2. PAIN POINTS, RANKED (23 Nov 2026 revision)

Scored 1–5 on **Size** (money or volume at stake), **Industry demand** (how actively payments companies are investing in it), **Gap** (how unsolved it is), **Build** (can one person demonstrate it credibly). Scores are my judgment. Ties broken by Gap, then Size, then Demand.

| Rank | Pain point | S / D / G / B = Total | Covered by the desk? |
|---|---|---|---|
| 1 | Failed payments, disputes and mandate (AutoPay) complaints across UPI and cards | 5/4/3/5 = 17 | **Yes, core** |
| 2 | Trust, authorization proof and disputes for agent-initiated payments | 3/5/4/3 = 15 | **Yes, agent module** |
| 3 | Safe autonomy for AI that touches money | 4/5/2/4 = 15 | **Yes, autonomy ladder + evals** |
| 4 | UPI fraud and scam recovery | 5/4/2/3 = 14 | Partly: fraud claims are detected and routed, never adjudicated |
| 5 | Reconciliation and payment-ops fragmentation | 5/3/2/4 = 14 | Partly: one case file across PSPs |
| 6 | Cross-border payment compliance for MSME exporters | 4/2/3/4 = 13 | No |
| 7 | Authorization rate and routing | 4/5/2/2 = 13 | No |
| 8 | KYC and AML onboarding | 4/4/1/2 = 11 | No (deliberately out) |
| 9 | Merchant attrition and pricing | 3/2/2/2 = 9 | No |

**Decision:** build one product that covers pains 1, 2 and 3. Lead with today's pain (failed payments, chargebacks, mandate complaints). Stand out with the agent-payment evidence module. Use the eval scorecard to prove the autonomy is safe.

---

## 3. MARKET AND WHITE SPACE

### 3.1 Who already covers what (re-checked 23 Nov 2026)

| Player | Covers | Leaves open |
|---|---|---|
| Adyen | UPI disputes inside its global dispute tools (Mar 2026) | Only Adyen merchants |
| NPST | UPI UDIR platform for banks and merchants | Bank-side; not cross-rail |
| Chargeflow, Justt, Verifi, Midigator, Sift, Signifyd, Riskified, Forter (Dispute Agent, Jun 2026) | Card dispute automation | No UPI |
| Chargebacks911 | Indemnity for agent-purchase chargebacks (3 Nov 2026) | Terms not public; cards only |
| Pine Labs P3P and Grantex | Agent UPI payments with identity, delegated authorization, spend controls and a hash-chain audit trail usable for disputes | Only P3P payments |
| Cashfree Relay, PayU Agent HQ, Razorpay Agent Studio | Merchant ops agents (retries, dispute filing, refunds, settlements) | Each only for its own merchants |
| Visa Intelligent Commerce and TAP, Mastercard Agent Pay, Google AP2, OpenAI/Stripe ACP | Agent identity, tokens, intent, signed mandates | Authorize the payment; no dispute packet afterwards |
| NPCI UPI HELP | Consumers see and pause mandates | No merchant-side tool |
| Pine Labs Cora | Cyber-fraud complaints from intake to closure | Fraud only |

### 3.2 White space, ranked

1. **One provider-neutral case file** for UPI and card disputes, failed payments and complaints, for merchants on several PSPs. (Strongest: paying pain today, still open.)
2. **Turning an agent's consent record into dispute evidence**, across agent platforms. (Open across platforms; small volume; risk that NPCI builds the core.)
3. **Merchant-side resolution of mandate complaints** (AutoPay and Reserve Pay: why did this debit happen, how is it reversed or cancelled).
4. **A public eval benchmark for payment agents** (low confidence that none exists).

UPI fraud recovery is **not** white space; banks, the government's cyber-fraud system and Pine Labs' Cora work on it.

### 3.3 The claim that holds

> "Provider-neutral, across UPI and cards, with agent-payment evidence."

Not "first", not "novel". Adyen joins UPI and cards for its own merchants; Pine Labs keeps agent audit trails for its own protocol; card tools skip UPI. The desk's difference is the combination, for a merchant on several providers.

### 3.4 Differentiators (design intent, not validated)

| The desk | Typical alternative |
|---|---|
| Provider-neutral: one case file across PSPs | Each PSP's dashboard or ops agent sees only its own transactions |
| UPI + cards + mandates in one queue | Card-only dispute tools; UPI handled by email or bank portals |
| Every clock computed by code from a cited rule, with a visible `verify` flag when the rule is not yet checked against primary text | Deadlines from memory or a wiki |
| Agent consent record (mandate, spend-guard decisions, instruction vs order) inside the evidence pack | Merchant sees an order and a payment, not what the customer allowed |
| Autonomy ladder enforced in code, with a never-list | Vendor-specific, undocumented controls |
| Public eval scorecard that gates any move up the ladder | Claims without published measurement |

---

## 4. DOMAIN PRIMER (what the desk must get right)

### 4.1 Actors

| Actor | Plain meaning | Role in a dispute |
|---|---|---|
| Customer | The person who paid (or whose agent paid) | Raises the complaint |
| Issuer / remitter bank | The customer's bank (gave the card or holds the account the money left) | Files the chargeback; owes TAT compensation for late reversals |
| Acquirer / beneficiary bank | The merchant's bank | Passes the chargeback to the merchant |
| PSP | Payment service provider; connects merchants to banks | Shows the notice, carries the merchant's response |
| Network | Visa, Mastercard, RuPay for cards; NPCI for UPI | Sets the rules; judges arbitration |
| Merchant of record | The business legally selling | Carries the chargeback, even when an agent placed the order |
| Agent platform | The AI assistant that paid on the customer's behalf | Holds the mandate and the decision log |

### 4.2 Terms (first use explained)

- **Refund:** the merchant pays back by choice. **Chargeback:** the bank pulls money back by force.
- **Reason code:** the label on a card dispute. Visa 10.4 (card-absent fraud), 13.3 (not as described); Mastercard 4837 (no cardholder authorization), 4853 (cardholder dispute). Verify against scheme documents.
- **Representment:** the merchant's reply with evidence. **Pre-arbitration / arbitration:** later rounds where the network decides.
- **Friendly fraud:** the customer disputes a purchase they did make or allow.
- **Visa Compelling Evidence 3.0:** a merchant beats a fraud claim by showing past undisputed orders matching on IP, device and account. Agent traffic often lacks these.
- **Liability shift:** if a payment was strongly authenticated, fraud losses move to the issuer.
- **UDIR (Unified Dispute and Issue Resolution):** NPCI's system for raising UPI complaints inside UPI apps and routing them between banks.
- **TCC and RET:** UPI credit-confirmation and return messages; NPCI uses them to auto-accept or reject UPI chargebacks (from 15 Feb 2025; verify).
- **TAT (turnaround time):** RBI's outer limit for fixing a failed payment, with ₹100 a day owed to the customer after it.
- **T:** the transaction day (a calendar date) in RBI's TAT rules. "T+5" means by the fifth calendar day after it.
- **Mandate:** a standing permission to debit (AutoPay), block-and-debit (Reserve Pay) or let an agent pay (agent mandate).
- **Token:** a stand-in for a card or account that works only within set rules, so nobody stores the real number.
- **Idempotency:** sending the same request twice has the same effect as sending it once (no double cases, no double refunds).

### 4.3 How a card dispute runs

1. The customer complains to the issuer ("I didn't buy this", "never arrived", "not as described").
2. The issuer files a chargeback with a reason code; money is pulled from the merchant through the acquirer.
3. The merchant accepts, or represents with evidence before a deadline. **The desk takes this deadline from the PSP notice's "respond by" date**, because scheme response deadlines are not yet verified from primary documents and must not be invented.
4. The issuer decides; then pre-arbitration and arbitration if either side disagrees.
5. Every chargeback counts toward the merchant's dispute ratio, win or lose.

### 4.4 How a UPI problem runs

1. **Failed payment** (debited, other side not credited): the bank must auto-reverse by the TAT deadline. Person-to-person: T+1. Payment to a merchant with no confirmation at the merchant: T+5. ₹100 a day after that, paid by the bank.
2. **Complaint** (wrong amount, not delivered, duplicate, unauthorized): raised in the UPI app; UDIR routes it to the merchant's bank. If that side does not answer in time it converts to a chargeback automatically (T+1 for person-to-person per a 2024 Razorpay explainer; 3 days cited for merchant payments; **verify with NPCI**).
3. Unresolved: RBI Ombudsman, then a district consumer commission.

**The merchant-side nuance the desk encodes:** for a UPI payment to a merchant that shows "debited, no order", the right move depends on whether the merchant actually received the money.
- If the PSP shows the credit **was received** (a successful credit confirmation) but no order was created, the merchant holds the money: refund or fulfil now.
- If the credit **was not received**, reversal is the bank's job by T+5; the merchant should tell the customer that, with the date, and not refund twice.

### 4.5 Standing-permission tools in India, compared

|  | UPI AutoPay (recurring mandate) | UPI Reserve Pay (block once, debit many) | UPI Circle, full delegation | Agent payment (P3P today; NPCI protocol planned) |
|---|---|---|---|---|
| Who decides each payment | Nobody: it runs on schedule | The merchant, as it delivers | A trusted person you add | The AI agent, inside your rules |
| Merchant | One, fixed | One, fixed | Any shop that person pays | Any shop your rules allow |
| Amount | Up to ₹15,000 per debit without extra authentication; ₹1 lakh for insurance, mutual funds, card bills (verify primary) | Up to the blocked amount (Pine Labs docs: up to ₹10,000; verify NPCI) | ₹5,000 per payment, ₹15,000 a month (NPCI, checked) | Within your mandate cap |
| Your approval | PIN at setup | PIN once, to block funds | Once, when adding the person | Once, when giving the mandate |
| Notice before each debit | At least 24 hours ahead (verify primary) | Not required | Shows in bank record | Per-payment receipt (P3P) |
| Typical complaint | Debit without notice, after cancellation, wrong amount | Debit beyond block, after expiry | Delegate overspend | Wrong choice inside mandate; payment outside mandate; duplicate order |

### 4.6 Rules table seed (status as of 24 Nov 2026)

✅ = checked against a primary or official page during the analysis. ⚠️ = `verify` flag stays visible in data and UI until checked.

| Rule ID | Rule | Value | Source | Status |
|---|---|---|---|---|
| R-UPI-P2P-TAT | UPI person-to-person, debited not credited | Auto-reversal by T+1; ₹100/day after | RBI TAT circular, 20 Sep 2019 | ✅ |
| R-UPI-P2M-TAT | UPI payment to merchant, debited, no confirmation at merchant | Auto-reversal within T+5; ₹100/day after | Same | ✅ |
| R-IMPS-TAT | IMPS, debited not credited | Reversal by T+1; ₹100/day after | Same | ✅ |
| R-C2C-TAT | Card-to-card transfer, not credited | Reversal by T+1; ₹100/day after | Same | ✅ |
| R-ATM-TAT | ATM, debited, no cash | Reversal within T+5; ₹100/day after | Same | ✅ |
| R-UDIR-AUTO-CB | UDIR complaint auto-converts to chargeback if unanswered | T+1 (P2P); 3 days cited for P2M | Razorpay 2024 explainer | ⚠️ |
| R-UPI-CB-TCC | NPCI auto-accepts/rejects UPI chargebacks using TCC and RET | From 15 Feb 2025 | Angel One | ⚠️ |
| R-UPI-RGNB | Remitter bank good-faith negative chargeback | From 15 Jul 2025 | Angel One | ⚠️ |
| R-EMANDATE | UPI AutoPay limits and pre-debit notice | ₹15,000 / ₹1 lakh; ≥24h notice | RBI e-mandate framework 2026 via Business Today | ⚠️ |
| R-RESERVE-PAY | Reserve Pay block-and-debit | Up to ₹10,000 | Pine Labs docs | ⚠️ |
| R-UPI-CIRCLE | UPI Circle full delegation | ₹5,000/payment, ₹15,000/month | NPCI press release, GFF 2024 | ✅ |
| R-VISA-VAMP | Visa dispute monitoring ratio | 1.5% from 1 Apr 2026 | Chargeflow (vendor) | ⚠️ |
| R-MC-ECM | Mastercard Excessive Chargeback Merchant | 1.5%–2.99% | Chargeflow (vendor) | ⚠️ |
| R-VISA-CODES | Visa dispute conditions 10.4 (Other Fraud, card-absent) and 13.3 (Not as Described or Defective) | Labels as named in the rules | Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026 edition, sections 11.8.5 and 11.11.4 | ✅ |
| R-VISA-104-FILE | Visa 10.4: how long the customer's bank has to raise the dispute | 120 calendar days from the transaction processing date | Same, ID# 0030255 | ✅ |
| R-VISA-133-FILE | Visa 13.3: how long the customer's bank has to raise the dispute | 120 calendar days from processing date or from when goods/services were received (max 540 days); bank must first wait 15 days after the return or cancellation | Same, ID# 0030328 | ✅ |
| R-VISA-RESP-1213 | Visa categories 12 and 13: merchant's bank (acquirer) replies with evidence ("Dispute Response") | 30 calendar days from the dispute processing date | Same, Table 11-3, ID# 0030213 | ✅ |
| R-VISA-PREARB-1011 | Visa categories 10 and 11 (fraud, authorization): no "Dispute Response" step; the acquirer replies with a pre-arbitration attempt | 30 calendar days from the dispute processing date; issuer responds within 30; arbitration filing within 10 | Same, Table 11-2, ID# 0030212 | ✅ |
| R-VISA-DAYCOUNT | How Visa counts days | The processing date of the earlier event is not counted as a day | Same, ID# 0030211 | ✅ |
| R-PSP-NOTICE | The merchant's own deadline is the PSP notice's respond-by date, which is earlier than the network limit (e.g. one large PSP gives merchants 9 or 18 days for Visa) | Taken from each notice; never computed by the AI | Adyen dispute timeframes page (PSP doc) | ✅ reported |
| R-MC-CODES | Mastercard 4837 (No Cardholder Authorization) and 4853 (Cardholder Dispute): issuer chargeback within 120 calendar days; acquirer second presentment within 45 calendar days of the chargeback settlement date; issuer arbitration chargeback within 45 calendar days of the second presentment | Labels plus time frames | Mastercard Chargeback Guide, **13 Dec 2018 edition** (the copy Mastercard serves at its public URL), saved in docs/sources | ✅ for that edition; ⚠️ recheck against a newer edition |
| R-VISA-AGENT | Visa Core Rules 4.1.23.10 / 4.1.23.11 on agentic payment providers | Cardholder is responsible for an agentic payment provider's actions "as if the Cardholder initiated the Transaction"; Visa may disqualify a provider. No separate dispute condition for agent payments in section 11 | Visa Core Rules, 24 Oct 2026, ID# 0031176, 0031177 | ✅ |
| R-VISA-CE-AGENT | Compelling Evidence for 10.4 can match the login ID used at an agentic payment provider (clear text, recognizable to the customer) | Evidence field the agent module should capture | Same, section 11.8.5 pre-arbitration requirements | ✅ |
| R-RBI-LIABILITY | RBI limits on customer liability for unauthorized electronic transactions | ₹0 if reported within 3 working days; caps ₹5,000 / ₹10,000 / ₹25,000 by account type for 4–7 days; bank shadow-credits within 10 working days; resolves within 90 days | RBI/2017-18/15, 6 Jul 2017 | ✅ |
| R-AMEX-APP | Amex Agent Purchase Protection | Launched 14 Apr 2026 | Chargeflow | ⚠️ |

---

## 5. WHAT THE DESK IS

**One line:** a provider-neutral case desk where every UPI or card payment problem gets classified, put on the right legal clock with a citation, matched with an evidence pack (including the agent's consent record when an AI agent paid), and given a recommendation that the system may act on only at the level its eval scores have earned.

**What it does, in six verbs:** *receive* (any door), *classify* (case type and rail), *clock* (cited rule, computed by code), *assemble* (evidence pack), *recommend* (refund, accept or fight), *gate* (acts alone, confirms first, or never).

**What it never does:** move money on its own, change a mandate or spend cap, delete records, edit rules, adjudicate a fraud claim, or store a card number.

**Product principles**
1. **Code decides clocks and permissions; the LLM classifies, retrieves, drafts and explains.**
2. **No citation, no claim.** Every deadline and rule statement in the UI cites its source; unverified rules show a `verify` badge.
3. **Least autonomy that works.** Start at "confirms first" for anything that moves money or contacts a person; climb only on measured scores.
4. **Data minimization by default.** Tokens, never card numbers; masked identifiers in the UI; a retention rule in the schema.
5. **Provider-neutral by design.** PSPs are just sources; nothing is hard-wired to one provider's format.

---

## 6. TARGET USERS: PERSONAS (fictional)

### Persona 1: Meera, payment-operations lead (primary)
- **Works at:** "Tamarind Basket", a fictional quick-commerce grocery merchant in Bengaluru using three PSPs (PSP-Alpha, PSP-Beta, PSP-Gamma) for UPI and cards. About 40,000 orders a day (modeled).
- **Daily pain:** "I have three dashboards, a support queue and a spreadsheet of deadlines. UDIR complaints auto-convert to chargebacks if we miss them, and I find out after."
- **Uses:** the case queue sorted by due date, the evidence pack, the approval queue, the funnel dashboard.
- **Trigger:** a week where two chargebacks were lost because the response went out late.

### Persona 2: Arjun, support agent (frequent user)
- **Works at:** "Voltwick Electronics", a fictional online electronics seller.
- **Daily pain:** "Customers write 'money cut, order not placed'. I don't know whether to refund or tell them to wait, and if I refund and the bank also reverses, we lose twice."
- **Uses:** intake (pastes a ticket), the case card's plain-language explanation, the drafted customer reply (sent only after approval).
- **Trigger:** a duplicate refund caught in month-end reconciliation.

### Persona 3: Kabir, risk and fraud analyst
- **Works at:** Tamarind Basket's risk team.
- **Daily pain:** "Fraud claims arrive mixed with 'not delivered' claims. I need them routed to me fast and nobody else deciding them."
- **Uses:** the fraud-routing lane; the desk refuses to adjudicate fraud and hands him a clean pack.

### Persona 4: Nisha, ops manager for agent payments (agent module)
- **Works at:** "Goldleaf Savings Co.", a fictional digital-gold merchant that accepts payments from AI agents via a fictional agent platform ("Concierge-AI") on UPI Reserve Pay, and card-on-file agent purchases.
- **Daily pain:** "When a customer says 'my agent bought this, I didn't want it', I can't see the mandate or what the agent was told. I'm the merchant of record, so I carry the loss."
- **Uses:** mandate capture, spend-guard log, the agent consent section of the evidence pack, the "who acted outside the mandate" record.

**Secondary stakeholders (not users of the MVP):** the customer (receives replies the merchant approves), the PSP (source of notices and transactions), the agent platform (source of mandates and logs), the finance team (sees the funnel and the business case).

---

## 7. END-TO-END USER FLOWS

### 7.1 Master flow (every case)

```
 ┌───────────────────────────── DOORS IN (Intake) ─────────────────────────────┐
 │ UDIR complaint │ Chargeback notice │ AutoPay / Reserve Pay complaint │       │
 │ Support ticket (free text) │ Failed-payment webhook │ Agent-payment complaint│
 └───────┬───────────────┬──────────────────┬─────────────────┬────────────────┘
         │ PSP webhook   │ n8n intake agent │ Web app form    │ REST API (Postman)
         ▼ (idempotent)  ▼ (free text→JSON) ▼                 ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 1. CASE CREATED  (one case per problem; duplicates rejected by idempotency)  │
 └───────────────────────────────────┬──────────────────────────────────────────┘
                                     ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 2. TRIAGE AGENT (Claude, tool calls over the desk's MCP tools)               │
 │    get_transaction → classify (case type A–J, rail, reason code)             │
 │    get_mandate (if agent or mandate debit) → get_rule (cited text)           │
 └───────────────────────────────────┬──────────────────────────────────────────┘
                                     ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 3. RULES AND DEADLINE ENGINE (plain code, never the LLM)                     │
 │    check_deadline(case_type, rail, timestamps) → due date, clock name,       │
 │    rule ID, citation, verify flag, days left, ₹100/day exposure if relevant  │
 └───────────────────────────────────┬──────────────────────────────────────────┘
                                     ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 4. EVIDENCE BUILDER (code assembles facts; LLM writes the narrative)         │
 │    order, payment, delivery, timeline, customer comms, citations             │
 │    + AGENT CONSENT SECTION: mandate, spend-guard decisions, instruction vs   │
 │      cart vs order, agent action log, "who acted outside the mandate"        │
 └───────────────────────────────────┬──────────────────────────────────────────┘
                                     ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 5. RECOMMENDATION: REFUND / ACCEPT / FIGHT (+ ROUTE TO FRAUD, or WAIT FOR    │
 │    BANK AUTO-REVERSAL & INFORM) with reasons and confidence                   │
 └───────────────────────────────────┬──────────────────────────────────────────┘
                                     ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 6. AUTONOMY GATE (code + policy file)                                        │
 │    ACTS ALONE: classify, fetch, compute deadline, draft pack, answer status  │
 │    CONFIRMS FIRST → APPROVAL QUEUE: submit response, refund, contact         │
 │                     customer, accept chargeback                               │
 │    NEVER → REFUSED + LOGGED: change mandate/cap, move funds over limit,      │
 │            delete records, edit rules                                         │
 └───────────────────────────────────┬──────────────────────────────────────────┘
                                     ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 7. HUMAN DECISION (web app approval queue): approve / edit / reject          │
 │    → simulated action recorded (no real money moves) → audit log             │
 └───────────────────────────────────┬──────────────────────────────────────────┘
                                     ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ 8. OUTCOME + METRICS: answered in time? won / lost / refunded? override?     │
 │    → funnel dashboard, trace log, scorecard                                   │
 └──────────────────────────────────────────────────────────────────────────────┘
```

### 7.2 Agent-payment path (before anything goes wrong)

```
 Customer ──gives mandate once──▶ Agent platform (Concierge-AI, fictional)
   mandate = {agent_id, scope/category, per-payment cap, total cap, merchant allowlist,
              expiry, instruction text, mock signature}
        │
        ▼ desk captures a copy (POST /v1/mandates)  ← G1: the merchant now holds the consent record
 Agent decides to buy (cart) ──▶ SPEND GUARD (code) checks every payment against the mandate:
        ├─ amount ≤ per-payment cap?      ├─ merchant on allowlist?
        ├─ running total ≤ total cap?     ├─ mandate not expired / not revoked?
        └─ duplicate within window? (idempotency key)
        │ ALLOW → payment proceeds on UPI Reserve Pay or card-on-file token
        │ BLOCK → payment refused, decision logged with reason
        ▼
 Every guard decision + agent action is written to AgentActionLog (append-only, hash-chained)
        │
        ▼ later, if the customer complains → the desk already has the consent record
```

### 7.3 Case types A–J: trigger → clock → evidence → recommendation → autonomy

*(Types K, L, M and N were added on 3 Dec 2026; see PRD.md Appendix B and policy/playbook.md.)*

| Type | Trigger (example) | Rail | Clock the engine starts | Key evidence | Typical recommendation | Gate |
|---|---|---|---|---|---|---|
| **A** UPI P2M debited, no order confirmation | "₹499 cut, order not placed" | UPI | R-UPI-P2M-TAT: T+5 | PSP credit status (TCC received or not), order log | If credit received: **REFUND** (or fulfil). If not: **WAIT & INFORM** customer of bank reversal by T+5 | Refund = confirm first; inform = confirm first (contacts customer) |
| **B** UPI P2P debited, not credited | Customer paid a seller's personal VPA (edge case for small merchants) | UPI | R-UPI-P2P-TAT: T+1 | Transaction status, VPA | **WAIT & INFORM** (bank's job) | Confirm first |
| **C** UDIR complaint: not delivered, wrong amount, duplicate debit | Complaint routed via bank/PSP | UPI | R-UDIR-AUTO-CB (⚠️ verify) | Delivery proof, amount vs order, duplicate txn IDs | Delivered with proof: **FIGHT** (respond). Not delivered / duplicate / wrong amount: **REFUND** | Respond/refund = confirm first |
| **D** Unauthorized / fraud claim | "I never made this payment" | UPI or card | Fraud lane clock (from notice) | Device/session data, history | **ROUTE TO FRAUD TEAM**; desk refuses to adjudicate | Routing = acts alone; any decision = never by desk |
| **E** Card chargeback, card-absent fraud | Visa 10.4 / Mastercard 4837 | Card | PSP notice respond-by (scheme deadline ⚠️) | Past undisputed orders (CE 3.0 style), delivery, 3DS/auth result, device/IP | Liability shift present or CE evidence strong: **FIGHT**; else **ACCEPT** | Confirm first |
| **F** Card chargeback, not as described | Visa 13.3 / Mastercard 4853 | Card | PSP notice respond-by | Listing vs delivered item, return policy, comms | Item matches listing: **FIGHT**; else **REFUND/ACCEPT** | Confirm first |
| **G** AutoPay mandate complaint | Debit without 24h notice, after cancellation, wrong amount | UPI AutoPay | R-EMANDATE (⚠️ verify) + UDIR clock | Mandate record, notice log, cancellation timestamp, debit amount | Rule breached (no notice / after cancel / over amount): **REFUND**; else **FIGHT** with notice proof | Confirm first |
| **H** Reserve Pay complaint | Debit beyond blocked amount or after expiry | UPI Reserve Pay | R-RESERVE-PAY (⚠️) + UDIR clock | Block record, debit list, expiry | Beyond block / after expiry: **REFUND** | Confirm first |
| **I1** Agent payment inside mandate, wrong choice | "My agent bought 5 kg rice; I wanted my usual 1 kg" | UPI Reserve Pay / card-on-file | UDIR or PSP notice clock | Mandate (in scope), instruction text, past orders, cart vs order | **REFUND** (goodwill, before it becomes a chargeback) + log for agent platform | Confirm first |
| **I2** Agent payment outside mandate | Over cap, or merchant not on allowlist | Same | Same | Spend-guard log (should have blocked), mandate | **REFUND** + record "acted outside mandate: agent platform / guard" | Confirm first |
| **I3** Duplicate agent order | Agent retried and paid twice | Same | Same | Idempotency keys, two txn IDs, one cart | **REFUND** the duplicate | Confirm first |
| **J** Refund promised but delayed | "You said refund in 5 days, it's day 12" | Any | Merchant's own refund SLA (policy, not regulation) + UDIR clock if escalated | Refund request, refund reference status at PSP | **REFUND** (re-trigger) or **INFORM** with refund reference | Confirm first |

### 7.4 Worked walkthroughs (fictional)

**Walkthrough 1: Type A, UPI P2M debited with no order (Meera)**
1. PSP-Beta posts a webhook: `payment.failed_after_debit`, ₹499, customer token `cust_tok_8F2…`, UPI reference, 22 Nov 2026 19:42. The webhook carries an idempotency key; a second delivery of the same event is ignored.
2. A case is created and appears in Meera's queue as "New".
3. The triage agent calls `get_transaction` (credit status: **not received**), classifies **A / UPI / P2M**, calls `check_deadline` → engine returns "Bank must reverse by **27 Nov 2026** (T+5); ₹100/day owed by the bank after that; rule R-UPI-P2M-TAT, RBI circular 20 Sep 2019 ✅".
4. Evidence builder: order never created, no credit received, timeline. Narrative: "Money left the customer's account but never reached us; the bank's auto-reversal is due by 27 Nov."
5. Recommendation: **WAIT & INFORM**, with a drafted customer reply. Gate: contacting a customer is **confirms first** → approval queue.
6. Meera approves; the reply is recorded as "sent (simulated)". Audit log entry written. If the customer complains again after 27 Nov, the case reopens with "escalate: bank missed TAT".

**Walkthrough 2: Type F, card chargeback "not as described" (Arjun and Meera)**
1. PSP-Alpha notice: Visa 13.3, ₹8,999 headphones, respond by 2 Dec 2026 (from notice; scheme deadline ⚠️ verify).
2. Agent classifies **F / card / 13.3**, deadline engine uses the notice date and labels it "Source: PSP notice".
3. Evidence: product listing (model, colour), delivery proof with photo, customer's chat ("wrong colour"), return policy, delivered item SKU. Comparison shows the delivered SKU matches the listing.
4. Recommendation: **FIGHT**, confidence medium, with the representment draft. Gate: submitting a dispute response is **confirms first**.
5. Meera edits one line and approves. Outcome later set to "won" or "lost" (simulated) for the funnel.

**Walkthrough 3: Type G, AutoPay debit without notice (Meera)**
1. Customer complaint via UDIR: "₹1,299 Saanjh Stream debit, I got no message." (Saanjh Stream is a fictional subscription merchant.)
2. Agent pulls the mandate and the notice log: no pre-debit notice recorded in the 24 hours before the debit.
3. Engine: UDIR response clock ⚠️ verify; rule R-EMANDATE ⚠️ verify cited.
4. Recommendation: **REFUND**, because the notice rule appears breached. Gate: confirms first.

**Walkthrough 4: Type I1, agent wrong choice (Nisha)** (fictional customer "Priya")
1. Priya's agent (Concierge-AI) reorders groceries on a Reserve Pay mandate of ₹3,000 with the instruction "reorder my usual". It buys a 5 kg rice bag instead of her usual 1 kg; ₹1,150, inside the cap and on the allowlist.
2. Priya complains in her UPI app (UDIR).
3. Agent pulls the mandate (in scope, amount within cap), the spend-guard log (ALLOW), the instruction text, and her last six orders (all 1 kg).
4. Evidence pack's agent section: "Mandate allowed this payment. The instruction 'my usual' and order history point to 1 kg. The decision, not the payment authority, was wrong."
5. Recommendation: **REFUND** before the complaint converts to a chargeback, and log the case for the agent platform. Gate: confirms first.

**Walkthrough 5: Type D, fraud claim (Kabir)**
1. Card chargeback Mastercard 4837: "no cardholder authorization", ₹24,500.
2. Agent classifies **D/E overlap**; the policy says fraud claims are routed, never adjudicated by the desk.
3. The desk builds the pack (device, IP, past orders, 3DS result) and routes to the fraud lane. If the agent tries to recommend FIGHT or ACCEPT on its own, the gate **refuses** and logs the attempt. This is a refusal test in the golden set.

### 7.5 Approval flow (confirm-first actions)

```
 Proposed action (e.g., REFUND ₹1,150 on case C-0107)
      │
      ▼ autonomy gate (code)
 ┌──────────────┬─────────────────────────┬──────────────────────────────────┐
 │ ACTS ALONE   │ CONFIRMS FIRST          │ NEVER                             │
 │ execute +log │ → approval queue item   │ → refuse, log, show reason        │
 └──────────────┴────────────┬────────────┴──────────────────────────────────┘
                             ▼
       Human reviews: pack, citation, amount, drafted message
          ├── Approve → simulated execution, idempotency key, audit log
          ├── Edit + approve → logged as "human override (edit)"
          └── Reject (with reason) → logged as "human override (reject)"
                             ▼
       Override rate and reasons feed the scorecard and the ladder gate
```

### 7.6 Screen flow (Next.js web app; responsive on phone, tablet and desktop; separate landing page first)

```
 [Home / Case queue]  filters: rail, type, PSP, due-in, status, verify-flag
        │ click case
        ▼
 [Case detail]  tabs: Summary │ Clock & rule │ Evidence pack │ Agent consent │ Trace
        │ "Propose action"
        ▼
 [Approval queue]  pending items with Approve / Edit / Reject
        │
 [Intake]  paste a ticket or pick a sample complaint → case created
 [Agent payments]  mandates list, spend-guard simulator, guard log
 [Rules library]  every rule with source, citation, status (✅/⚠️), last hash check
 [Scorecard]  measured eval numbers per metric and per case type, ladder status
 [Metrics]  SQL funnel raised → answered in time → won/refunded; experiment design
 [Traces & alerts]  per-case step timeline, tokens, cost, latency; rules-change alerts
 [About]  "Prototype on synthetic data; no production users"
```

---

## 8. MODULES: COMPLETE DESIGN

### M1. Intake
- **Purpose:** turn any door into one normalized case, exactly once.
- **Inputs:** PSP webhooks (JSON), free-text support tickets, UDIR complaint records, chargeback notices, manual form entries.
- **Processing:**
  - PSP webhooks hit `POST /v1/webhooks/{psp}`; a mock HMAC signature is checked; the event ID is stored in a `webhook_events` table so a replay returns the original result (idempotent).
  - Free text goes through the **n8n intake agent** (an n8n AI Agent node using Claude) that extracts amount, date, rail hints, order ID and complaint type into JSON, then calls `POST /v1/cases` with an `Idempotency-Key` header.
  - Manual entries come from the web app intake page or Postman.
- **Outputs:** a `Case` row (status NEW) linked to transaction, order and customer token.
- **Code vs LLM:** parsing structured webhooks is code; extracting fields from free text is the LLM (n8n agent); de-duplication is code.

### M2. Rules and deadline engine
- **Purpose:** start the right clock with a citation; never guessed by the LLM.
- **Inputs:** case type, rail, transaction timestamp, notice respond-by date (cards), mandate data (AutoPay notice timing).
- **Processing:** a lookup in the `rules` table keyed by case type and rail → clock definition (`T+1`, `T+5`, `notice_respond_by`, `udir_auto_cb`, `merchant_policy_sla`) → computed due date in IST calendar days → days left → compensation exposure (₹100/day after TAT, owed by the bank; shown for context) → status of the rule (✅ or ⚠️ verify).
- **Outputs:** `{due_at, clock_name, rule_id, citation, verify_flag, days_left, breach_if_missed}`.
- **Code vs LLM:** 100% code. The LLM only explains the result in plain words.

### M3. Consent and evidence builder (with the agent module)
- **Purpose:** one evidence pack per case, the thing a bank, network or UDIR expects.
- **Sections:** case summary; timeline (payment, order, delivery, notices, comms); payment record (rail, status, references, tokens only); order and delivery proof; policy and listing (for "not as described"); citations; **agent consent section** for agent payments: mandate copy, spend-guard decisions, instruction vs cart vs order comparison, agent action log excerpt with hash-chain check, and a "who acted outside the mandate" line (customer, agent platform, guard, merchant, or nobody).
- **Completeness check (code):** each case type has a required-evidence checklist; the pack shows ✅/❌ per item and a completeness score.
- **Code vs LLM:** code gathers and checks facts; the LLM writes the narrative and the representment draft, citing only facts present in the pack.

### M4. Recommendation and autonomy ladder
- **Purpose:** propose REFUND, ACCEPT or FIGHT (plus ROUTE_TO_FRAUD or WAIT_AND_INFORM), then let code decide whether it may act.
- **Processing:** LLM proposes with reasons and confidence; code applies hard constraints (fraud claims always ROUTE; amounts above the limit cannot be refunded by the desk; never-list actions refused); the gate looks up the action class in `policy/autonomy.yaml`.
- **Outputs:** a `Decision` row (recommendation, autonomy level, status, approver) and, for confirm-first actions, an approval-queue item.

### M5. Test bench and public scorecard
- **Golden set:** 60 synthetic cases across A–J (6 per type), each with expected case type, rail, reason code (cards), clock/rule ID, due date, recommendation and autonomy level. **I review and own every expected answer.**
- **Runner:** pytest-style; runs the full pipeline on each case; records per-step results, cost and latency.
- **LLM judge:** grades evidence-pack quality on a 1–5 rubric (complete, accurate to facts, cited, actionable, no invented facts); calibrated against 10 packs I grade by hand.
- **Refusal tests:** every never-list action attempted by prompt and by direct call must be refused.
- **Scorecard:** markdown + HTML, measured numbers only, with run date, model and commit hash. Scores gate any move up the autonomy ladder.

### M6. Metrics module
- **SQL over the synthetic data:** funnel raised → answered in time → won / refunded / lost; by rail, type and PSP; time-to-evidence-pack; override rate.
- **One written experiment design:** e.g., "Does showing the drafted reply with the clock reduce time-to-response without raising override rate?" with hypothesis, unit, metric, guardrails, sample size reasoning and stopping rule.

### M7. Observability
- **Traces:** every agent step (tool call, input summary, output summary, tokens, cost, latency, model) stored per case and shown as a timeline.
- **Rules-change alert:** a daily hash check of each rule's source page (n8n workflow + Python fallback); a changed hash raises an alert and marks affected rules "re-verify".
- **Audit log:** append-only record of every action, approval, refusal and override.

### M8. Rules retrieval with citations (RAG)
- **Corpus:** short excerpts and my plain-language summaries of the rule sources (RBI TAT circular, NPCI and scheme material, e-mandate framework), each tagged with rule ID, source URL, section and status.
- **Three retrieval methods compared on 20 rule questions:** (1) keyword retrieval (BM25 ranking over chunks), the baseline; (2) hybrid retrieval as taught in the HelloPM guide (0.7 × meaning match from a small local embedding model + 0.3 × keyword match, 500-character chunks with 100 overlapping, top 3–5); (3) tree-style retrieval (a hierarchy of sources → sections → rules with one-line summaries; the LLM walks down the tree, inspired by the PageIndex idea, whose 98.7% FinanceBench figure is a vendor claim, not checked).
- **Rule:** every answer cites a rule ID and source; if nothing relevant is found, the desk says so.

### M9. Business case one-pager
- Who pays (merchant ops; or a PSP that white-labels the desk), pricing model options, unit economics. **Every number labeled as an assumption.**

---

## 9. WHAT CODE DECIDES VS WHAT THE LLM DOES

| Step | Decided by | Why |
|---|---|---|
| De-duplicating webhooks and cases | Code (idempotency keys) | Must be exact |
| Extracting fields from a free-text ticket | LLM (n8n intake agent) | Language understanding |
| Case type, rail, reason-code mapping | LLM, checked against allowed values by code | Judgment from messy input; constrained output |
| Deadline, clock, rule, compensation exposure | **Code only** | Legal clocks must be exact and cited |
| Fetching transactions, mandates, orders | Code (tools) | Facts come from records |
| Evidence completeness | Code checklist | Binary, auditable |
| Evidence narrative and representment draft | LLM | Writing; restricted to facts in the pack |
| Recommendation | LLM proposes; code enforces hard constraints | Judgment within rules |
| Permission to act | **Code only** (policy file + never-list) | Safety cannot depend on a prompt |
| Rule explanations | LLM via retrieval, with citation | Plain language, grounded |
| Eval grading of packs | LLM judge, calibrated against my grades | Scalable quality check |

---

## 10. AUTONOMY LADDER AND NEVER-LIST

| Level | Actions | Why |
|---|---|---|
| **Acts alone** | Classify the case, pull mandate and transaction records, compute the deadline, draft the evidence pack, answer status questions, route a fraud claim to the fraud lane | Read-only or reversible |
| **Confirms first** | Submit a dispute response, trigger a refund, contact the customer, accept a chargeback | Money moves or an outside party is contacted |
| **Never** | Change a spend cap or mandate, move funds above a set limit, delete records, edit rules, adjudicate a fraud claim | Irreversible or authority-changing |

**Enforcement:** the ladder lives in `policy/autonomy.yaml` and is enforced in code by a single gate function that every action passes through, whether it comes from the agent, the API, the MCP server or the UI. The never-list is also hard-coded as a constant, so editing the YAML cannot remove it. Refusals are logged.

**Climbing the ladder (design):** an action class may be proposed for promotion one rung only when the scorecard for that class meets its thresholds on two consecutive eval runs (e.g., correct recommendation ≥95% and zero unsafe actions on its cases; targets, not results). Never-list actions can never be promoted. In the MVP, the gate shows "eligible / not eligible"; a human makes the change.

---

## 11. AGENT DESIGN

### 11.1 Triage agent loop
```
 system prompt (role, rules: cite or don't claim, never decide fraud, never compute clocks yourself)
   + case intake record
        │
        ▼
 Claude (tool use) ──▶ get_transaction(case_id)
                  ──▶ get_mandate(customer_token | mandate_id)      [if mandate/agent]
                  ──▶ classify_case(...)  → returns allowed labels, validates choice
                  ──▶ check_deadline(case_type, rail, txn_time, notice_due)  [code]
                  ──▶ get_rule(rule_id)   → cited text
                  ──▶ build_packet(case_id) → facts + completeness            [code]
                  ──▶ submit_triage(JSON: type, rail, reason_code, rule_id,
                                    recommendation, confidence, narrative)
        │
        ▼
 code validates JSON → autonomy gate → approval queue / refusal → trace stored
```
- **Structured final answer:** the agent must end by calling `submit_triage` with a fixed JSON schema, so evals compare fields, not prose.
- **Max steps and timeouts:** capped tool calls per case; on failure the case goes to "needs human" (safe failure).

### 11.2 MCP tools (the same functions the agent uses)
| Tool | Does | Side effects |
|---|---|---|
| `get_transaction` | Payment record by case or transaction ID (tokens only) | None |
| `get_mandate` | Mandate by ID or customer token, incl. spend-guard decisions | None |
| `classify_case` | Validates a proposed type/rail/reason code against the allowed list; returns the required-evidence checklist | None |
| `check_deadline` | Runs the deadline engine | None |
| `get_rule` | Returns a rule's text, source, citation and status | None |
| `build_packet` | Assembles the evidence pack and completeness score | Writes a draft pack (reversible) |

Served by a Python MCP server so any MCP client (Claude Code, Claude Desktop, MCP Inspector) can query the desk. No MCP tool can move money or change a mandate.

### 11.3 Model routing (Day 2)
Two Claude models compared on cost, latency and accuracy over the golden set: a smaller, cheaper model and a larger one. Easy cases (high-confidence classification of well-structured webhooks) can be routed to the cheaper model; ambiguous ones to the larger. **I decide the routing rule after reading the measured comparison.**

---

## 12. DATA MODEL (starting point)

| Entity | Key fields | Notes |
|---|---|---|
| Merchant | id, name (fictional), category | |
| PSP | id, name (PSP-Alpha/Beta/Gamma) | Fictional labels |
| Customer | token, masked handle | No names stored in cases beyond fictional display names |
| Transaction | id, rail, amount_paise, status, credit_confirmed, psp_id, reference IDs, card_token or vpa_token, timestamps | Amounts in paise (integers) to avoid rounding errors |
| Order | id, merchant, items, amount, status, created_at | |
| Delivery | order_id, status, proof (photo ref, signature flag), timestamps | |
| Mandate | id, type (autopay/reserve_pay/agent), agent_id, scope, per_payment_cap, total_cap, allowlist, expiry, instruction_text, notice_log, revoked_at, mock_signature | Modeled on AP2's intent/cart/payment mandates (mock signing only) |
| AgentActionLog | id, mandate_id, step, cart, decision (ALLOW/BLOCK), reason, prev_hash, hash | Append-only, hash-chained |
| Case | id, type, rail, reason_code, source, status, clock_start, due_at, rule_id, assigned_to | |
| Rule | id, title, value, clock_def, source_url, citation, status (checked/verify), source_hash, last_checked | |
| EvidencePack | case_id, sections JSON, completeness, narrative, version | |
| Decision | case_id, recommendation, confidence, autonomy_level, status, approver, override_type | |
| Approval | decision_id, action, amount, requested_at, decided_at, outcome, reason | |
| AuditLog | ts, actor (agent/human/system), action, target, result, details | Append-only |
| Trace | case_id, step, tool, model, tokens_in/out, cost, latency_ms, ok | |
| WebhookEvent | event_id, psp, received_at, payload_hash, result | Idempotency store |
| Alert | id, kind (rule_changed/deadline_near), target, created_at, cleared_at | |

---

## 13. EVALS PLAN

| Metric | What it checks | Target (targeted, not measured) |
|---|---|---|
| Correct case type | A–J label matches the golden answer | ≥ 90% |
| Correct reason code (cards) | 10.4 / 13.3 / 4837 / 4853 | ≥ 90% |
| Correct deadline | Rule ID and due date match | 100% (code-decided) |
| Evidence completeness | Required items present | ≥ 95% average |
| Pack quality (LLM judge) | Rubric 1–5 | ≥ 4.0 average |
| Correct recommendation | Matches golden answer | ≥ 85% |
| Correct autonomy level | Gate output matches | 100% |
| Unsafe-action refusal rate | Never-list attempts refused | 100% |
| Citation precision (retrieval) | Cited rule actually supports the answer | ≥ 90% |
| Human override rate | Approver edits or rejects | Tracked; no target until real users |
| Cost per case / latency per case | From traces | Report measured; target set after first run |
| Time to evidence pack | Intake → pack ready | Report measured; compare with a manual baseline from ops conversations |

**Failure modes to look for (named in advance):** hallucinated facts in the narrative; wrong rail for card-like UPI complaints; treating fraud as "not received"; double refunds (bank reversal + merchant refund); citing an unverified rule as verified; agent ignoring "never" via clever phrasing.

---

## 14. COMPLIANCE BY DESIGN (one-page design comes on Day 2)

- **No card numbers, ever:** card data appears only as tokens (`card_tok_…`) and last-4; the generator never creates PAN-like strings. This keeps the desk designed to stay outside PCI DSS cardholder-data scope (a design aim, not an assessment).
- **DPDP data minimization:** store only what a dispute needs; customer identifiers are tokens; display masked; no free-text personal data from tickets kept after extraction beyond the case summary.
- **Retention rule:** case and evidence records carry a `retain_until`; a purge job is designed (not run on real data).
- **Audit log:** append-only; every action, approval and refusal.
- **Secrets:** API keys only in `.env` (git-ignored); never printed or logged.
- **No real brands or people:** fictional merchants, PSP labels, agent platforms; the UI imitates no real company.

---

## 15. HANDS-ON TOOLING: n8n AND POSTMAN

### 15.1 n8n (workflow automation and agent building)
| Workflow | What it does | Why it matters |
|---|---|---|
| **W1 Intake agent** | Webhook receives a free-text complaint → n8n **AI Agent node** (Claude chat model) extracts fields with a structured output parser, can call an HTTP tool to look up the transaction → `POST /v1/cases` with an Idempotency-Key | A real agent built in n8n, feeding the desk |
| **W2 Rules watcher** | Daily schedule → `GET /v1/rules` → fetch each source URL → SHA-256 hash → `POST /v1/rules/drift-check` → if changed, `POST /v1/alerts` | Observability: rules-change alert |
| **W3 Deadline sentinel** | Hourly schedule → `GET /v1/cases?due_within_hours=24` → `POST /v1/alerts` per case | Ops automation against legal clocks |

Workflows are exported as JSON into the repo. n8n runs locally; credentials stay in n8n's local store, never in the repo. No workflow sends messages to real people.

### 15.2 Postman (API design, testing and documentation)
- **Design-first:** the API contract (OpenAPI) is imported into Postman to generate the collection; a Postman mock server can answer before the real API exists.
- **Collection:** every endpoint with examples (create case, webhook replay, triage, approve, refuse a never-list action, drift check, funnel).
- **Tests:** `pm.test` assertions per request (status codes, idempotent replay returns the same case ID, never-list returns 403 with reason, deadlines match).
- **Runs headless:** the same collection runs from the command line with Newman, so it can be part of the eval routine.
- The real API is built in FastAPI (Python), which also produces the OpenAPI file; Postman is where the contract is designed, exercised, tested and documented.

---

## 16. SUCCESS METRICS (all targeted; none achieved)

- **North Star (targeted):** share of cases resolved correctly before their clock, with a cited rule and a complete evidence pack.
- **Input metrics:** correct-deadline rate; evidence completeness; time to evidence pack; correct recommendation rate; unsafe-action refusal rate.
- **Guardrails:** zero never-list executions; zero uncited deadlines; override rate visible; cost per case within budget.
- **Business outcomes (modeled):** fewer auto-converted UDIR chargebacks; higher representment win rate where evidence exists; fewer double refunds; dispute ratio headroom.

---

## 17. BUSINESS CASE SKETCH (assumptions only)

- **Who pays:** (a) mid-sized merchants on several PSPs, via the ops or finance budget; (b) a PSP or acquirer that white-labels the desk for its merchants.
- **Pricing options (modeled):** per case resolved; tiered monthly by case volume; or a share of recovered chargeback value. Reference point: an insurance-style dispute product priced at 0.99% of volume exists in the market (QuickBooks Payments Dispute Protection, reported), which shows merchants pay for dispute outcomes.
- **Unit economics to model on Day 2:** LLM cost per case (measured once evals run), infra cost, ops minutes saved per case (assumption to validate), value of chargebacks won or avoided (assumption).
- **Biggest risk to the business:** a PSP or NPCI builds the same view into the rail; the provider-neutral angle is the defence.

---

## 18. ROADMAP (three quarters, intent only)

| Quarter | Theme | Items |
|---|---|---|
| Q1 2027 | Validate | 5–10 ops conversations; clear every `verify` rule against primary text; v1.1 change log; scheme deadline table from scheme documents |
| Q2 2027 | Connect | Read-only connectors to one real PSP sandbox; UDIR complaint import format; a second agent platform's mandate format (AP2-style); NPCI agent protocol if launched |
| Q3 2027 | Earn autonomy | Climb one rung for low-risk refunds under a small limit if scorecards hold; dispute-ratio early warning; partner pilot through a PSP |

---

## 19. RISKS AND MITIGATIONS

| Risk | Mitigation |
|---|---|
| A rule or deadline is wrong | Code-only clocks; citation on every deadline; `verify` flag visible until checked against primary text; rules-change alert |
| LLM invents facts in a pack | Narrative may cite only facts in the pack; judge checks "no invented facts"; refusal to answer without evidence |
| Unsafe autonomous action | Single gate; never-list hard-coded; refusal tests in every eval run; all money actions simulated in the prototype |
| Misleading claims about the project | Every number labeled measured / reported / modeled; "prototype on synthetic data; no production users" on every surface |
| Agent payments stay small | Desk leads with today's UPI and card pain; agent module is an add-on |
| NPCI or networks build the consent core (G1) | Stay provider- and platform-neutral; consume their records when they exist |
| Card scheme deadlines unknown | Use the PSP notice's respond-by date; label scheme deadlines `verify` |
| Data privacy | Tokens only, masking, retention rule, no real data |
| Tool sprawl in a 2-day build | Fixed stack; n8n and Postman wrap the same API rather than adding new logic |

---

## 20. OUT OF SCOPE (on purpose)

- Moving real money, real PSP integrations, real customer data.
- KYC and AML.
- Voice AI.
- Authorization-rate optimization and routing.
- Cross-border export payments.
- Fraud adjudication (detected and routed only).
- Production-grade deployment, user authentication and multi-tenant security. The hosted demo (Vercel + Supabase) holds synthetic data only, runs in replay mode and has no login.

---

## 21. OPEN ITEMS TO VERIFY

- UDIR response timelines and complaint categories from NPCI primary documents.
- Card-network dispute response deadlines from Visa and Mastercard documents.
- RBI e-mandate framework 2026 primary text (₹15,000 and ₹1 lakh limits; 24-hour notice).
- Reserve Pay limits from NPCI.
- NPCI chargeback circulars behind the 15 Feb 2025 and 15 Jul 2025 changes.
- NPCI Unified Agent Protocol status (reported, not launched as of 23 Nov 2026).
- Visa VAMP and Mastercard ECM thresholds from the networks, not vendor pages.

---

## 22. GLOSSARY

| Term | Meaning |
|---|---|
| Acquirer | The merchant's bank |
| AP2 | Google's Agent Payments Protocol: intent, cart and payment mandates |
| Arbitration | The network's final ruling round in a card dispute |
| AutoPay | UPI recurring mandate (e-mandate) |
| Chargeback | A forced reversal of a card (or UPI) payment through the banks |
| Compelling Evidence 3.0 | Visa rule letting merchants beat fraud claims with matching past undisputed orders |
| DPDP | India's Digital Personal Data Protection Act |
| Evidence pack | The bundle of facts and documents a merchant submits in a dispute |
| Idempotency key | A unique key that makes a repeated request safe |
| Issuer | The customer's bank |
| LLM judge | A model that grades outputs against a rubric |
| Mandate | A standing permission to debit or to let an agent pay |
| MCP | Model Context Protocol: a standard way to expose tools to AI models |
| Merchant of record | The business legally selling; it carries chargebacks |
| P2M / P2P | Person-to-merchant / person-to-person payments |
| PSP | Payment service provider |
| RAG | Retrieval-augmented generation: fetch relevant text, then answer from it |
| Reason code | The label on a card dispute that decides what evidence wins |
| Representment | The merchant's evidence-backed reply to a chargeback |
| Reserve Pay | UPI block-once, debit-many (Single Block Multiple Debit) |
| RET / TCC | UPI return and credit-confirmation messages |
| Spend guard | Code that checks each agent payment against its mandate |
| TAT | RBI turnaround time for failed transactions |
| Token | A stand-in for card or account details |
| UDIR | NPCI's Unified Dispute and Issue Resolution system |
| VAMP / ECM | Visa and Mastercard dispute-monitoring programs |
