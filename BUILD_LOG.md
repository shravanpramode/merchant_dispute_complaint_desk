# Build Log

A running record of what was built, what I decided, and what confused me. It becomes part of the case study.

---

## Day 0 and Day 1 morning: 24 Nov 2026

### What was set up
- **Environment checked:** Python 3.12.7 (3.10 also present; the project uses 3.12), Git 2.53, Node 24.14 (needed for n8n and Newman). No Docker, no GitHub CLI; neither is needed.
- **Git:** this folder was not a Git repo. Ran `git init`, linked it to the private GitHub repo `shravanpramode/merchant_dispute_complaint_desk`, and based the local `main` branch on the repo's first commit (the MIT LICENSE), so the first push is a clean fast-forward with nothing overwritten.
- **Python virtual environment:** `.venv` (a private copy of Python just for this project, so its packages don't clash with anything else). Installed: anthropic, mcp, fastapi, uvicorn, pydantic, streamlit, pandas, plotly, rank-bm25, faker, pyyaml, python-dotenv, httpx, pytest. Exact versions saved in `requirements.lock.txt`.
- **`.gitignore`:** keeps out `.env` (the API key), `.venv`, every database file, n8n's local data, and my private job-search notes.
- **`.env`:** created empty with `ANTHROPIC_API_KEY=` for me to fill in myself. `.env.example` is the safe, shareable template.
- **Documents written:** `brainstorm.md` (full analysis and end-to-end flows), `PLAN.md` (architecture plus the 2-day checklist), `PRD.md` (AI-era PRD template), this log, and a README stub.

### Decisions made today (pending my approval in PLAN.md Part E)
- Keep `CLAUDE.md` and the two flagship doc exports **out of the repo** because they contain job-search notes; they stay on my machine.
- **Code decides clocks and permissions; the LLM classifies, retrieves, drafts and explains.** This is the core design rule.
- **Card dispute deadlines come from the PSP notice's "respond by" date**, because scheme deadlines are not verified yet and must not be invented.
- **Money is stored in paise** (whole numbers) to avoid rounding errors.
- Added two tools I asked for, so I build with them hands-on: **n8n** (a free local intake agent, a rules watcher and a deadline sentinel) and **Postman** (API design, tests and documentation; Newman runs the same tests from the command line).
- The UI is one **responsive web app** that works on desktop, tablet and phone, and everything is also available through a REST API, so any other client could be added later. (First drafted as Streamlit; changed to Next.js on Vercel the same day, see below.)

### Things that could confuse me later (and the plain answer)
- *Why both a REST API and an MCP server?* The REST API is for programs and tools (Postman, n8n, a future mobile app). The MCP server is for AI assistants (Claude Code, Claude Desktop) to use the desk's tools in a standard way. Both call the same core code.
- *Why does the bank, not the merchant, owe ₹100 a day?* RBI's turnaround-time rule puts the reversal duty on banks. The merchant's job in a "debited, no order" case is to check whether it actually received the money: if yes, refund; if not, tell the customer the bank must reverse it by the deadline.
- *Why is n8n not the main agent?* The main triage agent must be testable against the golden set, so it lives in Python. n8n runs a second, smaller agent at the intake door (turning free text into a case) plus scheduled automations.

### What confused me
- (To fill in after reading the PRD and plan.)

### Decision research (24 Nov, after first review)
- Researched refund approval bands, card dispute deadlines, model comparison, retrieval and hosting. Full notes and sources: [docs/DECISIONS.md](docs/DECISIONS.md).
- **Verified against Visa's own rulebook (24 Oct 2026 edition):** 120-day filing limits for 10.4 and 13.3; the acquirer's 30-day reply window; fraud disputes go straight to pre-arbitration; Visa's agent rules 4.1.23.10 and 4.1.23.11. New: Visa's compelling-evidence rule now accepts a login ID at an agentic payment provider as matching evidence, so the agent module should capture it.
- **Verified against RBI's 2017 customer-liability circular:** ₹5,000 / ₹10,000 / ₹25,000 liability tiers. These became anchors for the proposed refund approval bands.
- **Not verified:** Mastercard deadlines (Mastercard's PDF blocks automated download) and RuPay.
- Approved: D3 (recommendation set, merchant's view), D6 (Postman with my existing account), D10 (60-case golden set), D11 (push after each block).

### Decisions answered (24 Nov)
- **Approved:** D5 local n8n, D7 Haiku 5.5 vs Sonnet 5.5 (+ Opus 5.5 slice), D8 three-way retrieval comparison (results and decision factors to be written up for the pitch deck), **D9 Next.js + Vercel + Supabase, Streamlit dropped**, D12 IST calendar days, D13 US$20 limit.
- D1 and D2 had no change requested, so the defaults stand: private files stay out of the repo; refund bands R1 to ₹5,000 / R2 to ₹25,000 / R3 to ₹1,00,000 / never above (modeled).
- **Mastercard verified** from the guide I saved: 120 days to file 4837 and 4853, 45 days for the merchant side's second presentment. The copy is the **13 Dec 2018 edition**, so those rows keep a ⚠️ until a newer edition is checked. The PDF stays local (copyrighted).
- Postman: no login inside Claude's browser is needed (its human check kept failing, and Claude must not solve those checks). Claude writes the collection files and runs them with Newman; I import them into my own Postman app.

## Day 1, 10:30 block: rules table and synthetic data (24 Nov)

### What was built
- **Database layout** (`desk/schema.sql`): 19 tables, plain SQL that runs on SQLite now and Postgres (Supabase) later. Money in paise, times in IST.
- **Rules table** (`data/rules.csv` → `rules`): 25 rules. 9 are *clock* rules (each case starts exactly one) and 16 are *reference* rules (cited as evidence). 13 checked against primary text, 10 still `verify`, 2 are desk or merchant *policy* (not regulation). Each has a plain-language summary in my own words.
- **Autonomy policy** (`policy/autonomy.yaml`): the ladder, the never-list, and the D2 refund bands.
- **Synthetic data generator** (`scripts/generate_data.py`, fixed seed): 4 fictional merchants (Tamarind Basket, Voltwick Electronics, Saanjh Stream, Goldleaf Savings Co.), 3 PSP labels, 135 cases across A–J (84 open, 51 closed for the metrics funnel). Includes tricky cases on purpose: card notices with a missing or impossible respond-by date, a spend guard that skipped its cap check, an agent platform that skipped the guard, a duplicate agent payment, and a ₹1,24,999 refund above the desk's limit.
- **Answer key per case** (`synthetic_truth` table): what the right answer should be. The AI never sees it; it seeds the golden set on Day 2.
- **Review file** `data/samples/review_10.md` and **data tests** `tests/test_data.py` (5 pass: no future dates, hash chain intact, no card-number-like strings, every case typed, every clock rule sourced).

### Plain-language notes
- *Clock rule vs reference rule:* a clock rule sets the deadline for the case (for example T+5 for a failed UPI payment). A reference rule is supporting evidence (for example Visa's rule that a cardholder is responsible for their agent's actions).
- *Why a fixed seed:* the generator uses random numbers, but always the same ones, so every rebuild gives identical data and eval results stay comparable.
- *Why "policy" status:* some deadlines are the desk's or merchant's own promises (route fraud within a day; refund within the promised days). They are labeled so nobody mistakes them for regulation.

### Next
- I read the 10 sample cases and mark anything unrealistic.
- Day 1, 13:30: deadline engine, triage agent, MCP server, first API endpoints, Postman collection v0. Needs my Anthropic key in `.env`.

## Day 1, 13:30 block: deadline engine, triage agent, MCP server, API (24 Nov)

### What was built
- **API key:** created in a separate Anthropic workspace (`dispute-desk`) with a US$20 monthly limit (D13). Checked with a yes/no test that never prints the key.
- **Deadline engine** (`desk/rules_engine.py`): plain code. It picks the one clock rule that matches the case type, rail, network and reason code, starts the clock, and cites the source. Rail, network and reason code always come from the payment record and the notice, never from the AI. A notice with a missing or impossible respond-by date goes to a person. **Matches the answer key on all 135 synthetic cases** (rule, due date and flags).
- **Autonomy gate** (`desk/gate.py`, pulled forward from the 16:00 block): acts alone / confirm first / never, the refund bands, and a hard-coded never-list that the YAML file cannot shrink. Fraud claims can only be routed, never decided. Matches the answer key's permission level on every case.
- **Evidence builder v0** (`desk/evidence.py`, pulled forward): one pack per case, with code-run checks: mandate signature, expiry, revocation, caps, allowlist, AutoPay 24-hour notice, the agent's spend-guard log (which checks it skipped), cart vs payment, the hash chain, and Visa Compelling Evidence history.
- **Desk playbook** (`policy/playbook.md`): the merchant's policy for choosing refund, accept, fight, wait-and-inform or route-to-fraud, per case type. I own this file; the agent reads it as instructions.
- **Six tools** (`desk/tools.py`) shared by the agent, the MCP server and the API: classify_case, get_transaction, get_mandate, check_deadline, get_rule, build_packet.
- **Triage agent** (`desk/agent.py`): a hand-written Claude tool loop. Claude gathers facts and calls `submit_triage`; then code sets the deadline and the permission level. Every model turn and tool call is written to the `traces` table with tokens, modeled cost and time. If the model declines, never submits, or runs out of turns, the case goes to a person.
- **MCP server** (`mcp_server/server.py`): the same six tools for AI assistants. Checked by starting it and calling a tool, the way Claude Desktop would.
- **REST API** (`api/main.py`, FastAPI): cases, tools, rules, triage, trace, and a PSP webhook that checks an HMAC signature and is idempotent (a resent event never creates a second case; same id with a changed body is refused).
- **OpenAPI file** (`openapi/openapi.json`) and **Postman collection** (`postman/`, built by `scripts/build_postman.py`), run with Newman.

### Results (measured on synthetic data)
- Code tests: **34 pass** (`pytest`). API checks: **24 of 24 pass** in Newman (16 requests).
- One live case (C-0065: an AI agent overspent its ₹3,000 cap because the spend guard skipped the cap check), run once on each model:

| Model | Type, recommendation, deadline, permission vs answer key | Model turns | Time | Modeled cost |
|---|---|---|---|---|
| Haiku 5.5 | all 4 match | 4 | 21.0 s | US$0.0026 |
| Sonnet 5.5 | all 4 match | 3 | 10.6 s | US$0.0316 |

  One case per model is a smoke test, not a comparison. The 60-case comparison is on Day 2. Haiku asked for a person both times it ran this case, because it was unsure whether to refund the full ₹3,666 or only the ₹666 above the cap. That is a fair question for my playbook: it currently says "refund" without saying how much.

### Bugs the tests caught
- **Compelling Evidence dates:** the generator dated a customer's past orders from *today*, but Visa counts 120 to 365 days back from the *disputed payment*. One "strong evidence" case had a past order only 99 days older than the payment. Fixed in the generator.
- **Data not identical across rebuilds in one test run:** the random generator carried on from the previous rebuild. Now it resets its seed on every build, and a test checks it.

### Decisions made (Claude's, for my review)
- **Hand-written tool loop** rather than the SDK's beta tool runner: full control over tracing, cost tracking and safe stops.
- **Server-side model fallback switched off:** Anthropic can silently re-run a declined request on another model. That would hide which model answered in the Day 2 comparison, so a decline goes to a person instead.
- **Effort "medium"** for both models for now; the comparison can test other levels.
- **Demo-only secrets:** the webhook signing secret and the mandate signing key are fixed demo values in code, labeled as not secret.

### Plain-language notes
- *Why does the AI pick the case type but not the deadline?* Picking a type is judgment (reading a complaint). The deadline is a lookup plus date arithmetic, which code does perfectly every time and can cite.
- *What is a trace?* A step-by-step record of what the agent did: each model turn, each tool it called, how long it took and what it cost. It is how you audit an AI decision later.
- *What does idempotent mean for webhooks?* PSPs resend events when they are unsure we got them. Storing each event id means a resent event returns "duplicate" instead of opening a second case.

### Next
- I read `data/samples/review_10.md` (regenerated today with the date fix) and decide: should the I2 refund be the full amount or only the excess?
- Day 1, 16:00: spend guard API, approvals and decision endpoints, Next.js web app v1, n8n intake agent.

## Decision: I2 refund amount (30 Nov 2026)

### What I decided
- **When an AI agent pays outside the customer's mandate, refund the full payment and collect the goods** (plain "Option A"). The playbook now says so, which answers the question Haiku raised on C-0065.
- **The customer's choice ("keep the goods and get only the excess back") is a planned v1.1 trust improvement**, with a hard fallback to a full refund if the customer doesn't reply before the UDIR deadline.

### Why plain A and not the choice
- With the choice, a customer who keeps the groceries leaves the merchant ₹666 down (goodwill). With plain A the merchant's loss is only the pickup cost, about ₹100 (modeled), and the goods come back.
- I asked whether the merchant can at least claim the ₹666 back from the AI agent company. Research (docs/agent_liability.md): **no rule makes the agent company repay the merchant, in India or anywhere I checked.** The existing rules point at the customer (IT Act section 11, Visa 4.1.23.10), or protect only the cardholder (Amex). Agent checkout contracts keep refunds and chargebacks with the merchant. NPCI's Unified Agent Protocol has a liability framework in progress, but it is not in force and needs RBI approval. So any goodwill the merchant gives today should be treated as money it will not get back.
- The desk still records who acted outside the mandate, so the merchant has the proof ready for a contract claim now, or under UAP later.

### What confused me (and the plain answer)
- *If the customer's own bank PIN approved the Reserve Pay block, isn't the payment "authorized"?* At the bank, it can look that way. But the signed mandate shows the customer's limit was ₹3,000, and the mistake was the agent platform's. Fighting the customer over another company's bug costs trust, so the playbook refunds.

### Review format for every case (my request, 30 Nov)
- `data/samples/review_10.md` now explains each case the way the I2 decision was explained to me: what happened; who has the money and the goods right now; the clock and what happens if it's missed; the options and who ends up with what; the recommendation and why; who acts (alone, approval, never); how it's typically handled today versus with the desk; then questions for me. The answer key is folded underneath.
- Built as code (`scripts/explain.py`), not hand-written, so the same format will be used for the 60-case golden set: `python -m scripts.export_review --ids ... --out ...`. A test checks every one of the 135 cases gets all sections.
- The explainer raised a realism question for me: a 10.4 fraud chargeback on a payment that passed 3-D Secure is unusual, because of the liability shift. I decide in the review whether the generator should change.

## Market research and decisions (30 Nov – 1 Dec 2026)
- **Competitor analysis** ([docs/competitor_analysis.md](docs/competitor_analysis.md)): 30+ players in eight groups; capability matrix; positioning and reach charts; why "wide and neutral" is empty (small UPI tickets, PSPs own the UDIR pipe, PSPs push back on neutral layers, free PSP tools, neutral tools get acquired, e.g. Recko by Stripe); merchant behavior by tier; target (mid-market merchants with 2+ PSPs and recurring or agent payments); hook; evidence of demand (indirect, which is why the ops conversations matter); four layers of success with pass lines.
- **Decided:** build all the borrowed features in v1 except a customer reply in their own language and a liability guarantee (the guarantee is partly covered by the recovery claim pack). Added to the 16:00 block in PLAN.md.
- **Name:** shortlist Fendr (my proposal), Truce, Sabut. Final pick pending.
- **What surprised me:** nobody has visibly *tried and failed* at the neutral space. It's empty because the economics are poor for every existing player, not because it's been tested.

## Rails, integration, targets, channel and name (3 Dec 2026)
- **Rails:** Pine Labs' P3P docs list UPI Reserve Pay and cards as live, with net banking, wallets and EMI on the roadmap. I ranked 10 missing rails; ranks 1–6 (RuPay, card e-mandates, eNACH, net banking, wallets, card EMI flag) are proposed for v1, waiting for my OK. I checked RBI's 2019 failed-payment rules directly: NACH and wallet (same-company) reversals are T+1; card-not-present is T+5; **net banking has no row**, so its clock comes from bank or PSP policy (flagged verify).
- **Integration, in plain words:** an orchestrator is a multi-plug strip for PSPs. Now: model the agent module on Grantex's grant fields and P3P's signed receipts, and shape the dispute API like Hyperswitch's four actions (public docs only, no accounts). Later: the desk as a connector that pulls disputes through one orchestrator key. Marketing comes after the ops conversations.
- **Targets:** insurers and lenders (mandate pain) first, then subscriptions and big-ticket retail. Confirmed multi-gateway merchants from public case studies: Royaloak, Fabindia, Future Generali, CheQ, Instant Mudra. Chennai and Bangalore lists are in section 18.
- **Channel:** if one, Juspay Hyperswitch (open source, already normalizes card disputes, gap = UPI, mandates, agent evidence). Pine Labs P3P + Grantex for the agent module.
- **Name:** I chose **Fendr**. The check (section 20) kept it. Fixes: tagline "Fight the bad ones. Refund the fair ones.", spell it out once, avoid guitar-like logos, run an IP India search before buying a domain. fendr.vercel.app is taken by a hobby car site; use fendr-desk.vercel.app.

## New rails built, and the first Fendr mockup (3 Dec 2026)
- **Approved and built:** RuPay on card chargebacks (E, F), card e-mandates in G (Visa 13.2 / Mastercard 4853), and three new case types: **K** net banking failed payment, **L** wallet failed payment, **M** eNACH debit dispute (debit after cancel, wrong amount, or valid). Card EMI is a flag: when the merchant accepts a chargeback on an EMI purchase, it also asks the issuer to cancel the instalment plan (desk policy).
- **Data:** 170 cases now (was 135). The original 135 keep their IDs and answers; the new 35 are C-0136 to C-0170. All 35 match the deadline engine's rule and due date. 38 tests pass.
- **Rules:** 34 rows. Wallet on-us T+1 and NACH T+1 are checked against RBI's 2019 TAT annex. **Net banking has no RBI TAT row**, so the desk uses a T+5 working assumption flagged ⚠️ verify. RuPay deadlines and the eNACH 3-day answer window are ⚠️ verify.
- **A correction I made along the way:** 7 Mastercard fraud cases said "Compelling Evidence", which is a Visa program. Their answer text now says "supporting evidence". The recommendation did not change.
- **Review file:** `data/samples/review_new_rails.md` explains 10 new-rail cases in the same plain format as review_10.
- **Mockup:** a private design canvas with three screens (landing page, case queue, case C-0065 with the approval panel). Brand: orange = fight, blue = fair refund. Numbers on it are labeled modeled or measured. Source saved in `design/mockup/`. The queue's "new rail" preview rows use placeholder IDs, not the generated ones.

## Day 1, 16:00 block: spend guard, approvals, disputes, borrowed features, web app (3 to 4 Dec 2026)

### What was built
- **Spend guard** for AI-agent payments:
  - capture the customer's mandate (what the agent may buy, where, how much, until when);
  - check each proposed payment with 7 checks: valid, not expired, merchant allowed, category allowed, under the per-payment cap, under the total cap, not a duplicate;
  - answer ALLOW or BLOCK with a signed receipt, logged in the hash chain.
- **Actions and approvals:** the gate answers 200 (done alone), 202 (waiting for a person) or 403 (refused).
  - Approvers by amount: R1 any agent, R2 team lead, R3 two people.
  - Nobody approves their own request.
  - More than two refunds to one customer in 30 days moves the request up a band.
  - Approvers have a daily limit.
  - Approval runs a **simulated** action; no money moves.
- **Dispute API in four actions** (fetch, accept, attach evidence, submit), shaped like the open-source orchestrators, so a connector later is straightforward. Every API path now sits under `/v1`.
- **Borrowed features:**
  - win-chance (strong / medium / weak, with reasons; modeled);
  - pre-dispute alerts as new type N (8 cases);
  - a "don't recognize this charge" check with each merchant's statement name;
  - mock order, courier and helpdesk connectors;
  - one reason-code list with each PSP's own label.
- **Code pre-sort:** a free first sort, so every case has a type and a deadline before any AI runs.
- **Web app (Next.js):** landing page, queue, case detail, approvals, new case, agent payments and rules. I clicked through it in the browser: propose a refund on C-0065, approve as someone else, simulated refund. Checked at phone and desktop widths.
- **Tests:** 46 pass. The Postman collection gained a "Flows" folder; Newman ran 29 requests and 38 checks with 0 failures (measured).

### What I decided (or should confirm)
- **Fendr** is the name (D14).
- The six v1 rails are built (D15).
- n8n W1 is mine to build as practice (D18).
- The golden set is about 80 cases (D17, approved 4 Dec).

### What surprised me
- **The pre-sort got all 178 cases right.** That sounds good, but it means my synthetic data is too easy: every case carries its type in a structured field. An eval on this data could not show what the AI adds over plain code. The golden set needs cases where reading matters: free-text complaints, a wrong reason code, conflicting records.
- **A real bug that tests missed:** when the web page asked the API for two things at once, the database connection was opened on one thread and closed on another, and the API crashed. Single requests in the tests never hit it. It is fixed now.

### Plain answers to things that could confuse
- *Why does the web app call `/api/desk/...` and not the API directly?* Next.js forwards those calls to the API. The browser then talks to one address only, so no cross-site setup is needed, and the API address lives in one setting.
- *What is a 202?* "Accepted, but not done yet": the request is waiting in the approval queue for a person.
- *Why is changing a mandate always refused?* Only the customer may change what they allowed their agent to do. The desk can read a mandate, never edit it.

## 4 Dec 2026: learning aids, launcher, and two approvals

### What I decided
- **Golden set: about 80 cases** (approved). The extra cases are hard free-text ones, so the eval can show whether the AI adds anything over the free code pre-sort.
- **`data/samples/review_10.md`: reviewed, fine as written.** `review_new_rails.md` is still to read.

### What was built
- **`start_desk.bat`:** double-click to start the API and the web app, and open the browser. It skips anything already running.
- **`docs/practice/00_start_here.md`:** terminals for beginners; what localhost and ports are; why the browser said "This site can't be reached" (nothing was running yet).
- **`docs/practice/build_your_own_api.md`:** a new guide to **create** an API rather than only call one.
  - Design first: a contract and an endpoint table.
  - Then a small Refund Requests API in FastAPI, in seven paste-and-run steps: validation, 404, approvals with role limits, no self-approval, idempotency, and OpenAPI import into Postman.
  - Then the same endpoint without code in n8n.
  - Answer key: `docs/practice/answer_key/refund_api.py`. I tested every step's code.
- **`docs/how_fendr_uses_agents_and_apis.md`:** where each API and agent is used, why, and whether the desk could work without it.

### What surprised me
- On this laptop, PowerShell blocks the `npm` and `npx` commands with "running scripts is disabled". The `.cmd` forms (`npm.cmd`, `npx.cmd`) work without changing any security setting, so every guide now uses them.

## 5 Dec 2026: the pilot website

### What I decided
- **About page:** "Built by Shravan Pramode, Founder & CEO".
- **Contact:** the placeholder `pilot@fendr.example` for now.
- **The honesty line** moved out of the hero into a thin scrolling notice at the top of every page, like the promo bar on Chargeflow's site. It is one line in `site/announce.js` to change or remove.
- **Placeholders where data isn't ready:** design-partner slots, practitioner notes, Growth pricing and pending scorecard rows. Each is labeled honestly rather than filled with made-up logos or quotes.

### What was built
- **`site/`:** nine static pages.
  - The pages: Home, Product, Agent payments, Developers, Trust, Pricing, About, Privacy, Terms.
  - Shared pieces: one template script (`site/tools/build_pages.py`) and the "Paper trail" generative drawing.
  - Every number on the site comes from the prototype's synthetic data or a cited report.
  - Rules not yet checked against a primary source keep their "verify" flag.
- **Checks:**
  - Every page passes the design skill's copy check and its layout check at five screen sizes, with no failures.
  - Home passed the full finish gate before the partner section was added. After that, a quicker re-check shows one item, the scrolling notice, which has a recorded waiver (a moving line always looks cut off mid-scroll).

### What surprised me
- **The design checker is strict about honesty in its own way.** It flags text-only closing sections, look-alike buttons and vague headings, so headings name the actual thing ("Rules table behind every deadline", not a slogan).
- **A ticked checklist item drawn with a line through it reads as "removed".** On an evidence pack that is the wrong message, so ticked items are no longer struck through.

## 8 to 9 Dec 2026: brand system and brand kit

### What I decided
- **Colors:** ink, paper and sage, with one spark of amber (`design/brand/fendr_brand_system.md`). Every text color pair passes the WCAG contrast check.
- **The name stays Fendr** (D19).
- **The logo:** an F of two bars (the two payment rails) with an amber dot (the caught payment), made in Recraft (D20).

### What was built
- **`design/brand/kit/`:** 20 logo files, 12 icons, 4 illustrations and a website hero, link and social images, video cards, slide backgrounds, a case-study cover, an app icon and browser-tab icons. All generated by `design/brand/tools/build_kit.py` from the Recraft drafts.
- **`design/brand/guidelines.html`:** the brand guidelines page, with every color read from the tokens file.

### What surprised me
- **The AI design agent's own summary wasn't reliable.** It reported text as "exact" that was misspelled, and it left two illustrations out of the export. Checking every file myself was the only way to catch that.
- **About 275 Recraft credits** made the first kit, and a second round redid two illustrations.
- **The website got the brand on 9 Dec:**
  - the logo in the nav and footer, a browser-tab icon and a link preview;
  - a new Brand page explaining the logo (fenders over a wheel; "fender" began as a short form of "defender"), the colors, the type, and how AI drafts were checked and rebuilt in code.
- **The desk app got the brand on 9 Dec too** (`web/`):
  - the old navy, orange and blue became ink, paper, sage and amber; the fonts became Funnel Display, Funnel Sans and DM Mono;
  - the kit logo is in the nav, and the kit icons are in the browser tab;
  - each status now has one meaning: amber = fight, green = refund, ochre = due within 24 hours, red = overdue, violet = rule still to verify (it was ochre before, the same as "due soon").
  - One snag: DM Mono needed its "latin-ext" set loaded, or the ₹ sign showed in a different font.


## 9 Dec 2026: sage logos, five more website sections, first two feature machines

### What was built
- **Sage-tile logos:** the four Recraft "sage_back" drafts rebuilt in code to match the other logos (`fendr-*-sage-tile.svg`, 28 logo files in the kit now). Used on the Brand page and in the guidelines.
- **Five website sections:** the size of the problem with sources (Home), three worked cases from the desk's own data (Home), screenshots of the desk (Product), a dispute-ratio watch (Product), and resources from the build (About). A "Live desk" link is in the nav, ready for when the desk is hosted.
- **Feature machines 1 and 2** (`site/machines.html`): a 3D intake hopper and a 3D sorting line, drawn in code with Three.js.

### What I decided
- **3D, not flat lines,** for the feature animations, so they read as machines.
- **A ball's color shows its rail** as well as its shape; status colors stay for status.

### What surprised me
- **A home-page card said "Fight" for case C-0077, but the desk says the win chance is weak.** I fixed the card to match the desk. Website copy has to be checked against the product's own data.
- **Headless browsers can't capture WebGL reliably,** so the machine previews were checked in the browser pane by stepping the animation forward by hand.

### Later the same day: ten machines in one calm style
- **Built:** a comparison of seven drawing styles (`site/machines-styles.html`), then all ten feature machines in the chosen "Studio" style (`site/machines.html`, `site/js/studio.js`).
- **Decided:** a mix of the airy line style and the sage style. Sage is kept to lights and panels so the page doesn't look green. Plain canvas code was used instead of 3D, because it is lighter, calmer, and needs no library.
- **Learned:** the first 3D version showed the right things but was tiring to look at. Fewer colors, thin lines, and more white space made the same story easier to follow.

## 10 Dec 2026: light mode for the website

### What was built
- **Light mode on all 12 pages,** with one sun/moon button at the top right of the header (it stays in the bar on phones). Paper ground, ink text, Sage 600 for links and the main button; the inverse bands and the footer turn dark ink. The header logo swaps to the ink version.
- **The choice is remembered** on the visitor's device (browser storage, nothing sent anywhere). Dark stays the default. A small script in each page's head sets the mode before the page draws, so it never flashes the wrong mode.
- **Fixed colors redone for paper:** status tags, worked-case labels, hero card shadows, screenshots, machine previews. The home-page "paper trail" drawing now redraws in the new colors when you switch.

### What I decided
- **Default to dark,** because it is the brand's main look; light is a choice.

### What surprised me
- **An automatic contrast check found a dark-mode bug too:** the "Approve" button text in the home-page desk mock was greyed out by a broader rule in both modes. Fixed while adding light mode.

## 10 Dec 2026: full check of the build, and the website joined to the desk

### What was wrong, and is now fixed
- **"Live desk" gave an error page.** The website ran on its own file server (port 4321), and `/desk` lives in the Next.js app (port 3000); the two were only to be joined when hosted. Now the web app copies the website in each time it starts or builds (`web/scripts/sync-site.mjs`) and shows it at `/`, so http://localhost:3000 is the website and its "Live desk" link opens the desk, the same as it will on Vercel. The copies are git-ignored; the website is still edited in `site/`.
- **Website claims corrected:**
  - the golden set showed "80, in review", but it is not built yet; it now says "0 of 80, not built yet";
  - Postman checks updated from 29 to 31 (measured today: 31 requests, 40 checks, 0 failures);
  - the MCP server's six tools are no longer called "read-only": five only read, and `build_packet` adds a draft evidence pack.
- **README** now says how to open the website and the desk from one address.

### Checked and working (measured 10 Dec 2026)
- 46 Python tests pass. Newman: 31 requests, 40 checks, 0 failures (it includes one live AI triage call).
- Website: 32 links and 57 files on 13 pages, none broken; every page passes a text-contrast check in light and dark mode.
- Desk: all screens load, and every API call they use answers, except `/v1/metrics/funnel` (Day 2, not built).
- The web app's production build (the one Vercel runs) succeeds; the MCP server loads.

### Still not built (Day 2 of the plan)
Retrieval, golden set, evals, judge, refusal tests, scorecard, model comparison, traces page, rules-change alert, metrics, n8n W2 and W3, and the proof pack documents. The full list is in PLAN.md Part B.

## 10 Dec 2026, later: Day 2 block 1, rules retrieval with citations

### What was built
- **A rules corpus.** `desk/retrieval/corpus.py` builds it from `data/rules.csv`, in the table's own words, not rulebook text. It has two shapes:
  - 61 chunks for search;
  - a six-section tree for tree-style search.
  - Readable copies are in `data/corpus/`.
- **Three search methods, sharing one answer step:**
  - keyword (BM25);
  - hybrid: 0.7 × meaning match from a small local embedding model + 0.3 × keyword;
  - tree-style: the AI picks a section, then a rule.
  - The answer step may only use the rules found, must cite them, and says "not found" otherwise. Code blocks any answer without a citation.
- **"Ask the rules" box** on the desk's Rules page, through a new endpoint, `POST /v1/rules/ask`. It needs the demo passcode once one is set, because it spends a little on AI.
- **Measured comparison** on 20 questions, in `evals/results/retrieval_comparison.md`:
  - hybrid 20 of 20, tree-style 19, keyword 18;
  - all three said "not found" for the two questions outside the rules;
  - the whole run cost about US$0.02.
- **The triage agent's `get_rule` tool** now uses BM25 instead of a simple word count.
- 5 new offline tests (51 in total).

### What I decided
- **Hybrid for the box, keyword as the automatic fallback.** The reasons are in `docs/retrieval_decision.md`.
- **Tree-style parked.** Its strength is long, structured rulebooks, which this 36-row table is not.

### What could confuse me later
- **Hybrid needs a one-time model download** (about 65 MB, into `.cache/`, git-ignored) and about 12 s to load. The API loads it in the background when it starts.
- **Whether it fits on Vercel is not yet known.** That is tested in hosting prep.
- **The 20 questions were drafted by the builder.** Their expected rules need my review, like the golden set.
