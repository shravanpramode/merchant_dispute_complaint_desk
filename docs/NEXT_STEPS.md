# Fendr: everything still to do (checked 10 Dec 2026)

Built from a full check of `CLAUDE.md`, `PLAN.md` (Part B, Part C), `BUILD_LOG.md`, `docs/DECISIONS.md` and the files on disk, plus a test of the website, desk, API, MCP server and Postman collection. `PLAN.md` Part B stays the detailed checklist; this file is the order to do it in.

**Who:** **C** = Claude builds it · **You** = your action or decision · ⏸ = needs your yes before it happens.

## What the check found (10 Dec 2026)

**Working, measured today:**
- 46 Python tests pass.
- Postman via Newman: 31 requests, 40 checks, 0 failures.
- The website: 13 pages, 32 links and 57 files; nothing is broken.
  - Every page passes a text-contrast check in both light and dark mode.
- The desk: all 6 screens load, and their API calls answer.
- The production build Vercel will run succeeds, and the MCP server loads.

**Fixed on the spot:**
- **"Live desk" error.** The website and the desk now run from one address: http://localhost:3000 opens the website, and `/desk` opens the desk.
- **Website claims.**
  - Golden set: it said "80, in review", but the set is not built yet. It now says "0 of 80, not built yet".
  - Postman: updated from 29 to 31 checks.
  - MCP tools: no longer all called "read-only", because one of the six adds a draft evidence pack.
- **README:** now says how to open the website and the desk.

**Found, and listed below because it needs a build step or your decision:**
- `/v1/metrics/funnel` is missing (Day 2 work).
- The desk has no passcode box for live AI runs, and no replay mode. Both are needed before the public demo.
- "Request a pilot" emails `pilot@fendr.example`, a placeholder that can't receive mail.
- The database code is SQLite-only: about 9 places need changing for Supabase Postgres.
- The old Next.js landing page (`web/app/page.tsx`) is now hidden behind the website. It's harmless, but can be removed later with your OK.

---

## Step 0. Save today's work
- [ ] ⏸ **C:** commit and push the light mode and today's fixes (needs your yes).

## Step 1. Day 2 of the build plan (none of it exists yet)

**1.1 Rules retrieval with citations** (PLAN Day 2, 09:00): built 10 Dec 2026
- [x] **C:** a rules corpus generated from `data/rules.csv` (`data/corpus/`).
- [x] **C:** three search methods: keyword (BM25), hybrid (meaning plus keyword) and tree-style.
- [x] **C:** an "Ask the rules" box on the desk's Rules page. Every answer cites a rule ID and its source.
- [x] **C:** 20 rule questions, a measured comparison table, and `docs/retrieval_decision.md`. Measured: hybrid 20 of 20, tree-style 19, keyword 18.
- [ ] **You:** check 5 citations by hand against the source (the list is at the end of `docs/retrieval_decision.md`), and review the 20 questions' expected rules.
- [ ] **C, in step 2:** test whether hybrid's embedding model (about 65 MB, 12 s start-up) fits on Vercel; if not, the hosted box falls back to keyword automatically.

**1.2 Golden set, evals and scorecard** (PLAN Day 2, 10:30)
- [ ] **C:** draft `evals/golden_set.jsonl`, about 80 cases:
  - 6 per type A to J, and 4 each for K, L, M, N;
  - about 8 hard free-text cases;
  - a review sheet to go with it.
- [ ] **You:** review every expected answer (about 1.5 hours). This is the part you must own and explain.
- [ ] **C:** the eval runner, the LLM judge and the refusal tests for the never-list.
- [ ] ⏸ **C:** show you the cost estimate before the full AI run. I ask before any run estimated above US$5.
- [ ] **C:** the scorecard (`.md` and `.html`), a Scorecard page in the desk, and the autonomy-ladder eligibility table.
- [ ] **You:** grade 10 evidence packs, so the judge's agreement with you can be reported.

**1.3 Models, observability, metrics** (PLAN Day 2, 14:00)
- [ ] **C:** compare Haiku and Sonnet on the golden set, plus Opus on a 20-case slice: cost, latency and accuracy.
- [ ] **You:** pick the routing rule (which cases go to the cheaper model). **C:** build it.
- [ ] **C:** a Traces page in the desk.
- [ ] **C:** the rules-change alert:
  - a Python source-hash check and a `/v1/rules/drift-check` endpoint;
  - a banner on the Rules page.
