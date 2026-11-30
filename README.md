# Merchant Dispute and Complaint Desk

> **Prototype on synthetic data; no production users.** All merchants, payment providers, agent platforms and customers in this project are fictional. No real card numbers or customer data are used.

A prototype exploring how a merchant's operations team could resolve UPI and card payment problems in one place, and how evidence from AI-agent payments could reach the dispute.

**What it does (in progress):** takes a failed payment, chargeback, UPI complaint or mandate complaint from any payment provider; classifies it; starts the governing clock with a cited rule (computed by code, never by the AI); builds an evidence pack, including what a customer allowed their AI agent to buy; and recommends refund, accept or fight, acting only at the level the autonomy ladder allows.

**Status:** Day 1 of a 2-day build. See [PRD.md](PRD.md), [PLAN.md](PLAN.md) and [BUILD_LOG.md](BUILD_LOG.md). Run instructions, the eval scorecard and screenshots will be added as the build progresses.

## Run it (so far)

```powershell
.venv\Scripts\python -m scripts.init_db        # builds data/desk.db: rules table + synthetic cases, prints counts
.venv\Scripts\python -m scripts.export_review  # writes data/samples/review_10.md (plain-language explainers; --ids for any cases)
.venv\Scripts\python -m pytest -q              # 36 checks: data, deadline engine, gate, evidence, tools, API, explainers (no AI calls)
.venv\Scripts\python -m scripts.run_case C-0065 --model haiku   # one live AI triage with a full trace (needs ANTHROPIC_API_KEY in .env)
.venv\Scripts\python -m uvicorn api.main:app --reload            # REST API; open http://127.0.0.1:8000/docs
.venv\Scripts\python -m mcp_server.server                        # MCP server (stdio) for Claude Desktop / Claude Code
npx newman run postman/dispute-desk.postman_collection.json -e postman/local.postman_environment.json --folder Core --folder Webhooks
```

To use the tools from Claude Desktop, add this to its MCP settings (adjust the path):

```json
{"mcpServers": {"dispute-desk": {"command": "E:\\path\\to\\payments-dispute-desk\\.venv\\Scripts\\python.exe",
  "args": ["-m", "mcp_server.server"], "cwd": "E:\\path\\to\\payments-dispute-desk"}}}
```

**How numbers are labeled here:** *measured* (from this project's own eval runs on synthetic data), *reported* (from a cited source) or *modeled/targeted* (an assumption or goal).

License: MIT.
