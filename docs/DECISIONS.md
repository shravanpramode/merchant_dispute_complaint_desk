# Decision Notes (research behind PLAN.md Part E)

Prepared 24 Nov 2026; D14 to D18 added 3 Dec 2026. This file holds the reasoning and sources for each open decision, so every choice can be explained later. Numbers are labeled **verified** (checked against the primary text), **reported** (from a cited secondary source) or **modeled** (my assumption).

> Prototype on synthetic data; no production users. Every rupee limit below is a design proposal for fictional merchants, not advice to any real business.

---

## D2. Refund approval bands

### What the desk is deciding
When the desk recommends a refund, someone must approve it before money moves (the autonomy ladder puts "trigger a refund" at **confirms first**). The question is **who approves, by amount**, and above what amount the desk is not allowed to act at all (**never**).

### What the research found
| Evidence | What it says | Label |
|---|---|---|
| RBI customer liability circular, RBI/2017-18/15, 6 Jul 2017 | Banks cap a customer's loss on an unauthorized electronic payment at **₹5,000** (basic accounts), **₹10,000** (most savings accounts and cards up to ₹5 lakh limit) or **₹25,000** (other current accounts, cards above ₹5 lakh). Zero liability if reported within 3 working days. The regulator itself treats these three amounts as risk tiers. | verified |
| NPCI UPI Circle | A person can fully delegate UPI payments up to **₹5,000 per payment**. NPCI treats ₹5,000 as a safe "act without asking" ceiling. | verified (NPCI press release) |
| UPI AutoPay without extra authentication | Up to **₹15,000** per debit (₹1 lakh for insurance, mutual funds, card bills). | reported, ⚠️ verify |
| UPI per-payment limit for most merchant payments | **₹1 lakh** standard (some categories higher). | reported, ⚠️ verify |
| Worldline India Digital Payments Report, calendar 2025 | Average UPI merchant payment (P2M) ticket **₹592**; all UPI ₹1,314. | reported |
| Checkout.com dashboard "refund approval rules" | A PSP lets merchants set an amount threshold; any refund at or above it needs an approver, and **a user cannot approve their own request**. Requests expire after a week. | reported (PSP docs) |
| Support refund-matrix guides (eesel.ai and others) | Common pattern: agents approve small refunds, team leads a middle band, managers or finance the large or off-policy ones. **Don't set the first threshold too low**: a manager's time on a tiny refund costs more than the refund. | reported (vendor blogs) |
| Mastercard and Javelin, "true cost of a chargeback" (2025–26) | Merchants spend about **US$82 in internal cost per chargeback** (global average, US-weighted). | reported |

### Proposed bands (modeled; set per merchant in `policy/autonomy.yaml`)
| Band | Refund amount per case | Who approves | Why this line |
|---|---|---|---|
| R1 | up to ₹5,000 | Any ops agent, one click (not the person who raised it) | Covers about 8× the average UPI merchant payment, so nearly all everyday orders. Matches RBI's lowest liability tier and NPCI's UPI Circle delegation ceiling. |
| R2 | ₹5,001 to ₹25,000 | Team lead | Up to RBI's highest liability tier. Includes AutoPay's ₹15,000 and Reserve Pay's ₹10,000 limits, so most mandate complaints land here. |
| R3 | ₹25,001 to ₹1,00,000 | Two people (maker-checker: ops lead plus finance or risk) | Electronics-sized orders. The two-person check is standard for higher-value money movement. ₹1 lakh is the usual UPI per-payment ceiling. |
| R4 | above ₹1,00,000 | **Never** through the desk | The desk builds the evidence pack and hands the case to finance outside the desk. |

**Rules that apply at every amount (enforced in code):**
1. No self-approval: the requester can never approve their own refund (the Checkout.com pattern).
2. Fraud-lane cases (type D) never get a refund decision from the desk; they go to the risk team.
3. A refund can never exceed the captured amount minus earlier refunds, and repeat clicks are blocked by an idempotency key (a unique request ID that stops one refund being paid twice).
4. Repeat-refund check: more than 2 refunds to the same customer token within 30 days moves the case up one band (modeled).
5. Daily cap per approver of ₹2,00,000 (modeled); beyond it, the case escalates.

