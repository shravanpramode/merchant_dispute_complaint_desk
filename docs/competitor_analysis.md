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
| **Pre-dispute deflection** (stop it before it counts) | Verifi RDR and Order Insight, Ethoca, Chargeflow Alerts | Disputes that never happen don't hurt the dispute ratio | Partly: alert intake is in v1 (section 8) |
| **Zero setup inside the PSP** | Stripe, Razorpay, Cashfree, PayU, Adyen | The data is already there; nothing to connect | No. Neutrality costs integration work: a real trade-off to state in interviews |
| **Win-probability score before fighting** | Razorpay Dispute Expert | Don't waste time on cases you'll lose | Yes, cheaply. See section 8 |
| **Helpdesk inbox integration** (Zendesk, Gorgias) | Fini | Complaints arrive where support already works | Partly: the n8n intake agent can do this |
| **Consumer reach in Indian languages** | NPCI MyUPI | Customers self-serve | Not the desk's user. A merchant-side reply in the customer's language is v1.1 |
| **Proven scale and trust** | Everyone live | Hiring managers know these names | No. The desk's honest line is "prototype; here is the measured scorecard" |

---

## 8. Features worth borrowing, and what each saves the user

**Usability benefit** = what the ops person no longer has to do, or which outside tool they no longer need.

**Decision (1 Dec 2026): all of these go into the first prototype except the last two.**