- [ ] **C:** n8n workflows W2 (rules watcher) and W3 (deadline sentinel).
- [ ] **C:** `sql/metrics/funnel.sql`, `/v1/metrics/funnel` and a Metrics page: raised → answered in time → won or refunded.
- [ ] **C:** the dispute-ratio gauge, flagged ⚠ verify.
- [ ] **C:** `docs/experiment_design.md`.

**1.4 Website follow-ups**
- [ ] **You:** pick which of the 10 feature machines go on Home and Product. **C:** place them.
  - Optional: tidy the labels in machine 6.
- [ ] **C:** after 1.2, put the measured scorecard numbers on the website (Home, Trust, About).

## Step 2. Hosting prep (no deploy yet)
- [ ] **C:** port the database code to Postgres. It must keep working on SQLite for tests and evals.
- [ ] ⏸ **C:** load the schema and the synthetic data into your Supabase project.
- [ ] **C:** replay mode as the default: the public desk shows saved AI results, with no live spend.
- [ ] **C:** a passcode box for live AI runs. Without it, the desk's "Ask the AI triage" button fails once a passcode is set.
- [ ] **C:** Vercel setup:
  - the website and the desk in the Next.js app, and the FastAPI API as a Python function;
  - Git is **not** connected, so nothing auto-deploys.
- [ ] **You:** add the secrets in Vercel's settings: `ANTHROPIC_API_KEY`, `DATABASE_URL` and `DEMO_PASSCODE`. They never go in the code.
- [ ] **You:** a real contact email to replace `pilot@fendr.example`. Needed before the link is shared.

## Step 3. ⏸ Deploy 1 to Vercel: the full test
- [ ] **C:** check your deployment count with the token and tell you before asking. **You:** say yes.
- [ ] **You and C:** test the whole site on a phone and on a computer. This is quality gate 29: the public link loads, replay mode is on, and live runs need the passcode.

## Step 4. Proof pack (PLAN Day 2, 15:30)
- [ ] **C:** screenshots of the desk at three widths in `docs/screens/`, and a README with screenshots.
- [ ] **C:** `docs/case_study.md`, with competitors named and what is different.
- [ ] **C:** `docs/compliance_one_pager.md` and `docs/business_case.md`, with assumptions labeled.
- [ ] **C:** `docs/roadmap.md` (three quarters) and `docs/mcp_tool_spec.md`.
- [ ] **C:** the final `openapi/openapi.json`, plus Newman results saved to `evals/results/`.
- [ ] **C:** `docs/demo_script.md`, for a 3-minute demo.
- [ ] **You:** record the 3-minute demo.
- [ ] **C:** check every item against the skill table in CLAUDE.md section 7 and the quality gates in PLAN Part C.

## Step 5. ⏸ Deploy 2 (final) and release
- [ ] **C:** deploy the finished version, after your yes.
- [ ] ⏸ **You:** approve making the GitHub repo public. The secrets check is already clean: `.env`, `CLAUDE.md`, the doc exports and the rulebook PDFs are all kept out of Git.

## Your items that run alongside (they don't block the build)
- [ ] Read `data/samples/review_new_rails.md`. The 4 Dec log says it is still unread.
- [ ] If not done yet, the Day 1 "you do" items:
  - watch one full agent trace, asking "why" at each step;
  - work 5 cases in the desk: card, UPI, mandate, agent and fraud.
- [ ] Build the n8n W1 intake agent from `docs/practice/n8n_intake_agent.md`, and export it to `n8n/W1_intake_agent.json`.
- [ ] Confirm or change the refund approval bands (decision D2 is still only "proposed").
- [ ] An IP India trademark search for "Fendr" before buying a domain (decision D14).
- [ ] Check the 16 ⚠ verify rules against their primary documents (CLAUDE.md section 12). The main ones:
  - UDIR timelines;
  - the RBI e-mandate 2026 text;
  - Reserve Pay limits;
  - RuPay deadlines;
  - the status of NPCI's Unified Agent Protocol.
- [ ] One-hour product checks, with notes for the case study: Razorpay Agent Studio, Cashfree Relay, PayU Agent HQ, Chargeflow, NPCI Reserve Pay, Pine Labs P3P and Grantex, and Adyen's UPI disputes.
- [ ] 5 to 10 conversations with payment-operations people, with a change log that becomes v1.1.
- [ ] The Techcanvass payments certification exam.
- [ ] Later, after the product is done: the Intuit version of the story, about QuickBooks card chargebacks (CLAUDE.md section 6). You send it yourself.

## Not now (v1.1, by earlier decisions)
- The I2 "customer's choice" refund (see `docs/agent_liability.md`).
- Cardless EMI and BNPL, Bharat Connect, bank transfers, and Amex or foreign cards.
