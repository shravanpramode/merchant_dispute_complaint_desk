# Fendr website: what Chargeflow and Signifyd show, and what Fendr's pilot site will include

> Fendr is a prototype on synthetic data, with no production users. The site must say so. Every number on it is labeled **measured** (from this project's own runs on synthetic data), **reported** (from a cited source) or **modeled** (an assumption). Anything that isn't ready yet appears as a clearly marked placeholder, never as a fake.

Pages read on 4 Dec 2026:
- **chargeflow.io:** home, pricing, automation, insights, chargeback alerts, integrations, security, case studies, about.
- **signifyd.com:** home, chargeback recovery, pricing (FAQ), customers, partner program, about, platform overview, payment-provider platform, resource center.

---

## 1. Chargeflow: sections by page

| Page | Sections, in order |
|---|---|
| **Home** | 1. Hero: "the AI Chargeback Platform", promise (cut disputes 90%), review count, "trusted by 20,000+" logo strip · 2. Platform overview ("ChargebackOS": prevent / alerts / automation / insights tabs) · 3. Automation benefits grid (fully automated, 100+ integrations, success pricing, multi-store) plus small feature tiles (quick start, ROI guarantee, 100% submission rate, delay for review, inquiry automation) · 4. AI section: win rate, "constantly improving", personalized evidence, 1,000+ data points, industry models, domain experts · 5. Big-number band ($200M recovered, 20K merchants, 90 countries) · 6. Prevention / alerts benefits (avoid VAMP, no dispute fee) · 7. Insights preview ("crystal ball": ratio warning, AI recommendations) · 8. Integrations logo wall (payments, e-commerce, subscriptions, helpdesks) · 9. Security ("Secure by Design": encryption, SOC 2, pen tests) · 10. Customer results cards (named brands with numbers) · 11. "Solving problems for every team" (finance, operations, fraud) · 12. Final CTA (4X ROI guarantee) · footer |
| **Pricing** | Four plans side by side (Insights free, Prevent per scanned transaction, Automation 25% per recovered chargeback, Alerts per alert) with 6 feature bullets each · Enterprise block · FAQ |
| **Automation** | Hero with a live "recovered" counter and floating reason codes (10.4, 4837…) · benefit grid · **How it works in 4 steps** (received → data collection → evidence submission → won) · AI engine features · domain-experts tiles |
| **Insights** | Free dashboard hero · metric catalog (ratio, win-rate trends, abusing customers, disputed products, forecast, pipeline, fraud, by processor, by card scheme, benchmarking "coming soon") · "talk with your data" chat examples · monitoring-program (VAMP) warning section · report summaries |
| **Alerts** | Hero (deflect before filing) · controls (target dispute rate, budget cap, transparency) · advantage grid (any processor, refund within 24 h, guarantee, no dispute fee) |
| **Integrations** | Featured platforms · payment platforms grid · e-commerce · subscriptions · customer communication (helpdesks) |
| **Security** | Data protection, encryption, compliance (SOC 2, GDPR), MFA, pen testing, OAuth, 24/7 monitoring, staff training |
| **Case studies** | Logo strip · headline stats · filterable case-study grid (by company size, vertical) |
| **About** | Founder story ("from the trenches of our own online business") · mission · vision · values · why choose us · join CTA |
| **Also** (from nav and footer) | Blog, reason-code guides, comparison pages (vs Justt and others), calculators, partners, careers |

## 2. Signifyd: sections by page

| Page | Sections, in order |
|---|---|
| **Home** | 1. Hero: one bold claim ("Commerce runs on our decisions") over a motion video · 2. **Problem framing:** four costs of wrong decisions (false declines, ops cost, VIP friction, chargebacks) · 3. "One platform. Every decision. Guaranteed." · 4. **Lifecycle walk-through** with a video per stage (session → account → purchase → returns) · 5. Testimonial carousel (named people at named brands) · 6. "Real numbers. Real guarantee." Three customer result stats · 7. Data-moat band (950M identities, 15 years) · 8. Closing promise ("Every decision clear… we cover it") with a globe animation · 9. Report or tracker promo · footer |
| **Chargeback recovery** | Hero · problem in dollars ($15B leakage) · four benefits (automate representment, win more, lower rate, monitor) · testimonials · deep-dive features (integrate, intent intelligence, fight the bad / honor the good, track win rates) · data depth · cross-sell |
| **Platform overview** | Product modules · **UI tour** (Agent Console: why each decision was made; Decision Center: merchant policies; Insights Reporting) · network data coverage · integrations · quote |
| **Payment providers** | Same platform reframed for PSPs (risk decisioning, regulation handling, auth rates, guarantees, recovery) |
| **Pricing** | No public prices: "contact us", results stories, **FAQ** (how it integrates: plugins, payment connectors, REST API, webhooks, SDKs) |
| **Customers** | Analyst badge · hero quote · quote wall |
| **Partners** | Featured partner quotes · three partner types (platforms, financial institutions, agencies) |
| **About** | Mission · quotes · company stats · history · investors |
| **Resources** | Reports (State of Fraud), checklists, agentic-commerce paper, case studies |

## 3. What they both do that works (the patterns worth borrowing)

1. **One sharp claim in the hero**, then the problem in money terms before the product.
2. **A step-by-step "how it works"** that follows the money (Chargeflow's 4 steps; Signifyd's lifecycle).
3. **Show the product's UI**, especially *why* a decision was made (Signifyd's Agent Console is the closest thing to Fendr's case page).
4. **Proof:** big numbers, then customer stories, then logos.
5. **Integrations as a reassurance wall:** "it plugs into what you already use".
6. **Security and compliance as its own section.**
7. **Role-based value** (finance, operations, fraud).
8. **Ratio monitoring** (Visa's VAMP and Mastercard's ECM thresholds) as a fear-and-relief section.
9. **Pricing that sounds low-risk** (free tier, pay on results), with an FAQ.
10. **A closing promise and CTA.**

What neither does, and Fendr can: **UPI** (and eNACH, net banking, wallets), **India's deadline rules with citations**, **provider-neutral across PSPs**, **evidence from AI-agent payments**, and **honest, visible limits on what the AI may do**.

---

## 4. Relevance for Fendr, and the data behind each section

Legend:
- ✅ **real data ready:** content exists in the project now;
- 🟡 **partly ready:** structure plus real content, some figures modeled;
- ⬜ **placeholder:** the section is kept, visibly marked "placeholder", until real data exists.

| # | Section | From | Needed for Fendr? | What goes in it | Data |
|---|---|---|---|---|---|
| 1 | Hero with one sharp claim + live, generative visual | Both | **Yes** | "Fight the bad ones. Refund the fair ones." Provider-neutral desk for UPI and card disputes. CTA: **Open the live demo** (the working desk) and **Become a design partner** | ✅ |
| 2 | Honesty strip under the hero | Neither | **Yes (required)** | "Prototype on synthetic data; no production users. No real money moves." | ✅ |
| 3 | Logo strip "Trusted by…" | Both | Yes, as placeholder | Empty partner tiles: *"Design-partner slot open"*. No invented brands. | ⬜ |
| 4 | Problem in money and time | Signifyd | **Yes** | The **reported** facts with sources: UPI 21.6 billion transactions in Dec 2025; RBI Ombudsman 13.34 lakh complaints in FY25; ₹100/day compensation after the TAT deadline; consumer-court cases (₹10,000 debit → ₹59,600 payout); Checkout.com: 25% of consumers would stop using an agent if a purchase were hard to dispute | ✅ reported |
| 5 | How it works (follow the money) | Both | **Yes** | 6 steps: arrives → sorted → clock starts (cited) → evidence pack → recommend → autonomy gate. Animated as the scroll moment | ✅ |
| 6 | Rails coverage (what Fendr covers) | Neither (Fendr's edge) | **Yes** | UPI (P2M, P2P, UDIR, AutoPay, Reserve Pay), cards (Visa, Mastercard, RuPay, e-mandates, EMI), eNACH, net banking, wallets, pre-dispute alerts: 16 case types | ✅ |
| 7 | Deadline engine with citations | Chargeflow's "100% submission rate", but sharper | **Yes** | The rule table with sources and ⚠️ verify flags: "code computes every clock; the AI never does" | ✅ (36 rules: 17 checked, 16 verify, 3 policy) |
| 8 | **Agent-payment evidence** | Signifyd's agentic angle | **Yes, the signature section** | Mandate → spend guard (7 checks) → signed receipt → hash-chained log → evidence when the agent goes wrong. The real C-0065 example (agent paid outside the mandate) | ✅ |
| 9 | Autonomy ladder (acts alone / confirms first / never) | Signifyd's "decision clarity" | **Yes** | The three levels, the approval bands (R1 to R3), no self-approval, the never-list | ✅ |
| 10 | Product UI tour | Signifyd's Agent Console | **Yes** | Queue, case page (clock + evidence + win-chance + reasons), approvals. Real screens from the working desk | ✅ |
| 11 | Big-number band | Both | **Yes, honestly relabeled** | **Measured on synthetic data:** 178 cases across 16 types; code pre-sort matches the answer key 178/178; 46 automated checks pass; ₹0 real money moved. Golden-set scorecard: placeholder until Day 2 | 🟡 |
| 12 | Eval scorecard (public) | Neither | **Yes** | Correct deadline %, refusal %, type accuracy, cost per case: *"Scorecard publishes after the golden-set run (about 80 cases)"* | ⬜ |
| 13 | Results / case studies | Both | Yes, two kinds | (a) **Worked examples on synthetic cases**, each clearly labeled synthetic. (b) **Customer stories**: placeholder cards, *"Pilot results will appear here"* | 🟡 / ⬜ |
| 14 | Testimonials | Both | Yes, as placeholder | *"Quotes from payment-operations practitioners will appear here after interviews (0 of 5–10 so far)."* No invented quotes. | ⬜ |
| 15 | Integrations wall | Both | **Yes, honest version** | **Built:** REST API (`/v1`), signed PSP webhooks, idempotent intake, MCP server, n8n workflows, Postman collection, OpenAPI. **Planned:** PSP connectors, order systems, couriers, helpdesks, shown as categories, not logos (no real brands implied as partners) | 🟡 |
| 16 | Ratio monitoring (VAMP / ECM) | Chargeflow | **Yes** | Dispute-ratio gauge concept with the 1.5% thresholds (reported, ⚠️ verify). "Coming in the metrics module" | 🟡 |
| 17 | Pre-dispute alerts | Chargeflow | **Yes** | Type N handling: refund or inform before a chargeback is filed (deadline rule ⚠️ verify) | ✅ |
| 18 | Roles | Chargeflow | **Yes** | Ops (one queue, every PSP), finance (no unapproved money moves, approval limits), risk (fraud claims routed, never decided), support (status answers) | ✅ |
| 19 | Security and compliance by design | Both | **Yes, honest version** | Tokens only (no card numbers); data minimization (DPDP Act); retention rule; hash-chained audit log; signed webhooks; mock-signed mandates. Certifications: *"none yet; prototype"* | ✅ |
| 20 | Pricing | Both | Yes, as structure + placeholder | Three tiers: **Sandbox** (free, synthetic data, available now), **Design partner** (free pilot), **Growth** (pricing set after pilot conversations, *modeled*: per resolved case). FAQ | 🟡 |
| 21 | FAQ | Signifyd (pricing page) | **Yes** | Is it live? Which PSPs? Does AI move money? How are deadlines checked? What about fraud claims? Where is data stored? | ✅ |
| 22 | Competitor honesty ("what exists") | Chargeflow has comparison pages | **Yes** | Adyen (UPI disputes for its own merchants), Pine Labs Grantex (P3P audit trails), card tools (Chargeflow, Justt, Forter) without UPI → Fendr: provider-neutral, UPI + cards, agent evidence | ✅ reported |
| 23 | Resources | Both | Yes, small | Rules library, reason-code table, "How Fendr uses agents and APIs", API docs. Blog: placeholder | 🟡 |
| 24 | About / why Fendr exists | Both | **Yes, short** | Mission, the problem, the honesty line. Team: placeholder or founder name (see open question 1) | 🟡 |
| 25 | Final CTA + footer | Both | **Yes** | Open the live demo · Become a design partner (contact placeholder) · honesty line in the footer | ✅ / ⬜ contact |
| — | Partner program | Signifyd | **Later** | For PSPs and orchestrators: placeholder line in the footer only | ⬜ |
| — | Customer review count, analyst badges, investors | Both | **No** | Would be fake. Skipped. | — |
| — | Financial guarantee | Signifyd | **No** | Fendr doesn't take liability; promising it would mislead. | — |
| — | Global network data stats | Both | **No** | Fendr has no network. | — |
| — | Careers | Both | **No** | Not relevant to a prototype. | — |

---

## 5. Pilot sitemap

| Page | Address | Sections (numbers from the table above) |
|---|---|---|
| **Home** | `/` | 1, 2, 3, 4, 5 (3D scroll moment), 8 (teaser), 6, 11, 13, 14, 22, 25 |
| **Product** | `/product` | 5 in detail, 7, 9, 10, 17, 16, 18 |
| **Agent payments** | `/agent-payments` | 8 in full (mandate → guard → receipt → evidence), C-0065 walk-through, why it matters (reported stats), what's not decided yet (liability) |
| **Pricing** | `/pricing` | 20, 21 |
| **Trust** | `/trust` | 19, 12 (scorecard placeholder), 2, how AI is limited (9) |
| **Developers** | `/developers` | 15, API endpoints, webhooks, MCP, links to `/docs` and the practice guides |
| **About** | `/about` | 24, 23, contact placeholder |
| **The desk** (exists) | `/desk/…` | The working prototype, unchanged |

**Stays calm:** pricing, trust and developer pages get no 3D or heavy motion, so they stay easy to read. The generative art and 3D moment live on the home and agent-payments pages only, and all motion respects the visitor's reduce-motion setting.

## 6. Visual direction (to be set with the three skills)

- **Not** the AI-slop defaults: no purple gradient, no centered-everything hero, no row of three identical icon cards.
- Fendr's existing brand stays (ink, paper, "fight" amber, "refund" green; Space Grotesk + Inter + JetBrains Mono), unless Taste Skill's classification argues for a change. Any change will be explained.
- **Generative hero** (algorithmic art): *"the paper trail"*: thousands of thin payment flows, each a line travelling between rails. Most run clean; a few snag (a failed or disputed payment) and are caught and re-routed. Seeded, so the artwork is repeatable.
- **3D scroll moment** (Meng To skills): the evidence pack assembling itself (mandate, cart, order, delivery, timeline) as you scroll, then the autonomy gate deciding: acts alone / confirms / never.

## 7. Open questions for you

1. **Founder name on the About page:** show "Built by Shravan Pramode" or keep the team as a placeholder? Default: your name only, with no resume details.
2. **Contact for design partners:** a real email address, or a placeholder (`pilot@fendr.example`) until you decide? Default: placeholder. The form won't send anything anywhere.

## 8. What was built (5 Dec 2026)

The pilot website is a plain static site in `site/`: HTML, CSS and a little JavaScript, no build step. It is separate from the working desk app in `web/`.

**How to open it:** double-click `site/index.html`, or serve the folder so links behave like a real site:

```powershell
.venv\Scripts\python -m http.server 4321 --directory site
```

Then open http://localhost:4321.

**Pages:** Home, Product, Agent payments, Developers, Trust, Pricing, About, Privacy, Terms.
- The Home page is hand-written.
- The other eight are generated by `site/tools/build_pages.py` from one template, so the header, notice bar and footer match everywhere. Edit the script, then run `.venv\Scripts\python site\tools\build_pages.py`.

**Answers to the open questions above:**
1. **About:** "Built by Shravan Pramode, Founder & CEO". The title sits in one constant, `FOUNDER_TITLE`, in `build_pages.py`.
2. **Contact:** the placeholder `pilot@fendr.example` stays. "Request a pilot" opens a draft in the visitor's own email app, and nothing is sent by the site.

**The honesty notice:** a thin scrolling line at the top of every page, like the promo bar on Chargeflow's site. Edit one line in `site/announce.js`:
- Change `FENDR_NOTICE` to change the text.
- Set it to `""` (an empty string) to remove the bar; the header shrinks back on its own.
- Phones show the still, shorter `FENDR_NOTICE_SHORT`.

**Placeholders, as startups do** (startup style, and honest):
- Home has three design-partner slots marked "Open" and a practitioner-notes panel at "0 of 5 to 10". These replace the client-logo strip and testimonials that Chargeflow and Signifyd show.
- Pricing says Growth is "set after the pilot".
- Trust shows the scorecard rows as "Pending" until the golden-set run.

**How the three skills were used:**
- **design-taste-frontend** set the design system and checked every page.
  - The system: the "charcoal room, sage" palette, Funnel type, sharp corners and a split nav.
  - The checks: copy lint, layout checks at five screen sizes, and the full finish gate on Home.
- **algorithmic-art** gave the "Paper trail" drawing on Home (`site/js/trail.js`; the idea is written up in `design/art/paper-trail.md`).
  - Payments run along five rails. A few snag, turn amber and settle into the case queue.
  - It is drawn with plain canvas instead of p5.js, so the site doesn't load a 1 MB library.
- **Meng To's skills** gave the two text moments: the highlighted problem statement and the liquid-type heading on agent payments.
  - The 3D evidence-pack scroll scene in section 6 was **not built**. A drawn case window does the same job, and loads faster.

**Not done yet:** a real domain, a share image (`share.jpg` is referenced but not made), the logo (concepts are in `design/logo/concepts.html`), and hosting (needs your approval).

## 9. Brand page and logo (9 Dec 2026)

- **New page, `site/brand.html`,** linked from About (hero button) and from the footer on every page. Sections:
  - the logo: fenders over a wheel, with the name's origin;
  - colors that leave room for status;
  - type and icons;
  - how the brand was made: AI drafts, the checks they failed, and the rebuild in code;
  - illustrations;
  - logo downloads.
- **The logo is on every page:** the nav, the footer, the browser-tab icon (`favicon.svg`, `favicon.ico`, `apple-touch-icon.png`) and the link-preview image `share.jpg`, 1200 x 630.
- **The kit files come from `design/brand/kit/`.** `site/tools/build_pages.py` copies them into `site/assets/brand/` each time it runs, so the site folder stays self-contained.
- **Checks on the Brand page:**
  - Copy check: no failures.
  - Layout check: no findings at 1440, 1024, 820 and 768.
  - At 390: the next section's top edge shows below a section. Other pages (for example Trust) show the same thing.
- **Home:** the partners section is a little sparse at 1440 (49% against an aim of 55%). This was already there before this change.

