# Competitor analysis: who else solves payment disputes, and where this desk is different

> Researched 30 Nov 2026. Prototype on synthetic data; no production users.
> **How to read the labels:** *reported* = a figure from a vendor, a review site or the press, not checked by me. *Judgment* = my own placement or rating. Vendors' win-rate claims are marketing: none I found was independently audited. Sources are listed at the end.

---

## 1. The bottom line (in plain words)

- **The card-dispute market is crowded and mature.** About 20 companies help merchants fight card chargebacks: AI tools, fraud platforms with guarantees, and Visa and Mastercard's own alert services. It is roughly a **US$2–2.7 billion software market in 2025, growing about 13–16% a year** (reported, research-firm estimates that vary widely).
- **Almost all of them are card-only.** In my research, none of the global dispute tools mentions UPI or India.
- **In India, disputes are handled by each payment provider (PSP) for its own merchants.** Razorpay, Cashfree, PayU and Adyen each have a disputes screen, and since 2026 each has an AI agent that helps with disputes. But each one sees only its own payments. A merchant using two or three PSPs works in two or three dashboards.
- **AI-agent payments create proof that nobody turns into dispute evidence for the merchant.** Pine Labs' Grantex keeps a tamper-proof record of what an agent was allowed to do, but only for its own P3P payments, and it describes no dispute process. Google's AP2 defines signed "mandates" (the customer's instructions and limits), but it is a specification, not a product. Chargebacks911 sells insurance against agent chargebacks instead of building the proof.
- **So the desk is not a better chargeback fighter than Chargeflow or Justt. It doesn't try to be.** Its difference is the **combination**: one case file for UPI complaints, card chargebacks, AutoPay and Reserve Pay complaints and failed payments, from **any** PSP, plus **AI-agent consent turned into evidence**, a **deadline engine that cites the rule**, and an **autonomy ladder with a published scorecard**. In my research I did not find one product that does all of that together (judgment; I'm not claiming it's "first").

---

## 2. The yardstick: what this desk does

| # | Capability | Plain meaning |
|---|---|---|
| C1 | **UPI complaints (UDIR)** | Complaints a customer raises in their UPI app, which become chargebacks automatically if the merchant doesn't answer in time |
| C2 | **Card chargebacks** | Visa and Mastercard disputes: fight, accept, or refund |
| C3 | **AutoPay and Reserve Pay complaints** | Standing UPI permissions: debits after cancellation, without notice, or over the limit |
| C4 | **Failed payments (RBI TAT)** | Money debited but no order, where the *bank* must reverse it by a deadline |
| C5 | **Provider-neutral** | Works the same whichever PSP (or several) the merchant uses |
| C6 | **AI-agent evidence** | Turns the customer's signed mandate, the spend-guard checks and the agent's log into dispute evidence, and names who acted outside the mandate |
| C7 | **Cited deadline engine** | Code (not AI) computes each clock from a rules table with a source and a "verify" flag |
| C8 | **Autonomy ladder** | What the AI does alone, what needs a person, what it must never do, plus refund approval bands |
| C9 | **Public eval scorecard** | Measured accuracy on a 60-case golden set, published |
| C10 | **Recovery claim pack** | The proof a merchant needs to claim its loss back from an agent platform under its contract |

---

## 3. The market map: eight kinds of competitor

| Group | Who | What they are, in one line |
|---|---|---|
| **A. Card-dispute automation** | Chargeflow, Justt, Chargebacks911, Midigator (Equifax), Chargeback Gurus, Fini | Software (often AI) that writes and submits chargeback replies, usually paid from what it wins back |
| **B. Fraud platforms with guarantees** | Signifyd, Riskified, Forter, Sift, Kount (Equifax) | Approve or decline orders; if they approve a fraudulent order, **they pay** the chargeback. Dispute tools are an add-on |
| **C. Network alert tools** | Verifi (owned by Visa), Ethoca (owned by Mastercard) | Warn the merchant *before* a chargeback is filed, so it can refund and keep the dispute off its record |
| **D. PSP-built tools** (one provider only) | Stripe Smart Disputes, Adyen, Razorpay (plus Agent Studio), Cashfree (plus Relay), PayU (plus Agent HQ) | Free or cheap dispute screens and AI agents, but only for payments through that PSP |
| **E. Orchestrators** (many providers) | Juspay Hyperswitch, Payrails | Connect a merchant to many processors; Hyperswitch has one disputes screen across them (cards) |
| **F. India rails and consumer tools** | NPCI UDIR, NPCI MyUPI (formerly UPI Help), NPST | The complaint system itself, a consumer assistant (track complaints, pause AutoPay), and bank-side UDIR software |
| **H. Bank-side dispute tools** (different user) | Casap (raised a US$25M Series A), Quavo | Help *banks* handle their cardholders' disputes. Same problem from the other side, not a merchant tool. Smaller merchant tools also exist (Disputed.ai, Disputifier, ChargePay) and work like group A |
| **G. AI-agent payment trust layer** | Pine Labs P3P plus Grantex, Visa Trusted Agent Protocol, Mastercard Agent Pay, Google AP2, OpenAI/Stripe ACP, Amex Agent Purchase Protection, Chargebacks911 agent indemnity | Let agents pay safely (identity, limits, signed intent) or insure the result. None packages the proof into a merchant's dispute |

---

## 4. Each competitor, profiled

**Columns:** *Space* = the problem they solve. *Users* = who they serve. *Pricing* = how they charge. *Metrics* = what they track or claim. *Why they say they're better* = their pitch.

### A. Card-dispute automation

| Company | Space | Users | Pricing | Metrics they track or claim | Why they say they're better |
|---|---|---|---|---|---|
| **Chargeflow** (US/Israel) | AI chargeback recovery; separate Alerts (pre-dispute) and Prevent (fraud scan) products | Small to mid e-commerce and SaaS; Shopify, WooCommerce, BigCommerce, Stripe, PayPal, Braintree | **25% of what it recovers**, nothing if it loses. Alerts about US$29 per deflected chargeback; Prevent about US$0.10–0.20 per scan (reported, sources conflict) | Recovery rate, win rate (a guide reports 50–75% for Shopify merchants vs 25–35% manual), dispute ratio | "Fully automated", 100+ integrations, pay only on success |
| **Justt** (Israel) | ML picks the best evidence per reason code; A/B-tests its replies | Enterprise (travel, digital goods, subscriptions; a guide suggests about US$100M+ revenue); Stripe, Adyen, Worldpay, Checkout.com, Braintree | Success-based, enterprise minimums; no published rate | Win rate (claims 2–4x manual), recovered revenue. Win rates are not published by reason code | Optimizes each reply with data; first-party-fraud coverage |
| **Chargebacks911** (US) | Managed chargeback service plus software; since 27 Oct 2026, **indemnity for AI-agent purchases** | Mid to large merchants, also banks | Custom, no rate card; indemnity terms not public | ROI, recovered revenue, dispute ratio | Human experts plus tech; now "insures" agent purchases |
| **Midigator** (Equifax) | Dispute management, representment, analytics, descriptor fixes | US mid-market | Per dispute, custom | Chargeback volume reduction (claims 20–40% from fixing descriptors) | Analytics; pairs with Kount fraud tools |
| **Chargeback Gurus** | Managed recovery plus root-cause analysis | SMB to mid-market | Mostly contingency (pay when it recovers) | Recovery, root causes | Hands-on service |
| **Fini** (US, YC) | AI support agent handling refunds, returns **and** disputes in one flow | Commerce and subscription brands; Zendesk, Gorgias, Intercom, Shopify, Stripe | From US$0.49 per resolved ticket | Resolution rate (claims 99% accuracy; no method given) | One agent from "where's my refund?" to the network rebuttal |

### B. Fraud platforms with guarantees

| Company | Space | Users | Pricing | Metrics | Why they say they're better |
|---|---|---|---|---|---|
| **Signifyd** | Fraud decisions with a **chargeback guarantee** (it pays for fraud chargebacks on orders it approved); return-abuse detection | High-order-value, cross-border e-commerce | % of approved order value (a guide says about 0.5–1.5%) | Approval rate, fraud chargeback rate, false declines | Liability moves to Signifyd; a shared merchant network |
| **Riskified** (NYSE) | Guarantee plus Dispute Resolve (non-fraud disputes) plus policy-abuse tools; screening orders from AI shopping agents | Enterprise apparel, travel, luxury, digital goods | % of approved GMV, negotiated | Approval rate, chargeback rate | Broad suite, public-company scale |
| **Forter** | Fraud decisions; launched a **Dispute Agent** (Jun 2026) among five AI agents | Enterprise e-commerce | Custom; the guarantee is optional | Approval rate, recovery | Identity network; AI agents |
| **Sift** | Fraud platform with a Dispute Management module | Merchants already on Sift | Bundled, custom | Fraud scores; claims over a trillion events a year | Fraud data feeds the dispute replies |
| **Kount** (Equifax) | Fraud scoring plus chargeback management | Mid to enterprise, including in-store | Bundled, custom | — | Equifax identity data |

### C. Network alert tools

| Company | Space | Users | Pricing | Metrics | Why they say they're better |
|---|---|---|---|---|---|
| **Verifi** (Visa) | **RDR** (auto-refund small disputes before they count), **Order Insight** (shows order details to the customer's bank so they recognize the purchase), CE 3.0 support | Merchants with Visa volume, often through resellers | Per alert or per deflection; about US$15–40 (reported, varies) | Disputes deflected; Order Insight claims to resolve 20–40% of "don't recognize this charge" calls | Built into Visa itself |
| **Ethoca** (Mastercard) | Alerts and Consumer Clarity (order details shown in banking apps) | Same, for Mastercard | About US$24–29 per alert (reported) | Disputes deflected | Built into Mastercard itself |

### D. PSP-built tools (each only for its own merchants)

| Company | Space | Users | Pricing | Metrics | Why they say they're better |
|---|---|---|---|---|---|
| **Stripe Smart Disputes** | Auto-builds and submits evidence for Stripe payments | Stripe merchants (global; Stripe isn't a major domestic UPI player) | **30% of the won amount** plus the dispute fee (reported, third-party sites) | Win rate | Zero setup: Stripe already has the payment data |
| **Adyen** | Global dispute tools; **UPI disputes in the same screen and API since Mar 2026** (Adyen Direct only) | Adyen's enterprise merchants | Part of Adyen pricing | — | One workflow worldwide, now including UPI |
| **Razorpay** | Disputes dashboard (accept, contest, upload evidence, webhooks); **Agent Studio** (Mar 2026, built on Claude) with a **Dispute Expert** that pulls evidence from Razorpay, Shopify and Shiprocket, **scores win probability**, then submits or drafts for approval | Razorpay merchants, from SMBs up | Dashboard included; agent pricing not published | Win rate (claims "higher"), time saved | AI-native, inside the PSP; connects order and shipping data |
| **Cashfree** | Dispute lifecycle in docs and dashboard; **Relay** AI agent (beta May 2026, now for all) can file disputes, with **approval checkpoints before money moves**; an agent-payments wallet | Cashfree merchants, SMB focus | Relay free at launch; outcome-based pricing planned | — | Agents with merchant approval |
| **PayU** | **Agent HQ** agent store: chargebacks, refund disputes, settlements, inside merchant-set limits | PayU's Indian SMB merchants | Not published | — | Agents for everyday ops |

### E. Orchestrators (many providers)

| Company | Space | Users | Pricing | Metrics | Why they say they're better |
|---|---|---|---|---|---|
| **Juspay Hyperswitch** (open source) | Connects to many processors; **one disputes screen across processors**: retrieve, accept, upload evidence, defend; maps each processor's dispute vocabulary into one | Mid to large merchants using several processors (global; India-built) | Open source plus a hosted service | Dispute analytics across processors | Provider-neutral, open source |
| **Payrails** | Orchestration plus chargebacks, reconciliation and analytics | Global enterprise | Custom | — | One operating layer for payments |

### F. India rails and consumer tools

| Who | Space | Users | Pricing | What it means for the desk |
|---|---|---|---|---|
| **NPCI UDIR** | The UPI complaint system between banks and PSPs. Merchants don't use it directly; their PSP must surface disputes and collect evidence | Banks, PSPs | Part of UPI | It's where complaints *come from*. The desk sits on the merchant side of it |
| **NPCI MyUPI** (formerly UPI Help; renamed Sep 2026) | AI assistant for **consumers**: track complaints, see all AutoPay mandates, pause or revoke them; Indian languages | Consumers | Free | Consumer side only. Merchants get more complaints (easier to raise), so they need a better tool to answer them |
| **NPST** | Bank-side UDIR software | Banks | Enterprise | Bank side, UPI only (not re-checked this time) |

### G. AI-agent payment trust layer

| Who | Space | What's missing for a merchant's dispute |
|---|---|---|
| **Pine Labs P3P plus Grantex** (live Jun 2026) | Agent pays over UPI after one mandate; Grantex keeps agent identity, spend limits, revocable authority and a **hash-chained audit trail** | Only P3P payments; no dispute or complaint workflow described |
| **Google AP2** | Signed intent, cart and payment mandates; a non-repudiable audit trail | A protocol spec, not a dispute product |
| **Visa Trusted Agent Protocol / Intelligent Commerce, Mastercard Agent Pay** | Register and verify agents, agent tokens | No agent-specific dispute rules published; normal chargeback rules apply |
| **OpenAI/Stripe ACP** | Agent checkout | Keeps refunds and chargebacks with the merchant |
| **Amex Agent Purchase Protection** (Apr 2026) | Protects **cardholders** from registered agents' mistakes | Says nothing about merchants |
| **Chargebacks911 indemnity** (Oct 2026) | **Insures** merchants against agent-purchase chargebacks | Terms not public; insurance, not proof; cards |

---

## 5. Who covers what: capability matrix

✅ does it · ◐ partly or only for its own merchants · ✗ not found · *(judgment from public material, 30 Nov 2026)*

| | C1 UPI complaints | C2 Card disputes | C3 AutoPay / Reserve Pay | C4 Failed payments (TAT) | C5 Any PSP | C6 Agent evidence | C7 Cited deadlines | C8 Autonomy ladder | C9 Public scorecard | C10 Recovery claim pack |
|---|---|---|---|---|---|---|---|---|---|---|
| Chargeflow | ✗ | ✅ | ✗ | ✗ | ✅ | ✗ | ◐ deadlines tracked | ◐ fully automated | ✗ | ✗ |
| Justt | ✗ | ✅ | ✗ | ✗ | ✅ | ✗ | ◐ | ◐ | ✗ (not by reason code) | ✗ |
| Chargebacks911 | ✗ | ✅ | ✗ | ✗ | ✅ | ◐ insurance | ◐ | ◐ | ✗ | ◐ indemnity |
| Signifyd / Riskified / Forter | ✗ | ✅ | ✗ | ✗ | ✅ | ◐ agent screening | ◐ | ◐ | ✗ | ✗ |
| Verifi / Ethoca | ✗ | ◐ pre-dispute | ✗ | ✗ | ✅ | ✗ | ✗ | ✗ | ✗ | ✗ |
| Stripe Smart Disputes | ✗ | ✅ | ✗ | ✗ | ✗ Stripe only | ✗ | ◐ | ◐ | ✗ | ✗ |
| Adyen | ✅ | ✅ | ✗ | ✗ | ✗ Adyen only | ✗ | ◐ | ◐ | ✗ | ✗ |
| Razorpay (plus Dispute Expert) | ◐ | ✅ | ◐ | ◐ | ✗ Razorpay only | ✗ | ◐ | ✅ draft for approval | ✗ | ✗ |
| Cashfree (plus Relay) | ◐ | ✅ | ◐ | ◐ | ✗ Cashfree only | ✗ | ◐ | ✅ approval checkpoints | ✗ | ✗ |
| PayU Agent HQ | ◐ | ◐ | ✗ | ◐ | ✗ PayU only | ✗ | ✗ | ◐ merchant limits | ✗ | ✗ |
| Juspay Hyperswitch | ◐ unclear | ✅ | ✗ | ✗ | ✅ | ✗ | ◐ | ✗ | ✗ | ✗ |
| Pine Labs Grantex | ✗ | ✗ | ◐ mandates | ✗ | ✗ P3P only | ◐ audit trail | ✗ | ◐ spend limits | ✗ | ✗ |
| NPCI MyUPI | ◐ consumer side | ✗ | ◐ consumer side | ◐ status | n/a | ✗ | ✗ | ✗ | ✗ | ✗ |
| **This desk (prototype)** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ planned Day 2 | ✅ |

**Read it this way:** no row other than the desk has more than about half the columns, and the columns nobody else fills are **C6, C9 and C10**. **C3 and C4 on the merchant side** are close behind. Remember the desk's row describes a prototype on synthetic data. The others are live products with real customers.

---

## 6. Market competitive chart

*(Judgment: placements come from the public material above, not measurements. GitHub renders this chart.)*

```mermaid
quadrantChart
    title Rail coverage vs provider neutrality (Nov 2026)
    x-axis Cards only --> UPI plus cards plus mandates
    y-axis One provider only --> Any provider
    quadrant-1 Wide and neutral
    quadrant-2 Neutral but card only
    quadrant-3 Narrow and locked in
    quadrant-4 Wide but locked in
    Chargeflow: [0.15, 0.82]
    Justt: [0.12, 0.76]
    Chargebacks911: [0.2, 0.7]
    Midigator: [0.1, 0.64]
    Signifyd: [0.08, 0.58]
    Riskified: [0.14, 0.54]
    Verifi Ethoca: [0.05, 0.9]
    Hyperswitch: [0.3, 0.86]
    Stripe: [0.18, 0.1]
    Adyen: [0.5, 0.14]
    Razorpay: [0.66, 0.1]
    Cashfree: [0.62, 0.18]
    PayU: [0.56, 0.06]
    Pine Labs Grantex: [0.36, 0.04]
    NPST: [0.42, 0.4]
    This desk: [0.9, 0.9]
```

**What the chart says:**
- **Top left (neutral but card-only)** is crowded: the global dispute tools work with any processor, but only for cards.
- **Bottom right (wide but locked in)** is India's PSPs: they cover UPI and cards, but each only for its own merchants.
- **Top right is empty except the desk.** That gap is the claim: "provider-neutral, across UPI and cards, with agent-payment evidence".
- **A second axis the chart can't show** is AI-agent evidence. On that axis almost everyone is at zero. Grantex has the raw audit trail, Chargebacks911 has insurance, and AP2 has the spec.

---

## 7. Where competitors are better than this desk (honestly)

| Their advantage | Who has it | Why it matters | Can the desk close the gap? |
|---|---|---|---|
| **Real integrations that submit replies** to the network or PSP | All of A, B and D | They actually move the dispute. The desk only drafts and recommends on synthetic data | Not in a prototype. Needs PSP partnerships. Shown as "submit (mock)" |
| **Win-rate learning from millions of disputes** | Justt, Chargeflow, Signifyd, Sift | Their evidence choices improve with data the desk will never have | No. The desk competes on coverage and safety, not reply optimization |
| **Guarantee or insurance**: they pay if they're wrong | Signifyd, Riskified, Chargebacks911 (agent indemnity) | The merchant transfers the risk, not just the work | No. Needs a balance sheet. The desk's answer is C10, proof for recovery |
| **Pre-dispute deflection** (stop it before it counts) | Verifi RDR and Order Insight, Ethoca, Chargeflow Alerts | Disputes that never happen don't hurt the dispute ratio | Partly: add "alert" as an intake type in v1.1 |
| **Zero setup inside the PSP** | Stripe, Razorpay, Cashfree, PayU, Adyen | The data is already there; nothing to connect | No. Neutrality costs integration work: a real trade-off to state in interviews |
| **Win-probability score before fighting** | Razorpay Dispute Expert | Don't waste time on cases you'll lose | Yes, cheaply. See section 8 |
| **Helpdesk inbox integration** (Zendesk, Gorgias) | Fini | Complaints arrive where support already works | Partly: the n8n intake agent can do this |
| **Consumer reach in Indian languages** | NPCI MyUPI | Customers self-serve | Not the desk's user. A merchant-side reply in the customer's language is v1.1 |
| **Proven scale and trust** | Everyone live | Hiring managers know these names | No. The desk's honest line is "prototype; here is the measured scorecard" |

---

## 8. Features worth borrowing, and what each saves the user

**Usability benefit** = what the ops person no longer has to do, or which outside tool they no longer need.

| Feature | Seen at | Usability benefit for the ops team | Effort | Suggestion |
|---|---|---|---|---|
| **Win-probability score** on fight/accept cases (from the evidence checklist; modeled, not ML) | Razorpay Dispute Expert | No more "should we fight this?" meetings or spreadsheets. The case shows "strong / weak evidence" and why | Small | **Add now** (fits the 16:00 block) |
| **Dispute-ratio gauge** (Visa's 1.5% monitoring threshold, ⚠️ verify) | Chargeflow, Midigator analytics | No separate BI dashboard; the ratio warning sits next to the cases that move it | Small | **Add now** (part of the Day 2 metrics module) |
| **Pull order and courier proof automatically** | Razorpay (Shopify, Shiprocket), Fini | No downloading delivery proof from the courier portal and re-uploading it | Done on synthetic data; real connectors later | Have it (mock); say so |
| **Reason-code normalization across PSPs** | Juspay Hyperswitch | One vocabulary, so there's no translating between each PSP's labels | Done in the schema | Have it |
| **Approval checkpoints before money moves** | Cashfree Relay, PayU | No email chains to get a refund approved | Done (gate plus bands) | Have it. The desk adds the never-list and refusal tests |
| **Pre-dispute alert intake** (RDR or Ethoca-style "refund now, avoid a chargeback") | Verifi, Ethoca, Chargeflow Alerts | No separate alerts portal; alerts land in the same queue with a short clock | Medium | v1.1 |
| **Helpdesk intake** (support ticket to case) | Fini | No copy-paste from the helpdesk into the PSP dashboard | Medium (n8n) | Day 1 n8n intake covers part of it |
| **"Don't recognize this charge" check** (merchant name shown on statements) | Midigator, Verifi Order Insight | Fewer disputes from customers who simply didn't recognize the merchant's name | Small | v1.1: flag cases whose complaint text says "don't recognize" |
| **Customer reply in their language** | NPCI MyUPI | Fewer follow-ups and escalations | Small with Claude | v1.1 |
| **Liability guarantee** | Signifyd, Chargebacks911 | Risk moves off the merchant | Needs capital | Out of scope. Covered by C10 proof instead |

---

## 9. What's new here, and how much will it turn heads?

**Head-turner score** (judgment), 1 to 5: how likely a payments hiring manager or ops lead is to say "I haven't seen that".

| What the desk does | Who already does part of it | What's genuinely different | Head-turner |
|---|---|---|---|
| **AI-agent consent → dispute evidence → who-acted-outside-the-mandate → recovery claim pack** (C6, C10) | Grantex (audit trail, P3P only), AP2 (spec), Chargebacks911 (insurance) | Uses the proof *in the merchant's dispute*, across agent platforms, and names whose step failed. Anchored to real cases: the Operator eggs purchase, and Visa's 24 Oct 2026 agent rules | **5/5** for agent-commerce teams (Visa, Mastercard, Stripe, Adyen, Razorpay). Caveat: agent payment volumes are tiny today |
| **One case file for UPI, cards, AutoPay and Reserve Pay, from any PSP** (C1–C5) | Adyen (its own merchants), Razorpay, Cashfree, PayU (each their own), Hyperswitch (cards, many processors) | Neutral *and* India-wide rails in one queue | **4/5** for Indian payments PMs and ops leads |
| **Merchant-side AutoPay and Reserve Pay complaint checks** (C3) | MyUPI (consumer side) | Code checks the debit against the mandate (revoked? notice sent? over the cap?) and names the broken rule | **4/5** in India (RBI flagged wrong AutoPay debits in Feb 2026) |
| **Public eval scorecard with measured numbers** (C9) | Nobody publishes audited win rates; Justt doesn't publish by reason code | Shows how often the desk's AI is right, per case type, on a golden set, including refusals | **4/5**: it answers "how do you know your AI works?" |
| **Deadlines computed by code from cited rules, with ⚠️ verify flags** (C7) | Dispute tools track network deadlines | Also covers RBI TAT and UDIR clocks, and shows the source and whether it's verified | **3/5**: solid craft, less flashy |
| **Autonomy ladder: never-list in code, refund bands, refusal tests** (C8) | Cashfree Relay and PayU have approval checkpoints and limits | Explicit, published policy that the AI cannot change, with tests proving it refuses | **3/5**: parity with the best, but better explained |
| **Recommends "accept" honestly when the merchant can't win** | Success-fee vendors earn only when they fight and win | No incentive to fight losing cases | **2/5**: a nice point, not a headline |

**Overall (judgment):** strongest with **agent-commerce teams** and **Indian PSPs or ops leads**, moderate with **US card-dispute companies** (UPI is niche to them). The agent module turns heads. The UPI-plus-cards queue makes it useful today.

---

## 10. What this means for the product name

The differentiators point to a few ideas a name could carry:
1. **One case file across many rails** (convergence)
2. **Proof**: mandates, logs, evidence, "who acted"
3. **The clock**: every case has a cited deadline
4. **Safe hands**: the AI acts only where allowed

Short names (one word, one or two syllables) are proposed in the reply that accompanies this document, with domain checks.

---

## Sources (secondary unless marked)
- Fini, "AI chargeback handling platforms tested" (vendor guide; Fini ranks itself first): https://www.usefini.com/guides/ai-automate-chargeback-handling-platforms-tested
- Chargeflow on Shopify (pricing): https://apps.shopify.com/chargeflow?locale=en · Redo on Chargeflow pricing (competitor): https://redo.com/resources/articles/comparisons/chargeflow-pricing
- Justt company profile: https://thepaypers.com/payments/company-information/justt · Chargeflow vs Justt (competitor view): https://www.chargeflow.io/blog/chargeflow-vs-justt
- Stripe Smart Disputes docs (primary): https://docs.stripe.com/disputes/smart-disputes · third-party fee summary: https://chargebackcost.pages.dev/stripe-smart-disputes-2025
- Signifyd, Riskified and Forter pricing (Redo): https://redo.com/resources/articles/comparisons/fraud-platform-pricing · Riskified vs Forter: https://www.chargeflow.io/blog/riskified-vs-forter
- Ethoca alert costs (Redo): https://redo.com/resources/articles/comparisons/ethoca-alerts-cost · Verifi price changes: https://chargeblast.com/blog/verifi-price-changes
- Chargebacks911 AI-agent indemnity: https://thepaypers.com/fraud-and-fincrime/news/chargebacks911-launches-indemnification-for-ai-agent-purchases
- Chargeback management software market estimates: https://www.intelmarketresearch.com/chargeback-management-software-market-44366 · https://market.us/report/chargeback-management-market/
- Razorpay disputes docs (primary): https://razorpay.com/docs/payments/disputes/ · Agent Studio: https://razorpay.com/blog/agent-studio-ai-agents-by-razorpay
- Cashfree disputes docs (primary): https://www.cashfree.com/docs/payments/manage/disputes/overview · Relay launch: https://www.business-standard.com/companies/news/cashfree-rolls-out-ai-agents-for-merchants-to-automate-payment-operations-126083000455_1.html
- PayU Agent HQ: https://varindia.com/news/payu-launches-agent-hq-to-help-indian-smbs-sell-through-ai-platforms
- Adyen UPI disputes (primary): https://www.adyen.com/the-latest/upi-disputes-integrated-into-your-global-workflow
- Juspay Hyperswitch disputes (primary): https://hyperswitch.io/products/disputes
- NPCI UPI consolidated circular (primary): https://www.npci.org.in/uploads/UPI_Consolidated_Circular_f9c023a0ef.pdf · MyUPI: https://www.businesstoday.in/latest/economy/story/bhim-app-gets-myupi-ai-assistant-with-247-multilingual-upi-support-key-features-explained-557091-2026-09-22
- Pine Labs P3P (primary): https://www.pinelabs.com/media-analyst/the-ai-agent-can-now-pay-pine-labs-launches-p3p-indias-first-agentic-payment-protocol-built-on-upi · Grantex: https://grantex.pinelabs.com/
- Agentic commerce chargebacks and AP2 mandates (Checkout.com): https://checkout.com/blog/chargebacks-in-agentic-commerce-how-merchants-can-stay-ahead · Visa Trusted Agent Protocol (primary): https://corporate.visa.com/en/sites/visa-perspectives/newsroom/visa-unveils-trusted-agent-protocol-for-ai-commerce.html
- Who pays for agent mistakes: see [agent_liability.md](agent_liability.md)

**To check before quoting in the case study:** the Chargeflow and Stripe percentages (on their live pricing pages), the Visa VAMP threshold, and whether Hyperswitch's disputes module covers UPI.
