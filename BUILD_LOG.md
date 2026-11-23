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
- The UI is one **responsive web app** (Streamlit) that works on desktop, tablet and phone, and everything is also available through a REST API, so any other client could be added later.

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

### Next
- My answers on D1, D2, D7, D8, D9, D12, D13. Then Day 1, 10:30: rules table and synthetic data generator.
