# Fendr: merchant dispute and complaint desk

> **Prototype on synthetic data; no production users.** All merchants, payment providers, agent platforms and customers in this project are fictional. No real card numbers or customer data are used. Approved actions are simulated: no money moves.

*Fight the bad ones. Refund the fair ones.*

A prototype exploring how a merchant's operations team could resolve UPI and card payment problems in one place, and how evidence from AI-agent payments could reach the dispute.

**What it does:** takes a failed payment, chargeback, pre-dispute alert, UPI complaint or mandate complaint from any payment provider (PSP: the company that connects a merchant to banks and card networks). It then:
- sorts the case;
- starts the governing clock with a cited rule (computed by code, never by the AI);
- builds an evidence pack, including what a customer allowed their AI agent to buy;
- recommends refund, accept or fight, acting only at the level the autonomy ladder allows.

**Payment types covered:**
- UPI: payments to merchants, transfers between people, UDIR complaints (UPI's in-app complaint system), AutoPay and Reserve Pay.
- Cards: Visa, Mastercard and RuPay, including saved-card subscriptions and card EMI.
- eNACH (bank-account auto-debit), net banking and wallets.
- Pre-dispute alerts (a card bank's warning before it files a chargeback).

**Status:** Day 1 build done (3 Dec 2026), plus a pilot website with light and dark modes and a brand kit (5 to 10 Dec). Day 2 has started: rules retrieval is built and measured (10 Dec). Still to come: golden set, evals, model comparison, metrics and the proof pack. See [PRD.md](PRD.md), [PLAN.md](PLAN.md) and [BUILD_LOG.md](BUILD_LOG.md).

## Run it

**Easiest:** double-click `start_desk.bat` in the project folder. It starts the API and the web app, then opens http://localhost:3000. New to terminals? See [docs/practice/00_start_here.md](docs/practice/00_start_here.md).

By hand, in PowerShell from the project folder:

```powershell
.venv\Scripts\python -m scripts.init_db        # builds data/desk.db: rules table + 178 synthetic cases, prints counts
.venv\Scripts\python -m pytest -q              # 51 checks, no AI calls
.venv\Scripts\python -m uvicorn api.main:app   # REST API; docs at http://127.0.0.1:8000/docs (every path under /v1)
npm.cmd --prefix web run dev                       # website at http://localhost:3000, desk at http://localhost:3000/desk (needs the API running)
```

More:

```powershell
.venv\Scripts\python -m scripts.export_review --ids C-0065,C-0150   # plain-language case explainers
.venv\Scripts\python -m scripts.run_case C-0065 --model haiku       # one live AI triage with a full trace (needs ANTHROPIC_API_KEY in .env)
.venv\Scripts\python -m mcp_server.server                           # MCP server (stdio) for Claude Desktop / Claude Code
npx.cmd newman run postman/dispute-desk.postman_collection.json -e postman/local.postman_environment.json --folder Core --folder Webhooks --folder Flows
```

The Newman "Flows" folder resets the demo data first, then runs the following:
- approvals (including a refused self-approval and a refused never-list action);
- the four dispute actions;
- idempotent intake;
- the spend guard.

## What's inside

| Part | Where | Plain words |
|---|---|---|
| Deadline engine | `desk/rules_engine.py`, `data/rules.csv` | Code picks the one rule that fits and computes the due date. Rules not yet checked against their primary source carry a ⚠️ verify flag. |
| Code pre-sort | `desk/presort.py` | A free first sort from structured fields, so every case has a type and clock before any AI runs. |
| Triage agent | `desk/agent.py` | Claude reads the case through six tools and proposes; code decides the clock and the permission. |
| Autonomy gate and approvals | `desk/gate.py`, `desk/actions.py`, `policy/autonomy.yaml` | Acts alone on safe steps; money moves wait for the right approver by amount; a never-list is refused. |
| Spend guard | `desk/spend_guard.py` | Checks each AI-agent payment against the customer's mandate (7 checks), issues a signed receipt and logs it in a hash chain. |
| Evidence and win-chance | `desk/evidence.py`, `desk/win_chance.py` | One evidence pack per case; a modeled strong / medium / weak score with reasons. |
| Reason codes, connectors | `desk/reason_codes.py`, `desk/connectors.py` | One reason-code list across networks and PSPs; mock order, courier and helpdesk connectors. |
| Rules retrieval (RAG) | `desk/retrieval/`, `evals/run_retrieval.py` | The "Ask the rules" box: finds rules by meaning and keywords, then answers only from them, with a citation, or says "not found". Three search methods measured on 20 questions; see [docs/retrieval_decision.md](docs/retrieval_decision.md). |
| API, MCP, Postman | `api/main.py`, `mcp_server/`, `postman/`, `openapi/` | One logic core, several doors. |
| Pilot website | `site/` | The public-facing pilot site: twelve static pages (including Brand and a preview of the feature animations), light and dark modes, and a scrolling prototype notice. The web app copies it in when it starts, so it opens at http://localhost:3000 and its "Live desk" link reaches the desk. Edit it in `site/` and rebuild with `.venv\Scripts\python site/tools/build_pages.py`; see [docs/website_sections.md](docs/website_sections.md). |
| Web app | `web/` | The desk screens under `/desk`: queue, case detail, approvals, new case, agent payments, rules. It also serves the website at `/` (copied from `site/` by `web/scripts/sync-site.mjs`). |
| Practice guides | `docs/practice/` | Beginner guides, starting at `00_start_here.md`: call the API in Postman, create your own API (FastAPI, then n8n), and build the intake agent in n8n. |
| Agents and APIs, explained | `docs/how_fendr_uses_agents_and_apis.md` | Where each agent and API is used, why, and whether the desk could work without it. |

To use the tools from Claude Desktop, add this to its MCP settings (adjust the path):

```json
{"mcpServers": {"dispute-desk": {"command": "E:\\path\\to\\payments-dispute-desk\\.venv\\Scripts\\python.exe",
  "args": ["-m", "mcp_server.server"], "cwd": "E:\\path\\to\\payments-dispute-desk"}}}
```

**What exists already, and the difference:**
- Adyen handles UPI disputes for its own merchants.
- Pine Labs' Grantex keeps audit trails for P3P agent payments.
- Card dispute tools (Chargeflow, Justt, Forter) do not cover UPI.

This desk aims to be provider-neutral, across UPI and cards, with agent-payment evidence. See [docs/competitor_analysis.md](docs/competitor_analysis.md).

**How numbers are labeled here:**
- *measured*: from this project's own runs on synthetic data;
- *reported*: from a cited source;
- *modeled/targeted*: an assumption or goal.

License: MIT.
