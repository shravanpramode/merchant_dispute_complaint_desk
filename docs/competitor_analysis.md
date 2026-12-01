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

**My view:** **Fendr** fits the core promise well: *stop the bad disputes, let the fair refunds through*. That's the autonomy ladder and the honest "accept/refund" behavior in one word. It also has a free .com variant (usefendr.com). **Truce** is the calmer alternative; **Sabut** is the India-proof alternative. Final choice: yours.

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

**To check before quoting in the case study:** the Chargeflow and Stripe percentages (on their live pricing pages), the Visa VAMP threshold, and whether Hyperswitch's disputes module covers UPI.