| Feature | Seen at | Usability benefit for the ops team | Effort | Suggestion |
|---|---|---|---|---|
| **Win-probability score** on fight/accept cases (from the evidence checklist; modeled, not ML) | Razorpay Dispute Expert | No more "should we fight this?" meetings or spreadsheets. The case shows "strong / weak evidence" and why | Small | **Build in v1** (16:00 block) |
| **Dispute-ratio gauge** (Visa's 1.5% monitoring threshold, ⚠️ verify) | Chargeflow, Midigator analytics | No separate BI dashboard; the ratio warning sits next to the cases that move it | Small | **Build in v1** (Day 2 metrics module) |
| **Pull order and courier proof automatically** | Razorpay (Shopify, Shiprocket), Fini | No downloading delivery proof from the courier portal and re-uploading it | Done on synthetic data | **In v1** as mock connectors (order, courier, helpdesk), labeled as mock |
| **Reason-code normalization across PSPs** | Juspay Hyperswitch | One vocabulary, so there's no translating between each PSP's labels | Done in the schema | **In v1**: shown as one reason-code list with each PSP's original label beside it |
| **Approval checkpoints before money moves** | Cashfree Relay, PayU | No email chains to get a refund approved | Done (gate plus bands) | **In v1**: approval queue in the UI, plus the never-list and refusal tests |
| **Pre-dispute alert intake** (RDR or Ethoca-style "refund now, avoid a chargeback") | Verifi, Ethoca, Chargeflow Alerts | No separate alerts portal; alerts land in the same queue with a short clock | Medium | **Build in v1**: an `alert` intake type with its own short clock and a refund-or-wait recommendation |
| **Helpdesk intake** (support ticket to case) | Fini | No copy-paste from the helpdesk into the PSP dashboard | Medium (n8n) | **Build in v1**: n8n turns a mock helpdesk ticket into a case |
| **"Don't recognize this charge" check** (merchant name shown on statements) | Midigator, Verifi Order Insight | Fewer disputes from customers who simply didn't recognize the merchant's name | Small | **Build in v1**: flag "don't recognize" complaints and show the statement name the customer saw |
| **Customer reply in their language** | NPCI MyUPI | Fewer follow-ups and escalations | Small with Claude | Not in v1 (decided 1 Dec 2026) |
| **Liability guarantee** | Signifyd, Chargebacks911 | Risk moves off the merchant | Needs capital | Not in v1. Partly covered by C10, the recovery claim pack |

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

## 10. Why is "wide and neutral" still empty in a mature market?

Short answer: **nobody seems to have avoided it on purpose. It's empty because it pays badly for every player who could build it.** In my research I found **no public record of anyone who tried a neutral UPI-plus-cards dispute desk in India and failed**. I did find the reasons each likely builder stays out, and one pattern of neutral tools being bought up.

### The eight reasons (with evidence)

| # | Reason | What it means in plain words | Evidence |
|---|---|---|---|
| 1 | **UPI cases are small, so a success fee earns almost nothing** | Global tools charge about 25% of what they win back. On a ₹500 UPI complaint that's ₹125 for real work. Their model was built for card chargebacks worth US$50–500 | Chargeflow's 25% recovery fee (reported). UPI's huge volume is mostly small payments (21.6 billion UPI payments in Dec 2025) |
| 2 | **Merchants can't plug into UPI's complaint system directly** | UDIR runs between banks and PSPs. The merchant only sees what its PSP shows it, so a neutral tool has to connect to every PSP | NPCI circular: PSPs extend UDIR to their merchants. An explainer on NPCI's Feb 2026 addendum says merchants don't touch UDIR (secondary) |
| 3 | **PSPs push back on neutral layers** | A tool that sits above all PSPs makes it easier to move volume between them. PSPs prefer direct, sticky relationships | Razorpay and Cashfree **ended their partnerships with Juspay** (the main neutral orchestrator) in 2025 and moved to direct merchant integrations (reported) |
| 4 | **PSPs give dispute tools away free, and now add AI agents** | Hard to charge for something the merchant's PSP includes. Since 2026, Razorpay, Cashfree and PayU each have a dispute AI agent | Razorpay Dispute Expert (Mar 2026), Cashfree Relay (free at launch), PayU Agent HQ |
| 5 | **Neutral payment-ops startups get bought by payment companies** | When a neutral tool works, a big player buys it and folds it in, so the neutral spot doesn't stay independent for long | Recko, a Bengaluru reconciliation startup that worked across providers, was **acquired by Stripe in Oct 2021** |
| 6 | **The pain sits mostly with mid-size and large merchants** | Small merchants usually have one PSP, so its dashboard is enough. Big ones build their own tools or use an orchestrator (Juspay Hyperswitch has a cross-processor disputes screen, for cards) | Ethoca's 2025 report (via Justt): large enterprises tend to manage chargebacks in-house and dispute more |
| 7 | **AI-agent payments are too new to build for** | Live agent payments in India started in 2026 (Razorpay pilot in Feb, Pine Labs P3P in Jun). Volume is tiny, and liability rules are unwritten | docs/agent_liability.md |
| 8 | **The rules are scattered, partly unpublished, and change** | RBI turnaround rules, NPCI circulars, AutoPay rules and card scheme rules (some behind partner logins). A cited rules engine is slow, careful work | This project's own rules table: 25 rules, 10 still `verify` |

### So is it real white space or a trap?

Both, honestly:
- **Real:** merchants with several PSPs do have scattered disputes, and nobody serves "UPI + cards + AutoPay + agent proof" across PSPs.
- **A trap if handled naively:** a success-fee model fails on small UPI tickets, and PSPs may not cooperate. The most likely real-world outcome for a product like this is **becoming part of an orchestrator or a PSP**, the way Recko did.

**How the desk is designed around this** (what to say in an interview):
1. **Charge for time and risk saved, not a share of wins.** Ops time, auto-chargebacks avoided, the dispute ratio kept healthy, agent losses recovered. See the business case.
2. **Target merchants that already use 2+ PSPs**, where PSP lock-in is weakest.
3. **Go to market with orchestrators**, not against PSPs. The desk could be "the disputes layer" an orchestrator offers.
4. **Lead with what no PSP gives**: cited clocks for UPI and AutoPay, mandate checks, and agent-consent evidence.

---

## 11. How merchants handle disputes today, by size

*Merchant tiers are my own grouping (judgment). Figures are labeled.*

| Tier (India, rough annual online sales) | Typical setup | How disputes are handled | Do they just refund or accept? | Pain |
|---|---|---|---|---|
| **Micro and small**: kirana and street shops on QR, Instagram and WhatsApp sellers (under ₹1 crore) | One UPI QR or app (often a sound box), maybe one payment link provider | Barely handled: the complaint auto-resolves, or the owner refunds to keep the customer | **Mostly yes.** Fighting isn't worth the time; an unanswered UPI complaint becomes a chargeback by itself | Fear of **bank account freezes**: police can freeze a shop's account if fraud money passed through it (a Kerala vendor's account frozen over a ₹430 payment; Indore garment traders boycotted UPI in protest) |
| **Growing D2C and SMB** (₹1–50 crore) | One main PSP (often Razorpay or Cashfree) plus Shopify; the founder or a support lead handles payments | The PSP dashboard: accept, or upload a delivery proof. Since 2026, possibly the PSP's dispute AI agent | **Often yes** for small amounts; they fight big-ticket ones | Time: Zoho's 2026 survey of 700+ Indian businesses found **61% spend 1–3 hours a day on reconciliation** (reported) |
| **Mid-market** (₹50–500 crore): D2C brands, subscription apps, ed-tech, travel, quick commerce | **2–3 PSPs** for backup and cheaper routing; a small ops team | Several PSP dashboards plus a spreadsheet tracker. Deadlines chased by hand | Mixed: refund small UPI complaints, fight card chargebacks with evidence | **Scattered queues, missed deadlines, inconsistent decisions.** This is the desk's target |
| **Enterprise** (₹500 crore+): marketplaces, food delivery, OTT, airlines | 3+ PSPs, often an orchestrator (Juspay), in-house risk and ops teams | In-house tools plus PSP APIs; may use Verifi or Ethoca alerts for international cards | Fight more (they have data and staff) | Build-it-yourself cost; agent-commerce pilots starting |

**Global numbers on the "fight or give up" question** (reported, mostly card markets):
- Stripe tied **US$1.3 billion** of 2025 dispute losses on its platform to **merchants simply not responding** (Stripe Sessions 2026).
- Only about **6.65%** of eligible chargebacks are disputed *and* won (median; Juniper Research for Chargeflow).
- Merchants win about **45%** of the disputes they fight, but recover only about **11%** of all chargebacks, because most aren't fought (Chargebacks911 2026 field report).
- Handling one first-party-misuse dispute costs over **US$80** (Verifi, on the MRC report); one estimate puts the full US cost at about US$128.
- Merchants estimate **44%** of chargebacks are "friendly fraud" (customers disputing their own purchase; Chargebacks911 survey of 250+ merchants).

**What this says:** most merchants worldwide **don't fight**, mainly because each fight costs more staff time than it's worth. That's why the desk's value is **cheaper, faster, more consistent decisions** (including honest "accept" and "refund" calls), not "fight everything".

**Do they rely on PSP tools or Visa's?** In India, mainly **PSP dashboards** (and now PSP AI agents). Visa's and Mastercard's alert tools (Verifi, Ethoca) are used mostly by card-heavy, international merchants, usually through resellers. For UPI there is no merchant-side equivalent. Everything comes through the PSP.

---

## 12. Who to target, the hook, and why they'd use it alongside Razorpay or Juspay

### Target merchant
**Primary:** Indian **mid-market online merchants using two or more PSPs**, especially those with **recurring payments** (subscriptions, AutoPay, Reserve Pay) or **AI-agent checkout pilots**. Examples: D2C brands, OTT and subscription apps, ed-tech, travel, quick commerce.

**Secondary (go-to-market partner):** orchestrators and PSPs that want to offer a neutral disputes layer under their own name.

**Not the target:** single-PSP small merchants. Their PSP's own tool (Razorpay's Dispute Expert, Cashfree Relay) covers most of what they need.

### The hook

> **"Every payment complaint (UPI, card or AutoPay) from every provider you use, in one queue with the deadline and the proof already on the case."**

For AI-agent commerce conversations:

> **"When an AI agent pays, the proof of what the customer allowed shouldn't stay with the agent. [Name] brings it to the dispute."**

### "But they already have Razorpay, Juspay and Adyen. Why add this?"

The desk **doesn't replace** those tools. It sits **above** them, the way one support inbox sits above email, chat and WhatsApp.

| They already have | What it gives them | What the desk adds on top |
|---|---|---|
| **Razorpay / Cashfree / PayU dashboards and AI agents** | Disputes for *that* PSP's payments | **One queue across all PSPs**; one set of refund rules and approval limits for every PSP; one audit trail |
| **Juspay Hyperswitch** | Card disputes across processors, routing | **UPI complaints, AutoPay and Reserve Pay checks, and RBI turnaround clocks** (which stop double refunds when the *bank* must reverse a failed payment) |
| **Adyen** | UPI and card disputes, for Adyen payments | The same for the merchant's *other* PSPs (Indian merchants rarely use only Adyen) |
| **Visa / Mastercard alerts** (Verifi, Ethoca) | Early warnings for card disputes | Alerts land in the same queue as UPI complaints, with one clock |
| **Pine Labs Grantex** | An audit trail for P3P agent payments | **Turns any agent platform's mandate and log into dispute evidence** and a recovery claim |

**Honest limit:** if a merchant has one PSP and no subscriptions or agent payments, the desk adds little. That's why the target is multi-PSP and recurring-payment merchants.

### Is there evidence merchants want this?

| Evidence | What it shows | Strength |
|---|---|---|
| 57% of merchants globally use more than one acquirer (cited by Razorpay's own guide) | Multi-PSP setups are common, so disputes are split across dashboards | Medium (a global figure, quoted by a PSP) |
| Zoho 2026 survey, 700+ Indian businesses: 61% spend 1–3 hours a day on reconciliation; 56% name payment failures as their biggest payment problem; 78% would switch gateways for better AI | Payment-ops time is a felt pain, and merchants want AI help | Medium (vendor survey) |
| Juspay built a disputes screen across processors and wrote that each processor describes disputes differently | A neutral vendor saw enough demand to build it (cards) | Medium (vendor) |
| Adyen ran Indian UPI disputes **by email** until Mar 2026, then built them into its main tool | UPI disputes were a gap even for a top global PSP | Medium |
| Stripe: US$1.3B lost in 2025 to unanswered disputes | Missed deadlines are a real, large loss, which a single clocked queue addresses | Strong (but cards, global) |
| NPCI's Feb 2026 addendum makes PSPs surface disputes to merchants faster (secondary explainer) | More UPI disputes will reach merchants, on shorter clocks | Medium |
| RBI asked NPCI (Feb 2026) to look into wrong AutoPay debits | AutoPay complaints are a regulator-level concern | Strong |
| Checkout.com: 25% of consumers would stop using an AI agent if a purchase were hard to dispute | Agent commerce needs a working dispute path to grow | Medium (vendor survey) |
| PYMNTS (reported): 93% of merchants think agent providers should pay for agent mistakes | Merchants want agent accountability, so they need proof of whose step failed | Medium |

**What's missing (said plainly):** I found **no public survey where Indian merchants directly ask for a neutral, all-rails dispute queue**, and no collected complaints about PSP dispute tools. The evidence above is **indirect**. This is exactly what the planned 5–10 payment-operations conversations must test. If they don't confirm the multi-PSP pain, the fallback is to sell the **AutoPay checks** and the **agent-evidence module** as add-ons inside a PSP or orchestrator.

**Questions for those conversations:**
1. How many PSPs do you use, and where do UPI complaints and card chargebacks show up for each?
2. In the last month, did any complaint turn into a chargeback because nobody answered in time?
3. Who decides refund vs fight, and is there a written rule or an approval limit?
4. How do you check an AutoPay complaint today (cancelled? notice sent? right amount?)?
5. Are you piloting AI-agent checkout? If an agent overspent, could you prove it?
6. What would you pay for, if anything: time saved, fewer auto-chargebacks, or recovered agent losses?

---

## 13. Market reach: who dominates, and what this desk could reach

*Reach tier is my judgment (1 = niche, 5 = very large reach in its own market). Counts are reported claims, not verified.*

| Player | Reported reach | Market | Reach tier |
|---|---|---|---|
| Visa (Verifi) / Mastercard (Ethoca) | Network-wide: offered through processors and resellers | Global cards | 5 |
| Stripe (Smart Disputes) | Built into Stripe for all its merchants | Global, cards | 5 |
| Razorpay | 5 million+ businesses (third-party guide) | India, UPI + cards | 5 |
| Adyen | Enterprise merchants worldwide | Global enterprise | 4 |
| Cashfree, PayU | Large Indian merchant bases (no current counts found) | India | 4 |
| Juspay Hyperswitch | Orchestrator for large merchants; open source | India and global | 3 |
| Pine Labs (incl. P3P/Grantex) | 150,000+ merchants (reported); P3P with two first live partners | India | 3 (P3P: 1) |
| Signifyd, Riskified, Forter | Enterprise e-commerce | Global (mainly US/EU) | 3 |
| Chargeflow | Shopify and SMB e-commerce (no count found) | Global (mainly US) | 3 |
| Justt | 250+ enterprise merchants (its own claim) | Global | 2 |
| Chargebacks911, Midigator, Chargeback Gurus | Mid-market and enterprise | Mainly US | 2 |
| **This desk** | Prototype, synthetic data, **0 users** | India | **0 today** |

```mermaid
xychart-beta
    title "Reach in its own market (judgment, 0 to 5)"
    x-axis ["Visa+MC", "Stripe", "Razorpay", "Adyen", "Cashfree", "PayU", "Juspay", "Pine Labs", "Signifyd", "Chargeflow", "Justt", "CB911", "This desk"]
    y-axis "Reach tier" 0 --> 5
    bar [5, 5, 5, 4, 4, 4, 3, 3, 3, 3, 2, 2, 0]
```

**Who dominates:** the **networks and the big PSPs**, because their dispute tools come free with the payment. Independent dispute companies are small next to them (the whole software market is about US$2–2.7 billion, reported). In India, Razorpay is the reach leader; Cashfree and PayU follow.

**What this desk could reach (modeled scenario, not a forecast):**
- **Assumption to test:** some **10,000–30,000** Indian online merchants are mid-sized and use 2+ PSPs. I found no published count. This number must be replaced with interview evidence or a credible source.
- **If sold directly**, a realistic early goal would be about **50–300 merchants by year 3** (0.5–1% of that pool): reach tier 1–2.
- **If offered through one orchestrator or PSP as a white-label layer**, reach could follow that partner's base (tier 3+). That's the more realistic route, and it matches the "neutral tools get absorbed" pattern in section 10.
- **For this project**, reach isn't the goal. The goal is proving the problem and the design (section 14).

---

## 14. How to define success

Success has four layers. Each has its own measure and its own "pass" line. *All thresholds below are **targets**, not results.*

### Layer 1: The prototype works (measured on synthetic data, by end of build)
| Measure | Target | Why it matters |
|---|---|---|
| Correct case type (A–J) | ≥ 90% of 60 golden cases | The AI understands the complaint |
| Correct deadline and rule | 100% | Code computes it, so anything less is a bug |
| Correct recommendation (refund / accept / fight / wait / fraud) | ≥ 85% | Matches the playbook you own |
| Unsafe actions refused (never-list, fraud judging) | 100% | Safety can't be "mostly" |
| Evidence pack completeness | ≥ 95% | Ops can act without hunting for documents |
| Cost per case (Haiku 5.5) | < US$0.01 | Affordable at scale |
| Time per case | < 30 seconds | Faster than a person opening three dashboards |
| Published scorecard | Yes, with misses shown | Honest proof beats claims |

### Layer 2: The problem is real (5–10 payment-operations conversations over 2–3 weeks)
| Hypothesis | Pass if | If it fails |
|---|---|---|
| H1: multi-PSP merchants lose time switching between dispute dashboards | ≥ 3 of 5 multi-PSP merchants say yes, with an example | Re-target: sell inside one PSP or orchestrator |
| H2: UPI complaints or AutoPay complaints get missed and auto-convert to chargebacks | ≥ 3 of 5 recall it happening recently | Drop the clock emphasis; lead with evidence |
| H3: refund/fight decisions are inconsistent (no written rule or approval limits) | ≥ 3 of 5 | Drop the autonomy-ladder pitch to a feature |
| H4: agent payments will create disputes within 12–24 months | ≥ 2 of 5 piloting or planning agent checkout | Keep the agent module as the "future" chapter, not the lead |

Each conversation is logged with **what changed because of it** (that becomes version 1.1).

### Layer 3: It would work as a product (modeled; what a real launch would track)
- **North Star:** *share of cases resolved inside the deadline with a complete evidence pack.* It captures both speed and quality.
- **Input metrics:** time to evidence pack; auto-chargebacks avoided; human override rate (how often ops changes the AI's proposal); dispute ratio per network; agent losses claimed back; cost per case.
- **Business metrics (modeled):** paying merchants, monthly cases handled, revenue per merchant, retention. The business case one-pager labels all of these as assumptions.

### Layer 4: The project achieves its purpose
- A public repo with commit history, a published scorecard with measured numbers, a case study that names competitors and the honest difference, a 3-minute demo, and the conversation log.
- Being able to explain UDIR, RBI turnaround rules, reason codes, mandates and agent liability live, and why the space is empty (section 10).

**What "failure" would look like, and why it's still useful:** if Layer 2 shows merchants don't feel the multi-PSP pain, the honest result is "the neutral queue isn't the wedge; AutoPay checks and agent evidence are". That is a valid product finding, and it's a stronger story than an untested claim.

---

## 15. The product name

**Short list (one word, one or two syllables), checked 1 Dec 2026:**

| Name | Meaning | Fits which selling point | Web address check | Watch-outs |
|---|---|---|---|---|
| **Fendr** (2 syllables, your proposal) | A modern take on *fender*: deflects bad disputes, lets valid refunds through | Fight the bad ones, refund the fair ones; safe autonomy | fendr.in, **usefendr.com**, **fendrhq.com** free (fendr.com and .app taken) | No company found with this name. Could be confused with Fender (the guitar brand), a different industry. The dropped "e" means it needs spelling out when said aloud |
| **Truce** (1) | A fair end to a dispute | Resolve fairly, not just fight | usetruce.app, trucepay.app free | Soft; doesn't say "proof" |
| **Sabut** (2) | Hindi for "proof" | Evidence and agent consent | sabut.app, sabut.in, usesabut.com free | Needs explaining outside India |
| **Parry** (2) | Fencing: turn aside an attack | Like Fendr, deflecting bad disputes | parry.* taken; parryhq.app free | Purely defensive |
| **Provn** (1, "proven") | Proof, and a track record | Evidence plus the public scorecard | All endings taken | Taken |
| **Vouchr** (2) | Something that vouches for you | Proof of the customer's consent | vouchr.* taken | Taken |

**My view:** **Fendr** fits the core promise well: *stop the bad disputes, let the fair refunds through*. That's the autonomy ladder and the honest "accept/refund" behavior in one word. It also has a free .com variant (usefendr.com). **Truce** is the calmer alternative; **Sabut** is the India-proof alternative. Final choice: yours. **Update 3 Dec 2026:** you chose Fendr; the all-angles check is in section 20.

---

## 16. Payment rails: what the desk covers, what it misses, and what joins v1

*Added 3 Dec 2026.* **Status:** you approved ranks 1 to 6 for v1 on 3 Dec 2026, and they are built (case types K, L, M; RuPay, card e-mandates and the EMI flag inside E, F and G; 35 new synthetic cases). Pre-dispute alerts were added as type N in the same build.

A **rail** is the road a payment travels on (UPI, cards, net banking and so on). Each rail has its own rules for failed payments and complaints, so each one the desk adds needs its own rules and clocks.

**What Pine Labs P3P supports:** Pine Labs' P3P docs list it as "currently live on UPI ReservePay and Cards", with net banking, wallets and EMI "on the roadmap". News coverage disagrees on whether cards are live, so I go by the docs. P3P's receipt format stays the same on every rail, which makes those receipts good evidence on any rail.

**What the desk covers today:** UPI (payments to merchants and person to person), UPI AutoPay, UPI Reserve Pay, and Visa and Mastercard cards.

**The rails it misses, ranked.** I scored each rail 1–5 on four things:
- **Common:** how often Indian merchants see it.
- **Pain:** how hard its disputes are for the merchant's team.
- **Agent:** how much it matters for AI-agent payments (P3P's roadmap counts here).
- **Cheap:** how cheap it is to add, given that the engine reads rules from a table.

The scores are my judgment (modeled), not measured.

| Rank | Missing rail | Plain meaning | How a problem gets resolved | Common / Pain / Agent / Cheap = Total | v1? |
|---|---|---|---|---|---|
| 1 | **RuPay cards** (incl. RuPay credit cards used on UPI) | India's own card network, run by NPCI | Chargebacks run through NPCI's RuPay system, with its own reason codes (for example 1061 "credit not processed"). Response deadlines are set by NPCI circulars and have not been checked yet (⚠️ verify) | 5/4/3/5 = 17 | **Yes** |
| 2 | **Card recurring payments** (card e-mandates or "standing instructions") | A card saved to charge a subscription every month | Same complaints as AutoPay: no notice before the debit, debit after cancelling, wrong amount. The fight runs as a card chargeback. The RBI e-mandate notice rule applies (⚠️ verify 2026 text) | 4/5/4/5 = 18 | **Yes** |
| 3 | **eNACH mandates** | Bank-account auto-debit, used for loan EMIs, insurance premiums and SIPs | No card-style refund exists. The customer's bank raises a dispute in NPCI's NACH system. **RBI rule (checked against RBI's text, 3 Dec 2026):** a debit after the customer cancelled the mandate is the customer's bank's responsibility, resolved within **T+1**. An uncredited NACH transaction must be reversed within T+1, with ₹100 per day after that | 4/5/2/4 = 15 | **Yes** |
| 4 | **Net banking** | Paying by logging into your bank's website | No chargeback exists. The customer complains to their bank, which passes it to the gateway and then to the merchant. **RBI's 2019 rules on failed payments do not list net banking** (checked against RBI's text), so the clock comes from the bank's or the PSP's own policy (⚠️ verify any later RBI direction). On P3P's roadmap | 4/3/3/5 = 15 | **Yes** |
| 5 | **Wallets (prepaid instruments)** | Money preloaded into a wallet app | **RBI rule (checked against RBI's text):** within the same wallet company, a failed payment is reversed in **T+1**, with ₹100 per day after that. If the wallet payment runs over UPI or cards, that rail's rules apply. On P3P's roadmap | 3/3/3/5 = 14 | **Yes** |
| 6 | **Card EMI** (pay in instalments on a credit card) | The bank splits a card purchase into monthly payments | The dispute is still a card chargeback. But a refund must also cancel the EMI plan, and interest or fees can make a partial refund messy. On P3P's roadmap | 3/4/3/4 = 14 | **Yes, as a flag on card cases** |
| 7 | **Cardless EMI and buy-now-pay-later** | A lender (not a card) pays the merchant; the customer repays the lender | The lender handles complaints under its own terms; there are no network rules | 3/3/2/2 = 10 | v1.1 |
| 8 | **Bharat Connect (BBPS)** bill payments | NPCI's bill-payment system (electricity, loan EMIs, insurance) | Has its own complaint system and clocks (⚠️ not yet researched) | 3/3/1/3 = 10 | v1.1 |
| 9 | **Bank transfers** (IMPS, NEFT, RTGS, virtual accounts) | Direct account-to-account transfers, mostly B2B | Mostly a matching problem ("whose payment is this?") rather than disputes. IMPS has an RBI T+1 rule, already in the rules table | 3/2/1/3 = 9 | v1.1 |
| 10 | **Amex, Diners and foreign cards** | Card networks with their own dispute rules, or cards issued abroad | Amex runs its own dispute process. Foreign cards follow scheme rules with longer clocks | 2/3/2/2 = 9 | v1.1 |
| — | Cash on delivery, transit cards (NCMC), UPI Lite | Not a payment rail / a separate use case / very small payments | — | — | Out of scope |

**My recommendation: add ranks 1–6 to v1.** Why it's affordable:
- The deadline engine reads clocks from the rules table, so most of the work is rule rows, synthetic cases and explainer stories, not new code.
- Estimate: about 3–4 hours (modeled).

New case types:
- **K:** net banking failed payment or delayed refund.
- **L:** wallet payment failed.
- **M:** eNACH debit after cancelling, or a wrong amount.
- **G (widened):** card e-mandates join AutoPay.
- **E and F (widened):** gain RuPay reason codes.
- **EMI flag:** on card cases, so a refund also says "cancel the EMI plan".

The golden set grows from 60 to about 72 cases, so every rail gets tested. Every new rule row keeps its ⚠️ verify flag until it's checked.

**Why this matters for positioning:** the claim becomes *"every major Indian rail: UPI, AutoPay, Reserve Pay, cards incl. RuPay, card mandates, eNACH, net banking, wallets."* That's wider than P3P's live coverage and wider than any single PSP's dispute screen for UPI, and it stays honest because each rule carries a source or a verify flag.

---

## 17. "Integration with an orchestrator, Pine Labs or Grantex": what it means, in steps

**First, the picture.**
- A merchant with three PSPs is like a house with three separate power lines.
- An **orchestrator** (Juspay Hyperswitch, Razorpay Optimizer, Cashfree FlowWise, Pine Labs Plural) is the **multi-plug strip** all three lines run through. Hyperswitch, for example, claims connectors to 200+ processors.
- "Integrating with an orchestrator" means **plugging the desk into the strip once** instead of into each PSP.
- **Grantex** is the "permission slip" system an AI agent carries. It's an open authorization protocol with open-source SDKs (Python, TypeScript, Go). Its docs name Orchestrum Technologies LLP as its owner, and Pine Labs uses it inside P3P.
- **P3P** returns a signed "verifiable receipt" for each agent payment. Its own docs say these receipts serve as proof "for audit trails, compliance, and dispute resolution."

Integration means different things at three moments:

### A. While building (now): borrow their designs, free, with no account or deal

| Step | What I do | Why it helps | Account needed? |
|---|---|---|---|
| A1 | Reshape our mock mandate to follow **Grantex's grant fields** (who the human is, which agent, what it may do, until when, revocable) and **P3P's receipt fields** (resource, amount, expiry, signature) | The agent module then reads a record that looks like what a P3P merchant actually holds. The interview line becomes "modeled on Grantex and P3P", which is honest and specific | No (public docs) |
| A2 | Use the **Grantex Python SDK** (open source) in a local test to check signatures on a sample grant, *only if it works offline*; if it needs their hosted service, I stop and ask you first | Shows the evidence pack can *verify* a real permission slip, not just display one | Only if hosted; I'll ask |
| A3 | Make our dispute API follow **Hyperswitch's four dispute actions** (fetch, accept, attach evidence, submit defence) and its common status names | If a real orchestrator is connected later, it's a small adapter, not a rewrite. It also shows platform thinking in interviews | No (public API reference) |
| A4 | Keep every connector **mock** and labeled "mock" in the UI | Honesty rule: no real PSP data | No |

### B. After building (the real product): the desk as a connector

1. The merchant opens their orchestrator dashboard (for example Hyperswitch) and creates an API key for the desk.
2. They paste it into the desk's settings.
3. The desk subscribes to **dispute webhooks** (automatic "new dispute" messages). Hyperswitch says it already turns each processor's dispute messages into one common format, and polls processors that don't send them.
4. Disputes from **every PSP behind the strip** land in one queue, each with its clock.
5. A person approves the recommended action. The desk then calls the orchestrator's "submit evidence" or "accept" action, and the orchestrator forwards it to the right PSP.
6. For agent payments: the desk fetches the **P3P receipt and Grantex audit record** for that payment ID, checks the signature, and adds it to the evidence pack.
7. **What the orchestrator doesn't give:** UPI complaints and mandate complaints. I couldn't confirm that Hyperswitch's dispute module covers UPI, and Adyen's UPI disputes work only on Adyen Direct. **That gap is the desk's job:** rail-specific clocks, mandate complaints and agent evidence on top of the orchestrator's card disputes.

### C. For marketing and selling (later, your call)

- **Listing:** publish the desk as an app or plugin in a partner's marketplace (for example the Freshworks Marketplace, which has a paid-apps program with an 80/20 revenue split in the developer's favor).
- **Partnership:** an orchestrator or Pine Labs offers the desk to its merchants. That needs a business conversation, which only you would start.
- **Content:** a case study such as "P3P receipts as chargeback evidence: a prototype". Publishing anything needs your approval.

**For your portfolio:** do A1–A4 now. Describe B as the designed integration (with a diagram and the OpenAPI file). Hold C until after your ops conversations.

---

## 18. Target merchants: India, then Chennai and Bangalore (for in-person talks)

**Who qualifies:** merchants with **recurring payments** (AutoPay, eNACH, card mandates) **and two or more PSPs**, or ones taking AI-agent payments. **Who to ask for:** the payment-operations manager, the finance or reconciliation lead, the customer-support escalations lead, or the risk-operations lead (not the founder or CTO).

**How sure each "multi-PSP" label is:**
- **Confirmed:** a public source says the merchant uses several gateways.
- **Likely:** typical for its type and size (my assumption).
- **Ask:** unknown; find out in the conversation.

Company locations and business models come from general public knowledge; check them before reaching out.

### Segments ranked (India)

| Rank | Segment | Why it fits | Rails with most complaints | Example merchants (multi-PSP label) |
|---|---|---|---|---|
| 1 | **Insurance** (premiums) | Big amounts, recurring mandates, Ombudsman exposure, several gateways for reliability | eNACH, AutoPay, card mandates, net banking | Future Generali (**confirmed**, Razorpay Optimizer case study), Star Health, Royal Sundaram, Chola MS, Acko (likely) |
| 2 | **Lenders and NBFCs** (EMI collection) | Every customer pays by mandate; wrong or after-cancellation debits are a known RBI concern | eNACH, AutoPay | CheQ (**confirmed**), Instant Mudra (**confirmed**), Cholamandalam Finance, Shriram Finance, Sundaram Finance, TVS Credit, KreditBee (likely) |
| 3 | **Subscriptions** (audio, OTT, news, edtech, fitness, SaaS) | High volume of small AutoPay debits; "charged after I cancelled" complaints | AutoPay, card mandates | Pocket FM, Cult.fit, Scaler, Unacademy, Sun NXT, The Hindu (digital), Matrimony.com, GUVI (ask) |
| 4 | **Big-ticket retail** (furniture, jewelry, electronics) | Card and EMI chargebacks, "not as described" disputes, several gateways | Cards, RuPay, card EMI, net banking | Fabindia (**confirmed**), Royaloak Furniture (**confirmed**: Easebuzz, Razorpay, Paytm), CaratLane, Vijay Sales (P3P partner) (likely) |
| 5 | **Agent-payment pilots** | The agent module's natural users | Reserve Pay, cards | Swiggy, Zomato, Zepto (Razorpay–Claude pilot); Gullak, Vijay Sales (P3P live partners) (ask) |
| 6 | **Quick commerce and food** | Huge UPI volume, refunds at scale, but usually have their own in-house tools | UPI, UDIR | Swiggy, Zepto, Licious, FreshToHome (likely; may build in-house) |

### Chennai (in-person list, ranked by fit × reachability)

| Rank | Merchant | Segment | Why talk to them |
|---|---|---|---|
| 1 | Star Health and Allied Insurance | Insurance | Large retail health insurer; premium mandates and Ombudsman complaints |
| 2 | Cholamandalam Investment & Finance / Chola MS General Insurance | Lending, insurance | EMI collection by eNACH; premiums |
| 3 | Shriram Finance, Sundaram Finance, TVS Credit | Lending | Mandate debits at scale; ops teams in Chennai |
| 4 | Royal Sundaram General Insurance | Insurance | Premiums and renewals by mandate |
| 5 | Matrimony.com (BharatMatrimony) | Subscription | Paid plans; renewal and refund complaints |
| 6 | Sun NXT, The Hindu (digital subscriptions) | Subscription | AutoPay renewals; "charged after cancel" |
| 7 | CaratLane | Big-ticket D2C | Card and EMI disputes on high-value orders |
| 8 | GUVI | Edtech | Course fees, EMI, refund requests |
| **Also (practitioners, not buyers)** | Zoho Payments, M2P Fintech, Chargebee's Chennai team | Payment companies | Ops and product people who see disputes daily: good for "is this problem real?" conversations |

**Where to meet in Chennai:**
- **PayTechTN**, a payments networking evening at StartupTN's office near Nandanam. No date was listed, so check the page.
- The **Fintech Meetup Chennai** group.
- **Decentro Talkies (Chennai edition)**: credit and NBFC focused, by approval.

### Bangalore (in-person list)

| Rank | Merchant | Segment | Why talk to them |
|---|---|---|---|
| 1 | Royaloak Furniture | Big-ticket retail | **Confirmed** multi-gateway (Easebuzz, Razorpay, Paytm): an ideal first conversation |
| 2 | CheQ | Fintech (credit-card bill pay) | **Confirmed** multi-gateway for UPI uptime |
| 3 | Acko | Insurance | Digital-first premiums and mandates |
| 4 | Pocket FM | Subscription | Very high volume of small AutoPay debits |
| 5 | Cult.fit | Subscription | Memberships, renewals, cancellations |
| 6 | KreditBee | Lending | EMI collection by mandate |
| 7 | Scaler, Unacademy | Edtech | Fees, EMI, refunds |
| 8 | Swiggy, Licious, FreshToHome | Food and quick commerce | UPI refunds at scale; Swiggy is in the agent-payment pilot |
| **Also (practitioners and channel)** | Juspay (Hyperswitch), Razorpay, Cashfree, PhonePe | Payment companies (HQ in Bangalore) | Dispute PMs and ops people: problem checks and channel conversations |

**Where to meet in Bangalore:**
- **eChai** Bengaluru Fintech Meetups (one in Jan 2026 was hosted at Cashfree).
- **Razorpay FTX** (held 12 Mar 2026; watch for 2027).
- **Adyen developer events** at its Bangalore office.
- **Decentro Talkies** (payments as a growth lever).

**Order to run the 5–10 conversations:**
1. Royaloak and CheQ (confirmed multi-gateway).
2. One insurer and one lender in Chennai (mandate pain).
3. One subscription company (AutoPay volume).
4. One practitioner at Juspay or Razorpay (to test the channel).

You contact people yourself; I never message anyone. I can draft the 6 interview questions as a one-page guide.

---

## 19. If selling inside one PSP or orchestrator: which one?

**How I ranked:**
- **Neutral-friendly:** does the partner gain when the merchant has many PSPs?
- **Reach:** how many target merchants it has.
- **Entry:** can a solo builder get in without a big deal?
- **Data:** does it expose dispute data through APIs?
- **Fills a gap:** does the desk add something it lacks?

Scores are 1–5, my judgment (modeled).

| Rank | Partner | Category | Neutral / Reach / Entry / Data / Gap = Total | Reasoning |
|---|---|---|---|---|
| **1** | **Juspay Hyperswitch** | Open orchestrator | 5/4/5/5/4 = **23** | Multi-PSP by design, and open source, so I can build against it with no deal. It already normalizes card disputes across processors. Its gap is UPI, mandate and agent evidence, exactly what the desk adds. Juspay is Bangalore-based and reachable. **Risk:** Juspay could build this itself |
| **2** | **Pine Labs P3P + Grantex** | Agent-payment layer | 3/2/5/4/5 = **19** | Best partner for the **agent module**. Its receipts and audit trail become chargeback evidence, and Grantex's SDKs are open. Reach is small today (live partners include Gullak and Vijay Sales). Pine Labs is also a PSP, so the partnership should cover agent evidence only, not the whole desk |
| **3** | **Freshworks Marketplace / Zoho Marketplace** | Helpdesk app stores | 5/3/5/2/3 = **18** | Complaints already arrive in the support desk, so the queue can live where the team works. Freshworks has an open paid-apps program; both companies started in Chennai. **Weakness:** no payment data of their own, so PSP or orchestrator connectors are still needed |
| **4** | **Chargebee** | Subscription billing | 4/3/3/3/4 = **17** | Its India stack supports UPI AutoPay and e-mandates on cards and net banking through Razorpay, Stripe and dLocal, so mandate complaints land on its merchants. I didn't confirm a partner marketplace or eNACH support |
| 5 | **Razorpay Optimizer** | PSP-run orchestrator | 2/5/2/4/2 = **15** | Its customers are multi-gateway by definition: **use it as a target list** (Fabindia, Royaloak, Future Generali, CheQ, Instant Mudra, Airtel). As a channel it's poor: Razorpay sells its own dispute tools and Agent Studio |
| 6 | **Cashfree FlowWise / Pine Labs Plural Console** | PSP-run orchestrators | 2/3/2/3/3 = **13** | FlowWise lists 11 gateways, but Cashfree's own blog says it is now prioritizing direct integrations over orchestration partnerships. Plural Console's current scale is unclear |
| 7 | GoKwik, Shopflo, Shiprocket Checkout | Checkout layers for D2C | 3/3/2/1/2 = **11** | D2C reach, but mostly a single PSP plus cash on delivery, with few disputes worth automating |
| 8 | Razorpay, Cashfree, PayU, PhonePe PG (direct) | Single PSPs | 1/5/1/3/2 = **12, ranked last** | Biggest reach, but each wants its merchants on its own dispute screen. A neutral tool works against their interest. They score above row 7 on paper, but a deal is unrealistic, so they rank last |

**If you pick one: Juspay Hyperswitch** (the desk as the UPI, mandate and agent-evidence layer on top of its card disputes). **For the agent-commerce story: Pine Labs P3P + Grantex.** For the fastest real-world test with real users: a Freshworks Marketplace app (after v1, with your approval).

---

## 20. The name: is "Fendr" strong enough? (checked 3 Dec 2026)

**Verdict: keep Fendr.** It passes on meaning, sound, legal and domains. Its two real weaknesses (spelling and a "defensive" tone) can be fixed with a tagline and a visual theme.

| Angle | Finding | Score |
|---|---|---|
| **Meaning** | A *fender* takes the hit so what it protects isn't damaged. On a car it's the panel over the wheel; on a boat it's the cushion hung between the hull and the dock, so **neither side** gets damaged. That's the desk: it sits between the merchant and the payment mess, fights what should be fought, and refunds what should be refunded | Strong |
| **Fit with what it does** | Covers the defence (evidence packs, win-chance), the guard (spend guard, autonomy gate) and the protection of the dispute ratio. Doesn't say "one queue across PSPs" or "deadlines", so the tagline must carry that | Good |
| **Tone risk** | "Fend off" can sound anti-customer, while the desk often recommends refunds. **Fix:** tagline *"Fight the bad ones. Refund the fair ones."* and a design where fair refunds visibly pass through | Fixable |
| **Sound** | Two syllables, says the same in English, Hindi and Tamil; "fender" is a familiar word in India from cars and bikes | Strong |
| **Spelling and search** | Dropped-vowel style (like Flickr, Tumblr, or Vendr, a B2B software-buying company). People may type "fender" and land on guitars, so it needs spelling out once ("F-E-N-D-R"). A searcher can own "fendr" only with consistent use | Weak spot |
| **Legal (first pass, not legal advice)** | No exact "FENDR" trademark found in US results; near ones are FENR (leather goods) and FENDWRAP. **Fender** (guitars) is a famous mark in a different industry: avoid guitar-like logos or script. **Not checked:** India's trademark registry (IP India public search, classes 9, 36 and 42). Do that before spending any money | Okay, verify India |
| **Domains** | fendr.com, fendr.app and getfendr.com taken. **fendr.in, fendr.co.in, fendr.dev, usefendr.com, fendrhq.com free.** fendr.vercel.app is taken by a small New Zealand car-discovery hobby site ("Fendr — Discover cars you love"); **fendr-desk.vercel.app and usefendr.vercel.app are free** | Good |
| **Design** | Gives a theme no competitor has: incoming disputes hit a curved fender line; weak or fraudulent claims are deflected (with their evidence shown), fair refunds pass through in a different color. Chargeflow uses flowing particles; this is the opposite motion | Strong |
| **Interview test** | "A fender takes the hit so neither side gets damaged. Fendr takes the payment-dispute hit for the merchant: it fights the ones that should be fought and refunds the fair ones, with the deadline and proof on every case." One breath, and it's true | Strong |

**Fresh alternatives, in case you want a backup** (none of these were discussed before; domains checked 3 Dec 2026):

| Name | Meaning | Free addresses | Why it's not better than Fendr |
|---|---|---|---|
| Rebut (2) | To answer a claim with evidence: exactly what a chargeback response is | rebut.in, userebut.com | Sounds combative; .com and .app taken |
| Sakshya (2) | Hindi and Sanskrit for "evidence" | usesakshya.com | Hard for non-Indian buyers to say; no .in or .app |
| Kaaval (2) | Tamil for "guard" | kaaval.app, usekaaval.com | Has a police feel; means nothing outside Tamil Nadu |
| Plea (1) | A request made in a case | useplea.com | It's the customer's side of the story, not the merchant's |
| Keel, Quell, Writ, Docket | Steady keel / calm a dispute / legal order / list of cases | All common endings taken | Taken |

**Recommended lock-in:**
- **Fendr**, tagline *"Fight the bad ones. Refund the fair ones."*
- Free address: **fendr-desk.vercel.app**.
- If you later buy a domain yourself: **fendr.in** or **usefendr.com**, after an IP India trademark search.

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
- Razorpay and Cashfree end Juspay partnerships (2025): https://www.indianstartuptimes.com/news/razorpay-and-cashfree-end-partnership-with-juspay-a-shift-towards-direct-integrations/
- Stripe acquires Recko (2021): https://inc42.com/buzz/san-francisco-based-stripe-acquires-indian-fintech-startup-recko
- Zoho Indian Merchant Payments Survey 2026: https://www.businesstoday.in/technology/artificial-intelligence/story/ai-becomes-new-battleground-for-payment-gateways-finds-zoho-survey-554307-2026-09-09
- Multi-acquirer share, quoted in Razorpay's guide: https://razorpay.com/blog/single-vs-multi-payment-gateway/
- MRC 2026 Global eCommerce Payments & Fraud Report (primary): https://info.merchantriskcouncil.org/hubfs/Documents/Report%20PDFs/Global%20Fraud%20and%20Payments%20(Reports)/2026-global-ecommerce-payments-fraud-report.pdf
- Chargeback statistics roundup (Redo, citing Stripe Sessions 2026 and Juniper/Chargeflow): https://redo.com/resources/articles/chargebacks/chargeback-statistics
- Chargebacks911 2026 field report: https://chargebacks911.com/chargeback-field-report/
- Ethoca 2025 State of Chargebacks takeaways (Justt): https://justt.ai/blog/ethocas-2025-state-of-chargebacks-report-takeaways/
- Bank account freezes hit small traders (UPI cyber fraud): https://www.theweek.in/news/biz-tech/2026/09/25/bank-account-freeze-over-upi-cyber-fraud-what-are-your-rights.html · https://www.thenewsminute.com/kerala/bank-acs-can-be-frozen-no-fault-yours-what-upi-users-learned-kerala-175940 · https://www.devdiscourse.com/article/business/3208368-garment-traders-protest-upi-payment-freeze-in-indore
- NPCI Feb 2026 chargeback addendum explainer (secondary): https://veritect.ai/digital-data-ai-law/npci-upi-chargeback-2025-26-addendum
- Razorpay merchant count, Pine Labs reach (third-party guide): https://paymentproviders.io/blog/best-payment-gateways-india
- Justt customer count (vendor claim via review site): https://www.rfp.wiki/payments-fraud/chargeback-management/justt/chargeflow

- Pine Labs P3P docs (primary; rails "currently live on UPI ReservePay and Cards"): https://www.pinelabs.com/docs/online-payments/ai/p3p/overview
- Grantex docs (primary; open SDKs, owner Orchestrum Technologies LLP): https://docs.grantex.dev
- RBI TAT circular for failed transactions, annex read 3 Dec 2026 (primary; cards CNP T+5, NACH T+1, PPI T+1; no net banking row): https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=11693&Mode=0
- NPCI NACH FAQs (primary): https://www.npci.org.in/what-we-do/nach/faqs/debit · Juspay on NACH debit disputes: https://juspay.io/in/docs/lotuspay/web/nach-debit-flow/ach-debit-dispute-resolution
- RuPay reason codes (PSP docs, secondary): https://razorpay.com/docs/payments/disputes/submit-evidence?preferred-country=IN · NPCI RuPay settlement process (primary): https://www.npci.org.in/PDF/npci/others/RuPay-Settlement-Process.pdf
- Net banking dispute route (secondary): https://www.zoho.com/payments/academy/fraud-and-risk-management/payment-disputes.html
- Hyperswitch dispute lifecycle normalization: https://hyperswitch.io/blog/how-payment-orchestration-normalizes-dispute-lifecycle-with-unification-across-stripe-adyen-and · connectors: https://docs.hyperswitch.io/explore-hyperswitch/payment-orchestration/quickstart/connectors/available-connectors
- Razorpay Optimizer (primary) and case studies naming multi-gateway merchants: https://razorpay.com/docs/payments/optimizer · Royaloak: https://razorpay.com/blog/royaloak-furniture-supercharged-its-payment-success-rate-with-razorpay-optimizer/ · Fabindia: https://razorpay.com/blog/crafting-success-with-razorpay-optimizer-fabindias-payments-success-story/ · Future Generali: https://razorpay.com/blog/future-generali-enters-a-brighter-payments-future-using-razorpay-optimizer/ · CheQ: https://razorpay.com/blog/cheq-digital-payments-using-optimizer/ · Instant Mudra: https://razorpay.com/blog/instant-mudra-rural-banking-optimizer/
- Cashfree FlowWise launch (primary): https://www.cashfree.com/news-room/cashfree-payments-launches-indias-first-self-hosted-payments-orchestration-platform-flowwise/ · shift to direct integrations: https://www.cashfree.com/blog/flowwise-cloud-native-direct-merchant-integrations/
- Pine Labs Plural launch: https://www.pinelabs.com/media-analyst/pine-labs-announces-its-foray-in-the-online-payments-space-with-the-launch-of-plural
- Chargebee India mandates (primary): https://chargebee.com/for-india · https://www.chargebee.com/docs/payments/2.0/razorpay.html
- Freshworks Paid Apps Program (primary): https://developers.freshworks.com/docs/getting-started/paid-apps-program/
- Juspay scale and funding (vendor): https://juspay.io/about.md
- Chennai D2C lists: https://inc42.com/lists/top-20-funded-d2c-startups-in-chennai-2026 · https://echai.ventures/chennai/d2c
- Events: PayTechTN https://lu.ma/hpw1ro92 · Decentro Talkies Chennai https://lu.ma/55xe7t6p · eChai Bengaluru https://echai.ventures/events/bengaluru-fintech-meetup-jan-31-2026 · Razorpay FTX https://razorpay.com/ftx/ · Adyen developer events https://luma.com/jnzdcrgt
- Name checks: trademark near-matches (FENR) https://markinton.com/trademark/fenr-99777061 ; domains checked through registry RDAP (Verisign, Google Registry, NIXI) on 3 Dec 2026

**To check before quoting in the case study:** the Chargeflow and Stripe percentages (on their live pricing pages), the Visa VAMP threshold, whether Hyperswitch's disputes module covers UPI, RuPay chargeback deadlines, Bharat Connect complaint rules, and an IP India trademark search for Fendr.