**Accept-or-fight floor (modeled):** for a card chargeback, the desk compares *(chance of winning × amount)* against an assumed handling cost of ₹750 per case (about one hour of an ops analyst's time, an India assumption, much lower than the US$82 global figure). Below that line it recommends ACCEPT, unless the case looks like abuse. Win chances per case type start as assumptions and get replaced by measured rates on synthetic data.

**What this changes from the first draft:** the earlier D2 said "never above ₹25,000". That would block normal refunds for the electronics merchant persona. Four bands let the demo show single approval, team-lead approval and maker-checker.

**Later, not in the MVP:** an "acts alone" auto-refund band (for example up to ₹500) could unlock only after the eval scorecard proves the recommendation is reliable. That is the "graduation" idea in the PRD.

---

## D4. Card dispute deadlines (researched and verified)

### Verified against Visa's own rules
Source: *Visa Core Rules and Visa Product and Service Rules*, edition 24 October 2026 (the public rulebook, 936 pages), chapter 11.

| Step | Visa time limit | Where |
|---|---|---|
| Customer's bank raises a 10.4 card-absent fraud dispute | 120 calendar days from the transaction processing date | ID# 0030255 |
| Customer's bank raises a 13.3 not-as-described dispute | 120 days from processing date or from receipt of goods/services (max 540); must first wait 15 days after the return or cancellation | ID# 0030328 |
| Merchant's bank (acquirer) answers a category 12 or 13 dispute with evidence ("Dispute Response") | **30 calendar days** from the dispute processing date | Table 11-3 |
| Fraud and authorization disputes (categories 10 and 11) | No Dispute Response step. The acquirer answers with a **pre-arbitration attempt within 30 calendar days** of the dispute processing date; the issuer then has 30 days; arbitration within 10 days | Table 11-2 |
| Day counting | The processing date of the earlier event does not count as a day | ID# 0030211 |

### Mastercard (checked against the guide saved in docs/sources)
Source: *Mastercard Chargeback Guide*, 13 December 2018 edition. This is the copy served at Mastercard's public URL; a newer edition may exist and may differ.
- 4837 No Cardholder Authorization: issuer chargeback within **120 calendar days**.
- 4853 Cardholder Dispute: issuer chargeback within **120 calendar days** (with variants, for example from the expected delivery date, max 540).
- Merchant side (acquirer "second presentment"): within **45 calendar days of the chargeback settlement date**.
- Issuer's next round (arbitration chargeback): within 45 calendar days of the second presentment settlement date.

Status: ✅ for the 2018 edition, ⚠️ recheck if a newer edition is found. **RuPay** (India's domestic card network) is not researched yet; it stays ⚠️ and uses the PSP notice only.

### Why the PSP notice still governs
The 30 days belong to the acquirer, not the merchant. The acquirer needs time to review, so the PSP gives the merchant a shorter window. Adyen's published timeframes give merchants **9 or 18 days** for Visa disputes and 40 for Mastercard. Razorpay shows a per-dispute deadline and, for some international stages, as little as T+2 business days.

### Decision
1. The governing clock for a card case is the **respond-by date on the PSP notice** (stored per case, never computed by the AI).
2. Code also checks that date against the **network outer limit** (Visa: 30 days, verified; Mastercard: 45 days, verified against the 2018 edition). If the notice date is later than the network limit, or missing, the case is flagged red for a human. The desk never guesses a deadline.
3. Each fictional PSP in the synthetic data gets a contract SLA (for example 7 or 10 days), labeled **modeled**.
4. New finding for the agent module: Visa's Compelling Evidence rules for 10.4 now accept a matching **login ID at an agentic payment provider** as one of the matching data points. The evidence builder will capture the agent platform login ID for agent payments. (This is the 24 Oct 2026 text; it partly answers the "agent traffic lacks matching device data" problem.)
5. Visa rule 4.1.23.10 (cardholder responsible for an agentic payment provider's actions) and 4.1.23.11 (Visa can disqualify a provider) are now **verified**. Section 11 has no separate dispute condition for agent payments.

---

## D7. Comparing AI models

**Where it sits in the flow:** the triage agent step: read the complaint, classify the case, call the tools, draft the evidence pack and explanation. Code still sets clocks and permissions, so a weaker model can be wrong about wording or category, never about a deadline.

**What it is:** an offline bench test. Every model answers the same golden-set cases (about 80), and we score accuracy, cost per case and time per case. It is **not an A/B test**: an A/B test splits real users between two versions and watches what they do. We have no users. The metrics module includes one written A/B design for the future (for example, AI-drafted evidence pack versus manual drafting, measured on time to respond and win rate).

**Price per million tokens (Anthropic list price, Nov 2026):**

| Model | Input | Output | Modeled cost per case (≈20k input, 3k output) | 60 cases |
|---|---|---|---|---|
| Claude Haiku 5.5 | $0.10 | $0.50 | ≈ $0.004 | ≈ $0.25 |
| Claude Sonnet 5.5 | $2.00 | $10.00 | ≈ $0.07 | ≈ $4.20 |
| Claude Opus 5.5 | $4.00 | $20.00 | ≈ $0.14 | ≈ $8.40 (or ≈ $2.80 on a 20-case slice) |

**Options:**
- A. Haiku 5.5 vs Sonnet 5.5 only.
- B. **Haiku 5.5 vs Sonnet 5.5 on all 60, plus Opus 5.5 on a 20-case slice as the quality ceiling; code written so another vendor's model can be plugged in later.** (Recommended)
- C. B plus Google Gemini and OpenAI GPT now. It needs two more API keys and accounts (Gemini has a free tier; OpenAI needs prepaid credit), and each vendor handles tool calls differently, so about 2 extra hours.

**Routing rule (decided after the comparison):** easy, rules-heavy types (A, B, J) go to the cheapest model that matches the strong model's accuracy on them; ambiguous types (C, D, I) go to the stronger model. The real rule comes from measured numbers on Day 2.

---

## D8 and D9. Retrieval, UI, database and hosting

### What the HelloPM guides recommend
- **Retrieval:** hybrid search, scored as 0.7 × meaning match (embeddings) + 0.3 × keyword match. Chunks of 500 characters with 100 overlapping. Top 3–5 chunks. "Answer only from context". Forced citations. A confidence label (Explicit / Implied / Not found). Low temperature for factual work.
- **Shipping:** success means a deployed product with a **public URL**, a **separate landing page**, deployed on **Vercel**. Add a **Supabase** database once you need to store data.

### D8 options (retrieval comparison)
| Option | What it compares | Cost |
|---|---|---|
| A | Keyword (BM25) vs tree-style | Nothing extra |
| B | HelloPM hybrid vs tree-style | One-time download of a small free embedding model (about 130 MB) |
| **C (recommended)** | **Three-way: keyword only (the baseline) vs HelloPM hybrid (the industry standard) vs tree-style (reasoning over the document's table of contents; the newer "vectorless" approach)** | Same as B |

Embeddings run locally with an open-source model, so there is no new account and no cost. Anthropic does not sell its own embedding model, and its recommended partner (Voyage AI) would need a new account.

### D9 options (UI, database, hosting)
Streamlit cannot run properly on Vercel. It keeps one live connection open for the whole visit, and Vercel closes such connections when a function reaches its time limit; Python WebSockets on Vercel are still in beta. Vercel also has no lasting disk, so SQLite cannot save approvals there. That is why Supabase matters for hosting.

| Option | UI | Database | Hosting | Trade-off |
|---|---|---|---|---|
| A | Streamlit | SQLite | Streamlit Community Cloud | Fastest build. The app sleeps when idle (slow first load), looks like a data tool, and is acceptable but clumsy on phones. Doesn't use Vercel or Supabase. |
| **B (recommended)** | **Next.js + Tailwind (React web app, mobile-first), with a separate landing page** | **SQLite locally for tests and evals; Supabase Postgres for the hosted demo** | **Vercel for both the web app and the FastAPI backend** | Always-on public link that works well on phone, tablet and desktop; matches the HelloPM shipping checklist and the tools already used for Glosilex. Costs about 3–4 more build hours and has more parts to set up. |
| C | Streamlit for internal pages and Next.js for the public demo | Both | Both | Two UIs to maintain; not worth it in two days. |

**Hosted demo safety (applies to B):** the public site runs in **replay mode** by default, showing saved AI results from eval runs, so strangers cannot spend Anthropic credit. A live AI run needs a demo passcode, and a "reset demo data" button restores the synthetic data. No login for the MVP, following the guide's "no auth for first version".

---

## D12. Calendar days and holidays (plain explanation)

- A **calendar day** counts every day, Sundays and holidays included. A **working day** skips them.
- The rules we use are written in calendar days. RBI's TAT circular says "T is the day of transaction and refers to the calendar date", and Visa's limits say "calendar days". So T+5 for a UPI payment made on Friday 25 Dec 2026 means Wednesday 30 Dec, even with Christmas and a weekend in between.
- One rule we cite uses **working days**: RBI's customer-liability circular (3 and 7 working days, 10 working days for the shadow credit). It belongs to the bank's fraud process, and the desk only routes fraud cases to the risk team, so the desk shows it for information without running a clock on it.
- **IST** (India Standard Time) means a payment at 11:30 pm counts as that day, never as the next day in another time zone.
- **Not modeled yet:** bank holiday calendars, which differ by state. Any clock that would need them carries a ⚠️ note.

---

## D13. Spending limit (plain explanation)

Using the Claude API is pay-as-you-go: each call costs a small amount based on the length of the question and the answer (see D7). A spending limit works like a prepaid recharge with a cap. In the Anthropic Console you add some credit, set a monthly limit and turn on an email alert. If the limit is reached, calls stop working, so a bug that loops can never run up a surprise bill.

- **Suggested:** US$20 monthly limit, alert at US$10.
- **Modeled spend for the whole sprint:** about US$8–15. Most of it goes to the Day 2 model comparison and the judge, plus a few re-runs.
- The desk also records the cost of every AI call, so the scorecard shows **measured** cost per case.
- Only you set this up in the Console; I never handle payment details.

## D14 to D18. Decisions made 1 to 3 Dec 2026 (plain explanation)

### D14. Name: Fendr
- **Decided:** Fendr, with the tagline "Fight the bad ones. Refund the fair ones."
- **Why:** a fender takes the hit so neither side is damaged, which is what the desk does between the merchant, the customer and the payment mess. It is two syllables and sounds the same in English, Hindi and Tamil.
- **Fixes for its weaknesses:** the tagline offsets the "defensive" tone; the design shows fair refunds passing through.
- **Still to do (your action):** an IP India trademark search before buying a domain. fendr.vercel.app is taken, so use fendr-desk.vercel.app.
- Full check: [competitor_analysis.md](competitor_analysis.md) section 20.

### D15. Six more payment types in v1
- **Approved 3 Dec:** RuPay cards, card e-mandates (saved-card subscriptions), eNACH (bank-account auto-debit), net banking, wallets, and a card EMI flag. Pine Labs' P3P docs list these as live or on its roadmap, and merchants already see them.
- **Built as:** case types K (net banking), L (wallet) and M (eNACH). RuPay and the EMI flag sit inside E and F, and card e-mandates inside G.
- **Honest gaps:**
  - RBI's failed-payment rules have no net banking row, so T+5 is a working assumption (⚠️ verify).
  - RuPay reason codes and deadlines are not yet checked, so the desk shows the PSP's label instead of a code.
  - The eNACH merchant answer window (3 days) is modeled.

### D16. Borrowed features, built
- **Approved 1 Dec, built 3 Dec:**
  - win-chance score (modeled from the evidence checklist, not trained on outcomes);
  - pre-dispute alerts (new type N);
  - a "don't recognize this charge" check that shows the statement name;
  - mock connectors (order system, courier, helpdesk);
  - one reason-code list with each PSP's own label;
  - the approval queue.
- **Pre-dispute alert:** some card banks warn the merchant before filing a chargeback. A refund at that stage closes it, and it never counts toward the merchant's dispute ratio. The 1-day window is a working assumption (⚠️ verify).

### D17. A free code pre-sort before the AI
- **Problem:** the AI triage costs money per case, so until it ran, the queue had no types and no deadlines.
- **Decision:** a code pre-sort reads the structured fields that a PSP or bank already sends (source, rail, reason code, complaint type, mandate type) and picks a type. The deadline engine then computes the clock. When the AI runs, its answer replaces the pre-sort, and any disagreement is a signal for a person.
- **Finding (measured, 3 Dec, on synthetic data):** the pre-sort matches the generator's answer key on 178 of 178 cases. This does not show the pre-sort is good. It shows the **synthetic data is too easy**: every case carries its type in a structured field.
- **Consequence:** the golden set needs harder cases (free text only, a wrong or missing reason code, conflicting records). Otherwise the eval cannot show what the AI adds over plain code.
- **Approved (4 Dec 2026):** a golden set of about 80 (60 + 4 each for K, L, M, N + about 8 hard free-text cases).

### D18. n8n intake agent (W1): you build it
- **Changed 3 Dec at your request:** you build W1 yourself, as practice, from [practice/n8n_intake_agent.md](practice/n8n_intake_agent.md). The API side (`POST /v1/cases` with an Idempotency-Key) is built and tested.
- A matching Postman guide is in [practice/postman_api.md](practice/postman_api.md).

### Build-level choices made on 3 Dec (no decision needed from you; listed so you can explain them)
- **Every API path under `/v1`:** a version number lets the API change later without breaking callers. Old paths still work.
- **The web app reaches the API through a Next.js rewrite** (`/api/desk/...` forwards to FastAPI's `/v1/...`). The browser talks to one address, so there is no cross-site setup, and the API address lives in one setting (`DESK_API_URL`).
- **Approved actions are simulated:**
  - a refund writes a record with a `SIM-` reference;
  - a dispute reply is marked submitted;
  - a customer message is marked ready, not sent.
- **Spend-guard receipts:** when the guard decides, it issues a signed receipt (mock signature), modeled on the signed receipts that agent-payment protocols describe. The field names are ours, not Grantex's or P3P's.

---

## D19. The name stays Fendr (decided 8 Dec 2026)

**Decision:** keep "Fendr".

**Alternatives considered:** GetPay, Repay, Payback and about 20 other names.

**Why:**
- **"Get the money back" names describe only one of Fendr's jobs:** fighting false chargebacks. In most of Fendr's cases (failed UPI payments, genuine complaints), it's the *customer* who gets money back. So those names would sound like a shopper's refund app. They would also squeeze Fendr into the crowded card-chargeback niche.
- **"Fendr" says "defend the merchant"**, which fits the product. It is already built into the website and documents.
- **The suggested names are taken:**
  - Repay: a payments company listed on Nasdaq.
  - PAYBACK: an Indian loyalty program.
  - Getepay: an Indian payment gateway, too close to GetPay.
  - Recoup: a Shopify chargeback app, in Fendr's own space.

**Still to check before any real launch:** an India trademark search and the domain. A packaging startup called FENDR exists, and "Vendr" and "Fender" sound close. That is fine for a portfolio prototype.

---

## D20. The logo dot is amber, and the brand kit is rebuilt in code (decided 9 Dec 2026)

**Decision:**
- The logo's wheel (the dot) is snag amber `#A8481A`, in every two-color version. One-color versions stay all black or all white.
- Recraft's files are drafts. The kit people use (`design/brand/kit/`) is rebuilt by `design/brand/tools/build_kit.py`: exact brand colors, a true-circle dot, cleaned icons, and every image with words on it laid out with the real logo file and the real fonts.

**Why:**
- **The shape is a car's fenders over a wheel**, and "fender" began as a short form of "defender". A fender takes the road's hits so the car keeps moving; Fendr takes the disputes so the merchant's payments keep moving. The two bars double as the two rails, UPI and cards.
- **An amber wheel** gives amber, the rarest brand color, one fixed meaning: the payment at stake.
- **On light backgrounds the wordmark is sage 600 `#617760`**, not plain sage: plain sage measures 2.4:1 on paper and looks washed out; sage 600 measures 4.5:1. An all-ink version stays for documents and print.
- **AI image tools drift and misspell.** Recraft's files used `#0A0A0A` instead of ink, its LinkedIn post misspelled "complaints" and "chargebacks", and its guidelines sheet showed the wrong color shares, even though its own summary said the text was exact. Rebuilding from code makes every color and word checkable.
- Recraft stays the right tool for drawing (icons, illustrations, the hero), which code can't do well.

---

## Sources
- Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026: https://usa.visa.com/dam/VCOM/download/about-visa/visa-rules-public.pdf
- Adyen, dispute timeframes: https://docs.adyen.com/risk-management/understanding-disputes/dispute-timeframes
- Razorpay disputes docs and dispute guide: https://razorpay.com/docs/payments/disputes/ and https://razorpay.com/dispute-guide/
- Mastercard Chargeback Guide (blocked for automated reading; manual download pending): https://www.mastercard.us/content/dam/mccom/en-us/documents/rules/chargeback-guide.pdf
- Chargebacks911, Mastercard chargeback time limits (reported): https://chargebacks911.com/mastercard-chargeback-time-limit/
- RBI, Limiting Liability of Customers in Unauthorised Electronic Banking Transactions, 6 Jul 2017: https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=11040&Mode=0
- RBI, TAT for failed transactions, 20 Sep 2019: https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=11693
- Worldline, India Digital Payments Report, calendar 2025 in review: https://worldline.com/en-in/home/main-navigation/resources/reports-and-insights/2025/india-digital-payment-report-calendar-year-2025-in-review
- Checkout.com, configure account rules (refund approvals): https://www.checkout.com/docs/business-operations/use-the-dashboard/configure-account-rules
- eesel.ai, support refund approval matrix: https://www.eesel.ai/blog/support-refund-approval-matrix
- Mastercard, "What's the true cost of a chargeback in 2025": https://mastercard.com/us/en/news-and-trends/Insights/2025/what-s-the-true-cost-of-a-chargeback-in-2025.html
- Vercel, WebSocket support for Python Functions: https://vercel.com/changelog/websocket-support-is-now-available-for-python-functions ; FastAPI on Vercel: https://vercel.com/docs/frameworks/backend/fastapi
- HelloPM Building Guide and Concept Guide (course material, private; not in the repo)
