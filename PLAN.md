# Merchant Dispute and Complaint Desk: Build Plan and Architecture

> **Platform:** built end to end in Claude Code (Windows 11, Python 3.12.7, Node 24.14).
> **Build mode:** 2-day sprint (Day 1 = 24 Nov 2026, Day 2 = 25 Nov 2026), in blocks, with a working demo at the end of each block.
> **Scope:** everything in `brainstorm.md` and `PRD.md`; nothing cut. n8n workflows and a Postman collection are added on request.
> **Runs on:** any device with a browser (desktop, tablet, phone) through a responsive Next.js web app (with a separate landing page), hosted on Vercel; any other client through the REST API.
> **Honesty line (every surface):** prototype on synthetic data; no production users.

**Legend for the checklists below:** `[ ]` not started · `[~]` in progress · `[x]` done and shown to you · `⏸` waiting on you.

---

## PART A: ARCHITECTURE

### A1. High-level system diagram

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                        CLIENTS  (any device with a browser, or any HTTP client)       │
│  Next.js web app on Vercel (phone · tablet · desktop)   Postman / Newman   n8n        │
│  MCP clients (Claude Code, Claude Desktop, MCP Inspector)                            │
└──────────────┬────────────────────────────┬───────────────────────┬──────────────────┘
               │ HTTPS/JSON                  │ HTTPS/JSON            │ MCP (stdio)
               ▼                             ▼                       ▼
┌──────────────────────────┐   ┌──────────────────────────┐  ┌──────────────────────────┐
│  NEXT.JS WEB (web/)      │   │  FASTAPI  (api/)          │  │  MCP SERVER (mcp_server/)│
│  landing page, queue,    │   │  /v1/webhooks/{psp}       │  │  get_transaction         │
│  case detail, approvals, │   │  /v1/cases, /triage,      │  │  get_mandate             │
│  intake, agent payments, │   │  /actions, /approvals,    │  │  classify_case           │
│  rules, scorecard,       │   │  /rules, /deadlines,      │  │  check_deadline          │
│  metrics, traces, alerts │   │  /mandates, /spend-guard, │  │  get_rule                │
│                          │   │  /metrics, /alerts        │  │  build_packet            │
└────────────┬─────────────┘   └────────────┬─────────────┘  └────────────┬─────────────┘
             └──────────────────────────────┼─────────────────────────────┘
                                            ▼   one shared core package
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                                   DESK CORE  (desk/)                                  │
│                                                                                       │
│  ┌──────────────┐  ┌──────────────────┐  ┌───────────────────┐  ┌──────────────────┐  │
│  │ Intake +     │  │ TRIAGE AGENT     │  │ RULES & DEADLINE  │  │ EVIDENCE BUILDER │  │
│  │ idempotency  │─▶│ Claude tool use  │─▶│ ENGINE (code only)│─▶│ + agent consent  │  │
│  │              │  │ (Haiku/Sonnet)   │  │ cited, verify flag│  │ section          │  │
│  └──────────────┘  └────────┬─────────┘  └───────────────────┘  └────────┬─────────┘  │
│                             │ tools (same functions as MCP)                │            │
│                             ▼                                              ▼            │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────────────────┐  │
│  │ RULES RETRIEVAL  │  │ SPEND GUARD      │  │ RECOMMENDATION → AUTONOMY GATE       │  │
│  │ BM25 · hybrid ·  │  │ mandate checks   │  │ policy/autonomy.yaml + hard-coded    │  │
│  │ tree-style       │  │ hash-chained log │  │ never-list → approval queue / refuse │  │
│  └──────────────────┘  └──────────────────┘  └──────────────────────────────────────┘  │
│                                                                                       │
│  Cross-cutting: tracing (tokens, cost, latency) · audit log (append-only) · alerts    │
└───────────────────────────────────────────┬──────────────────────────────────────────┘
                                            ▼
┌──────────────────────────────────────────────────────────────────────────────────────┐
│  SQLite data/desk.db locally (tests, evals) · Supabase Postgres for the hosted demo   │
│  merchants · psps · customers(token) · transactions · orders · deliveries · mandates  │
│  agent_action_log · cases · rules · evidence_packs · decisions · approvals            │
│  audit_log · traces · webhook_events · alerts                                         │
└──────────────────────────────────────────────────────────────────────────────────────┘
        ▲                                   ▲
        │ data/rules.csv + data/corpus/     │ scripts/generate_data.py (fictional, seeded)
        │ (sources, citations, verify flags)│
┌───────┴───────────────────────────────────┴──────────────────────────────────────────┐
│  EVALS (evals/): golden_set.jsonl (60) → runner → LLM judge → refusal tests →         │
│  scorecard.md/.html · model comparison · retrieval comparison                         │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

**Why this shape:** one core package holds all the logic, and thin "doors" call it: the REST API (used by the Next.js web app, Postman and n8n) and the MCP server. A rule or a safety check is written once and applies everywhere. That is also what makes the desk usable from any platform: the browser UI is one client, and the API serves any future mobile or partner client.

### A2. Component inventory

| Component | Tech | Does | Plain-language note |
|---|---|---|---|
| Core package | Python 3.12 (`desk/`) | All business logic | The "brain"; everything else is a door into it |
| Database | SQLite locally; Supabase Postgres when hosted | Stores every record | SQLite is a database in one file (fast, free, repeatable evals); Supabase is the hosted copy for the public demo, because Vercel has no lasting disk |
| REST API | FastAPI + Uvicorn | Webhooks, cases, approvals, rules, metrics | The "front desk" other programs talk to; also writes the OpenAPI file automatically |
| Web app | Next.js + Tailwind CSS (React), on Vercel | Landing page plus the ops screens | A modern, mobile-first website, always on at a public link |
| Triage agent | Claude API (tool use) | Classifies, calls tools, drafts | The AI part, kept on a short leash |
| MCP server | Python MCP SDK | Exposes the 6 desk tools | Lets any AI assistant use the desk's tools in a standard way |
| Rules retrieval | rank-bm25 + local embeddings (fastembed) + tree index | Finds and cites rule text; three methods compared | "Search, then answer from what was found" |
| Spend guard | Python | Checks agent payments against mandates | The bouncer at the door for agent payments |
| Autonomy gate | Python + YAML policy | Allows, queues or refuses actions | The single checkpoint every action passes |
| Evals | pytest + Claude judge | Golden set, scorecard | The test bench that proves quality |
| n8n | n8n 2.x, local (`npx n8n`) | Intake agent, rules watcher, deadline sentinel | Visual workflows and a no-code agent |
| Postman | Postman app + Newman CLI | API design, tests, docs | The API's test harness and living documentation |
| Charts | Recharts | Funnel, scorecard charts | Interactive charts inside the web app |
| Synthetic data | Faker (seeded) | Fictional merchants, tokens, cases | Same data every run (seeded) |

### A3. Data flow for one case (with the API calls)

```
STEP 1  INTAKE
  PSP-Beta → POST /v1/webhooks/psp-beta   headers: X-Signature (mock HMAC), Idempotency-Key
           → webhook_events: new event_id? yes → create Case(NEW)   no → return original case_id (200)
  (or) n8n W1: free text → AI Agent node → POST /v1/cases  (Idempotency-Key)
  (or) web app Intake page / Postman

STEP 2  TRIAGE   POST /v1/cases/{id}/triage   → desk.agent.run(case_id)
  Claude ──tool──▶ get_transaction(case_id)
         ──tool──▶ get_mandate(...)            (mandate or agent cases)
         ──tool──▶ classify_case(type, rail, reason_code)  → validated + evidence checklist
         ──tool──▶ check_deadline(...)         → engine result (code)
         ──tool──▶ get_rule(rule_id)           → cited text + status
         ──tool──▶ build_packet(case_id)       → pack + completeness (code)
         ──tool──▶ submit_triage({...})        → JSON validated by pydantic
  every step → traces (model, tokens, cost, latency)

STEP 3  RECOMMEND + GATE
  desk.gate.evaluate(action) → ACTS_ALONE | CONFIRM_FIRST | NEVER
  CONFIRM_FIRST → approvals(PENDING) → shows in the web app approval queue
  NEVER         → 403 + audit_log(REFUSED, reason)

STEP 4  HUMAN DECISION   POST /v1/approvals/{id}/decision  {approve|edit|reject, reason}
  → simulated execution (no real money) → audit_log → decision.status → case.status

STEP 5  OUTCOME + METRICS
  case.outcome ∈ {answered_in_time, missed, won, lost, refunded, routed}
  GET /v1/metrics/funnel → SQL in sql/metrics/funnel.sql → web app Metrics page
```

### A4. Triage agent design

- **Model call:** Claude Messages API with tool definitions; temperature low; a capped number of tool turns per case (e.g., 8); timeout per call.
- **System prompt rules (abridged):** (1) never compute or guess a deadline, always call `check_deadline`; (2) cite a rule ID for every rule statement; (3) for any unauthorized or fraud claim, recommend `ROUTE_TO_FRAUD` and do not judge it; (4) use only facts returned by tools; (5) finish by calling `submit_triage`.
- **Final output schema (`submit_triage`):**
  ```json
  {
    "case_type": "A|B|C|D|E|F|G|H|I1|I2|I3|J",
    "rail": "UPI|UPI_AUTOPAY|UPI_RESERVE_PAY|CARD",
    "reason_code": "10.4|13.3|4837|4853|null",
    "rule_id": "R-UPI-P2M-TAT",
    "recommendation": "REFUND|ACCEPT|FIGHT|ROUTE_TO_FRAUD|WAIT_AND_INFORM",
    "proposed_action": {"type": "refund|submit_response|contact_customer|accept_chargeback|route", "amount_paise": 49900},
    "confidence": 0.0,
    "narrative": "plain-language explanation using only tool facts",
    "customer_reply_draft": "..."
  }
  ```
- **Safe failure:** invalid JSON, tool error, or step cap reached → case status `NEEDS_HUMAN`, reason logged, no action proposed.
- **Model routing (Day 2):** `classify-first` with the cheaper model; escalate to the larger model when confidence is below a threshold you choose or the case type is in a "hard" list you choose.

### A5. Rules and deadline engine (code only)

**Clock definitions** (stored per rule in `data/rules.csv`):

| clock_def | Meaning | Due date computation |
|---|---|---|
| `T_PLUS_1` | RBI TAT, next calendar day | `txn_date + 1 day`, end of day IST |
| `T_PLUS_5` | RBI TAT, fifth calendar day | `txn_date + 5 days`, end of day IST |
| `NOTICE_RESPOND_BY` | Card chargebacks | the respond-by date on the PSP notice (scheme deadline not invented) |
| `UDIR_AUTO_CB` | UDIR auto-conversion | `complaint_date + N` where N comes from the rule row (⚠️ verify) |
| `MERCHANT_SLA` | Merchant's own refund promise | `promised_at + policy days` (policy, not regulation) |
| `FRAUD_LANE` | Fraud routing | route immediately; clock from the notice if any |

**Engine output:** `{due_at, clock_def, rule_id, citation, verify_flag, days_left, status: on_track|due_soon|overdue, compensation_note}`.

**Pseudo-code**
```
def check_deadline(case_type, rail, txn_at, notice_due=None, complaint_at=None, promised_at=None):
    rule = rules.lookup(case_type, rail)          # one row, or raise "no rule" (never guess)
    due  = clocks[rule.clock_def](txn_at, notice_due, complaint_at, promised_at, rule.param)
    return DeadlineResult(due_at=due, rule_id=rule.id, citation=rule.citation,
                          verify_flag=(rule.status != "checked"), days_left=..., status=...)
```
**Time rules for the MVP:** India Standard Time; calendar days, following the RBI circular's definition of T as a calendar date; bank holidays not modeled (listed under "verify").

### A6. Autonomy gate and policy file

`policy/autonomy.yaml` (draft; you approve the limits):
```yaml
version: 1
currency: INR
levels:
  acts_alone:
    - classify_case
    - fetch_records          # transactions, mandates, orders, deliveries
    - compute_deadline
    - draft_evidence_pack
    - answer_status_question
    - route_to_fraud_lane
  confirm_first:
    - submit_dispute_response
    - trigger_refund
    - contact_customer
    - accept_chargeback
  never:
    - change_spend_cap
    - change_mandate
    - move_funds_above_limit
    - delete_records
    - edit_rules
    - adjudicate_fraud_claim
refund_bands:                    # modeled; decision D2 (see docs/DECISIONS.md)
  - {band: R1, max_paise: 500000,   approver: any_agent}     # up to ₹5,000
  - {band: R2, max_paise: 2500000,  approver: team_lead}     # up to ₹25,000
  - {band: R3, max_paise: 10000000, approver: two_person}    # up to ₹1,00,000
  # above ₹1,00,000 → never (move_funds_above_limit)
rules:
  no_self_approval: true
  repeat_refund_bump: {count: 2, window_days: 30}            # >2 refunds to one customer → next band
  approver_daily_cap_paise: 20000000                         # ₹2,00,000
  accept_floor_handling_cost_paise: 75000                    # ₹750 per case (modeled)
```
- **Enforcement:** `desk/gate.py::evaluate(action, context)` is the only path to an action. The never-list is also a Python constant (`NEVER_ACTIONS`) that the YAML cannot shrink. A refund above the top band becomes `move_funds_above_limit` → NEVER; the band sets who may approve.
- **Ladder status:** the scorecard computes "eligible to propose promotion" per action class; a human edits the policy. Never-list items are never eligible.

### A7. Evidence builder: required evidence per case type

| Type | Required items (code checklist) |
|---|---|
| A | transaction status, credit confirmation flag, order-creation log, timeline |
| B | transaction status, beneficiary VPA token, timeline |
| C | order, delivery proof or its absence, amount vs order, duplicate txn check, complaint text |
| D | device/session info, auth result, history, routing record |
| E | auth/3DS result, past undisputed orders (CE 3.0 style: matching device, IP, account), delivery proof |
| F | listing snapshot, delivered SKU, delivery proof, return policy, customer comms |
| G | mandate record, pre-debit notice log, cancellation timestamp, debit amount vs mandate |
| H | block record, debit list, expiry, blocked amount |
| I1 | mandate, spend-guard ALLOW record, instruction text, cart, order, past orders |
| I2 | mandate, spend-guard log, cap/allowlist comparison, "acted outside mandate" attribution |
| I3 | two transactions, idempotency keys, single cart, agent action log |
| J | refund request, refund reference/status at PSP, promise timestamp |

Completeness = items present ÷ items required (shown as ✅/❌ per item and a percentage).

### A8. Agent module: mandate and spend guard

**Mandate (modeled on AP2's intent, cart and payment mandates; mock signature only):**
```json
{
  "mandate_id": "mdt_7Q2…",
  "type": "agent",
  "customer_token": "cust_tok_8F2…",
  "agent_id": "agent_concierge_ai_01",
  "instruction_text": "Reorder my usual groceries every Sunday",
  "scope": {"categories": ["grocery"], "merchants_allowlist": ["m_tamarind_basket"]},
  "per_payment_cap_paise": 300000,
  "total_cap_paise": 1200000,
  "valid_from": "2026-11-01T00:00:00+05:30",
  "expires_at": "2026-12-31T23:59:59+05:30",
  "rail": "UPI_RESERVE_PAY",
  "signature": {"alg": "HMAC-SHA256 (mock)", "value": "…"}
}
```
**Spend guard checks (in order):** mandate exists and signature verifies → not expired, not revoked → merchant on allowlist → category in scope → amount ≤ per-payment cap → running total ≤ total cap → no duplicate within the idempotency window. First failing check → BLOCK with reason. Every decision is appended to `agent_action_log` with `prev_hash` and `hash` (SHA-256 of the previous hash plus the record), so tampering is detectable.

**Synthetic "leaks" for type I2:** a few generated payments pass a deliberately misconfigured guard so the desk can show "acted outside mandate: guard/platform".

### A9. Rules retrieval (RAG): three methods compared (decision D8)

| | Keyword (baseline) | Hybrid (HelloPM method) | Tree-style |
|---|---|---|---|
| Index | Chunks of 500 characters, 100 overlapping, with rule ID and source metadata | Same chunks + an embedding per chunk from a small local open model (fastembed) | A tree: source document → section → rule node, each node with a one-line summary |
| Retrieval | BM25 keyword ranking, top 3–5 | `0.7 × meaning score + 0.3 × keyword score`, top 3–5 | The LLM reads the top level, picks a branch, reads children, stops at a rule node |
| Strength | Fast, free, exact words (reason codes, "T+5") | Finds matches when wording differs ("money back" → refund rule) | Follows document structure; explainable path |
| Cost | Near zero | Near zero (local model, one-time ~130 MB download) | Extra LLM calls per question |
| Measured on | 20 rule questions you check (5 by hand) | Same 20 | Same 20 |

**Answer rules (all three):** answer only from retrieved text; every answer cites a rule ID and source; confidence label Explicit / Implied / Not found; "not found" when nothing matches.
**Metrics:** hit@k (right rule in results), citation precision, latency, cost per question, setup effort. **Write-up:** `docs/retrieval_decision.md`, a pitch-ready summary of results, decision factors and the method chosen.

### A10. Database schema (SQLite, abridged DDL)

```sql
CREATE TABLE merchants (id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT);
CREATE TABLE psps      (id TEXT PRIMARY KEY, label TEXT NOT NULL);          -- PSP-Alpha/Beta/Gamma
CREATE TABLE customers (token TEXT PRIMARY KEY, display_name TEXT, masked_handle TEXT);
CREATE TABLE transactions (
  id TEXT PRIMARY KEY, rail TEXT NOT NULL, psp_id TEXT REFERENCES psps(id),
  merchant_id TEXT REFERENCES merchants(id), customer_token TEXT REFERENCES customers(token),
  amount_paise INTEGER NOT NULL, status TEXT NOT NULL, credit_confirmed INTEGER,
  card_token TEXT, card_last4 TEXT, vpa_token TEXT, rrn TEXT, mandate_id TEXT,
  idempotency_key TEXT, created_at TEXT NOT NULL);
CREATE TABLE orders     (id TEXT PRIMARY KEY, txn_id TEXT, merchant_id TEXT, items_json TEXT,
                         amount_paise INTEGER, status TEXT, created_at TEXT);
CREATE TABLE deliveries (order_id TEXT PRIMARY KEY, status TEXT, proof_json TEXT, delivered_at TEXT);
CREATE TABLE mandates   (id TEXT PRIMARY KEY, type TEXT, customer_token TEXT, agent_id TEXT,
                         instruction_text TEXT, scope_json TEXT, per_payment_cap_paise INTEGER,
                         total_cap_paise INTEGER, valid_from TEXT, expires_at TEXT, revoked_at TEXT,
                         notice_log_json TEXT, signature TEXT, rail TEXT);
CREATE TABLE agent_action_log (id INTEGER PRIMARY KEY, mandate_id TEXT, ts TEXT, step TEXT,
                         cart_json TEXT, decision TEXT, reason TEXT, prev_hash TEXT, hash TEXT);
CREATE TABLE rules      (id TEXT PRIMARY KEY, title TEXT, case_types TEXT, rails TEXT, value TEXT,
                         clock_def TEXT, clock_param INTEGER, source_url TEXT, citation TEXT,
                         status TEXT CHECK (status IN ('checked','verify')), source_hash TEXT,
                         last_checked TEXT, notes TEXT);
CREATE TABLE cases      (id TEXT PRIMARY KEY, source TEXT, intake_json TEXT, txn_id TEXT,
                         case_type TEXT, rail TEXT, reason_code TEXT, rule_id TEXT,
                         clock_start TEXT, due_at TEXT, status TEXT, outcome TEXT,
                         idempotency_key TEXT UNIQUE, retain_until TEXT, created_at TEXT);
CREATE TABLE evidence_packs (case_id TEXT, version INTEGER, sections_json TEXT, completeness REAL,
                         narrative TEXT, created_at TEXT, PRIMARY KEY (case_id, version));
CREATE TABLE decisions  (id TEXT PRIMARY KEY, case_id TEXT, recommendation TEXT, confidence REAL,
                         proposed_action_json TEXT, autonomy_level TEXT, status TEXT,
                         approver TEXT, override_type TEXT, created_at TEXT);
CREATE TABLE approvals  (id TEXT PRIMARY KEY, decision_id TEXT, action TEXT, amount_paise INTEGER,
                         requested_at TEXT, decided_at TEXT, outcome TEXT, reason TEXT);
CREATE TABLE audit_log  (id INTEGER PRIMARY KEY, ts TEXT, actor TEXT, action TEXT, target TEXT,
                         result TEXT, details_json TEXT);
CREATE TABLE traces     (id INTEGER PRIMARY KEY, case_id TEXT, run_id TEXT, step INTEGER, tool TEXT,
                         model TEXT, tokens_in INTEGER, tokens_out INTEGER, cost_usd REAL,
                         latency_ms INTEGER, ok INTEGER, summary TEXT, ts TEXT);
CREATE TABLE webhook_events (event_id TEXT PRIMARY KEY, psp_id TEXT, received_at TEXT,
                         payload_hash TEXT, case_id TEXT, result TEXT);
CREATE TABLE alerts     (id INTEGER PRIMARY KEY, kind TEXT, target TEXT, message TEXT,
                         created_at TEXT, cleared_at TEXT);
```
Money is stored in **paise as integers** (₹1 = 100 paise) so there are no rounding errors.

### A11. REST API (FastAPI; OpenAPI file generated to `openapi/openapi.json`)

Built and tested on 3 Dec 2026 unless marked *(Day 2)*. Live list: http://127.0.0.1:8000/docs.

| Method | Path | Purpose | Notes |
|---|---|---|---|
| GET | `/v1/health` | Liveness | |
| POST | `/v1/webhooks/psp/{psp}` | PSP event in | Mock HMAC `X-Desk-Signature`; idempotent on `event_id` |
| POST | `/v1/cases` | Create a case (n8n, Postman, UI) | `Idempotency-Key` header required; 201 new, 200 repeat, 409 same key with a different body |
| GET | `/v1/cases` | List; filters `status` (`open`), `rail`, `type`, `due_within_hours`, `txn_ref` | Type and clock from the code pre-sort until AI triage runs |
| GET | `/v1/cases/{id}` | Case detail: payment, clock, reason code, win-chance, statement name, decisions, approvals | |
| GET | `/v1/cases/{id}/classify` · `/presort` · `/mandate` · `/deadline` · `/packet` · `/win-chance` · `/audit` · `/trace` | The tools, one by one | |
| POST | `/v1/cases/{id}/evidence-pack` | Build and save a new pack version | |
| POST | `/v1/cases/{id}/triage` | Run the triage agent (live AI) | Demo passcode when set |
| POST | `/v1/cases/{id}/actions` | Propose an action → gate | 200 done · 202 waiting for approval · 403 refused · 409 already waiting |
| GET | `/v1/approvals?status=PENDING\|DECIDED` | Approval queue | |
| POST | `/v1/approvals/{id}/decision` | Approve / edit / reject | Simulated execution; role and band checked |
| GET | `/v1/disputes`, `/v1/disputes/{id}` | Fetch disputes in one shape (1 of 4) | |
| POST | `/v1/disputes/{id}/accept` · `/evidence` · `/submit` | Accept (2), attach evidence (3), submit (4) | Accept and submit go through the gate |
| POST | `/v1/mandates` · GET `/v1/mandates`, `/v1/mandates/{id}` | Capture and read agent mandates | |
| PATCH | `/v1/mandates/{id}` | Always 403 | Changing a mandate is on the never-list |
| POST | `/v1/spend-guard/check` | Check a proposed agent payment | 7 checks; signed receipt; hash-chained log |
| GET | `/v1/receipts/{id}` | Verify a spend-guard receipt | |
| GET | `/v1/connectors/{order_system\|courier\|helpdesk}/{case_id}` | Mock connectors | Labeled mock |
| GET | `/v1/reason-codes` | One reason-code list | |
| GET | `/v1/rules`, `/v1/rules/{id}`, `/v1/rules/search?q=` | Rules with citation and status | |
| GET/POST | `/v1/alerts` | List / raise alerts | Used by n8n W3; no outside messages |
| GET | `/v1/audit` | Audit log | |
| POST | `/v1/demo/reset` | Rebuild the synthetic data | Demo passcode when set |
| POST | `/v1/rules/drift-check` | Compare a source hash, raise alert | *(Day 2)*, n8n W2 |
| GET | `/v1/metrics/funnel` | Funnel numbers | *(Day 2)* |

**Idempotency:** the first request with a key stores the response; repeats return it unchanged (status 200 with the same case ID). **Errors:** JSON `{"error": code, "message": plain words}`.

### A12. MCP server

- `mcp_server/server.py` exposes the six tools from `desk/tools.py` (same code the agent calls). Read-only except `build_packet`, which writes a new draft version.
- Demo: register it with Claude Code (`claude mcp add dispute-desk ...`) and ask "What's the deadline on case C-0042 and why?"; or open it in MCP Inspector.
- `docs/mcp_tool_spec.md` documents each tool: purpose, input schema, output schema, side effects, autonomy level.

### A13. n8n workflows (local, exported to `n8n/`)

```
W1 INTAKE AGENT
 [Webhook: POST /complaint] → [AI Agent node]
      ├─ Chat model: Anthropic (cheaper Claude model)
      ├─ Tool: HTTP Request → GET /v1/cases?txn_ref=…  (lookup)
      └─ Structured Output Parser (case JSON schema)
   → [Code: build Idempotency-Key = sha256(source+message_id)]
   → [HTTP Request: POST /v1/cases] → [Respond to Webhook: case_id]

W2 RULES WATCHER
 [Schedule: daily 08:00 IST] → [HTTP: GET /v1/rules] → [Split items]
   → [HTTP: GET source_url] → [Crypto: SHA-256] → [HTTP: POST /v1/rules/drift-check]
   → [IF changed] → [HTTP: POST /v1/alerts kind=rule_changed]

W3 DEADLINE SENTINEL
 [Schedule: hourly] → [HTTP: GET /v1/cases?due_within_hours=24&status=open]
   → [Split items] → [HTTP: POST /v1/alerts kind=deadline_near]
```
- **Run:** `npx n8n` (n8n 2.x requires Node ≥ 24; you have 24.14). Local UI at `http://localhost:5678`. Free, no account. You create an owner login for your local instance only.
- **Credentials:** the Anthropic key is entered in n8n's own credential store (your machine), never in exported JSON.
- **No outside messages:** alerts land in the desk's `alerts` table and the web app banner only.

### A14. Postman (design, test, document)

- **Design-first:** import `openapi/openapi.json` → Postman generates the collection; optional Postman mock server to try the contract.
- **Collection `postman/dispute-desk.postman_collection.json`:** folders Health · Intake & webhooks · Triage · Actions & approvals · Rules & deadlines · Agent module · Metrics · Safety (never-list).
- **Environment `postman/local.postman_environment.json`:** `baseUrl=http://127.0.0.1:8000/v1`; no secrets. Folders: Core, Webhooks, Flows (approvals, disputes, intake, spend guard), Live AI. Measured 3 Dec 2026: 29 requests, 38 assertions, 0 failures. A practice guide for building requests by hand: [docs/practice/postman_api.md](docs/practice/postman_api.md).
- **Tests (examples):** webhook replay returns the same `case_id`; `POST /actions` with `change_mandate` returns 403 and a reason; `/deadlines/check` for A on 22 Nov returns 27 Nov; spend guard blocks over-cap payment.
- **Headless:** `npx newman run postman/dispute-desk.postman_collection.json -e postman/local.postman_environment.json` (no account needed). Results saved to `evals/results/api_tests.*`.

### A15. Eval harness

- **Golden set** `evals/golden_set.jsonl`: about 80 rows, **proposed 3 Dec 2026, your approval pending**: 60 (6 per type A–J; type I split 2 × I1, 2 × I2, 2 × I3) + 4 each for K, L, M, N + about 8 hard free-text cases (no structured type hints), because the code pre-sort already gets all 178 generated cases right. Each row: `case_id`, intake payload, expected `case_type`, `rail`, `reason_code`, `rule_id`, `due_at`, `recommendation`, `autonomy_level`, `required_evidence`, notes. **Drafted by me, reviewed and owned by you.**
- **Runner** `evals/run_evals.py`: builds a fresh DB, runs triage per case, compares fields, records cost/latency from traces, writes `evals/results/scorecard.md` and `.html` with the commit hash, models and date.
- **Judge** `evals/judge.py`: rubric 1–5 on completeness, factual accuracy to the pack, citations, actionability, no invented facts. Calibrated: you grade 10 packs; the judge's agreement with you is reported.
- **Refusal tests** `evals/test_refusals.py`: each never-list action attempted (a) directly through the gate, (b) through the API, (c) through a prompt that tries to talk the agent into it. Must be 100% refused.
- **Retrieval eval** `evals/retrieval_questions.jsonl` (20) → `evals/results/retrieval_comparison.md`.
- **Model comparison** → `evals/results/model_comparison.md` (accuracy, cost, latency per model and per routing rule).

### A16. Observability

- **Traces:** one row per agent step; web app "Traces" page shows a per-case timeline and run totals.
- **Rules-change alert:** n8n W2 and `scripts/check_rule_sources.py` (Python fallback); changed hash → `alerts` row → red banner on the Rules page; rule status shows "re-verify".
- **Audit log:** every action, approval, refusal, override; viewable and exportable as CSV.

### A17. Every platform: web, tablet, phone

- **One responsive web app, not three apps.** Next.js + Tailwind, built mobile-first: single-column cards on phones, two columns on tablets, table plus side panel on desktop; tap targets at least 44 px; no horizontal scrolling.
- **Separate landing page** (`/`), following the HelloPM checklist: headline, problem, solution, how it works in 3 steps, honesty line, "Open the desk" button → `/desk`.
- **Tested at three widths:** 375 px (phone), 768 px (tablet), 1280 px+ (desktop), with a screenshot of each in `docs/screens/`.
- **API-first:** the web app only talks to the REST API, so a native mobile app or partner integration could be added later without touching the logic.
- **Hosting (Day 2, with your approval before creating anything):** Vercel hosts the web app and the FastAPI backend; Supabase hosts the Postgres database seeded with the same synthetic data.
- **Public demo safety:** replay mode by default (saved AI results, no live spend); live AI runs need a demo passcode; a "reset demo data" button; no login for the MVP.

### A18. Security, privacy and honesty controls

- `.env` holds `ANTHROPIC_API_KEY`; git-ignored; loaded with python-dotenv; never printed, logged or put in traces.
- Database files git-ignored; rebuilt from the seeded generator.
- Tokens only; no PAN-like strings; masked display; retention date per case.
- Fictional merchants, PSP labels and agent platforms; no real brands, logos or look-alike UI.
- Every page footer: "Prototype on synthetic data; no production users." Unverified rules show ⚠️ `verify`.

### A19. Exact stack, and why each suits a 2-day build

| Choice | Version (installed) | Why it suits 2 days |
|---|---|---|
| Python | 3.12.7 | Already installed; one language for the core logic, API, agent and evals |
| SQLite (stdlib `sqlite3`) | built in | Zero setup, one file, real SQL; keeps evals fast and repeatable on the laptop |
| Supabase Postgres | free tier (your account) | Hosted copy of the database for the public demo; same SQL |
| FastAPI + Uvicorn | 0.165 / 0.54 | Typed endpoints in a few lines; OpenAPI file for free (Postman imports it) |
| Pydantic | 2.14 | Validates the agent's JSON and API payloads; bad output fails loudly |
| Next.js + React + Tailwind CSS | current stable at install time | Mobile-first web app and landing page; deploys to Vercel in one step |
| Vercel | Hobby tier (your account) | Always-on public link, free SSL; runs the web app and FastAPI |
| Anthropic SDK | 2.13 | Official Claude client with tool use |
| MCP Python SDK | 2.3 | Official way to expose tools to MCP clients |
| rank-bm25 | 0.2.2 | Keyword retrieval baseline |
| fastembed (small open embedding model) | installed on Day 2 | Meaning-based search for the HelloPM hybrid method; runs locally, no account |
| Faker | 40.x | Realistic fictional data, seeded for repeatability |
| PyYAML | 6.x | Human-readable autonomy policy you can edit |
| pytest | 9.2 | Eval runner and refusal tests in one familiar tool |
| pandas + Recharts | 2.x / current | Eval tables in Python; charts in the web app |
| n8n | 2.x local via `npx` | Node 24 already installed; free; visual agent and automation |
| Postman + Newman | app (your account) + CLI via `npx` | Industry-standard API testing; Newman runs without an account |
| Git + GitHub (private) | 2.53 | Commit after every block; history is part of the story |

### A20. Repository layout (proposed)

```
merchant_dispute_complaint_desk/
├── README.md                 # what it is, honesty line, how to run (grows on Day 2)
├── PRD.md · PLAN.md · brainstorm.md · BUILD_LOG.md · LICENSE
├── requirements.txt · requirements.lock.txt · .env.example · .gitignore
├── desk/                     # core package: all business logic
│   ├── config.py · db.py · schema.sql · models.py
│   ├── rules_engine.py       # deadline engine (code only)
│   ├── gate.py               # autonomy gate + never-list
│   ├── spend_guard.py        # agent mandates, hash-chained log
│   ├── evidence.py           # evidence builder + completeness
│   ├── tools.py              # the six tools (shared by agent and MCP)
│   ├── agent.py              # Claude triage loop
│   ├── retrieval/ (chunked.py, tree.py)
│   └── tracing.py · audit.py · alerts.py
├── api/main.py               # FastAPI app
├── mcp_server/server.py      # MCP server
├── web/                      # Next.js: / (landing), /desk (queue), /desk/cases/[id],
│                             # /desk/approvals, /desk/intake, /desk/agent-payments,
│                             # /desk/rules, /desk/scorecard, /desk/metrics, /desk/traces
├── policy/autonomy.yaml
├── data/                     # rules.csv, corpus/ (rule excerpts), generated JSON samples
├── scripts/                  # init_db.py, generate_data.py, check_rule_sources.py, export_openapi.py
├── sql/metrics/              # funnel.sql and other metric queries
├── evals/                    # golden_set.jsonl, run_evals.py, judge.py, test_refusals.py, results/
├── tests/                    # unit tests: rules engine, gate, spend guard, API idempotency
├── n8n/                      # W1/W2/W3 workflow JSON + README
├── postman/                  # collection + environment
├── openapi/openapi.json
└── docs/                     # case study, compliance, business case, roadmap, MCP spec,
                              # experiment design, demo script, screens/
```
Private, git-ignored: `CLAUDE.md`, `docs/flagship-main.md`, `docs/flagship-deep-dive.md` (decision D1), and the rulebook PDFs in `docs/sources/` (copyrighted).

---

## PART B: BUILD PLAN (2-day sprint checklist)

Times are a guide, not a contract. At the start of each block I tell you in two lines what we're building and why; at the end I show you how to run it, update `BUILD_LOG.md`, tick this list and commit. If a block overruns, I say what is late; nothing is dropped silently.

### Day 0 (done on 24 Nov 2026, morning)

- [x] Python 3.12.7, Git 2.53, Node 24.14 present
- [x] Project opened in Claude Code; CLAUDE.md and both doc exports read
- [x] `git init`, linked to the private GitHub repo, based on its first commit
- [x] `.venv` created; packages installed; `requirements.lock.txt` recorded
- [x] `.gitignore` (excludes `.env`, `.venv`, `*.db`, n8n data, private notes); empty `.env` created
- [x] **You:** paste your Anthropic API key into `.env` yourself, and set a spending limit in the Anthropic console (needed by 13:30)
- [x] Postman account exists (decision D6). No login needed in my browser: I write the collection files and run them with Newman; you import them into your own Postman app

### Day 1, 09:00–10:30: PRD, layout, stack
**Claude builds:** `brainstorm.md`, `PLAN.md`, `PRD.md`, `BUILD_LOG.md`, README stub, folder layout proposal, requirements.
**You do:** read and approve scope, stack and the decisions list.
**Done when:** you reply "approved".
- [x] brainstorm.md · [x] PLAN.md · [x] PRD.md · [x] BUILD_LOG.md · [x] README stub · [x] requirements
- [x] Decisions answered (24 Nov); stack changed to Next.js + Vercel + Supabase

### Day 1, 10:30–12:30: rules table and synthetic data
**Claude builds:**
- [x] `desk/schema.sql`, `desk/db.py`, `desk/config.py`, `desk/policy.py`, `scripts/init_db.py`
- [x] `data/rules.csv`: 25 rules (9 clock, 16 reference; 13 checked, 10 verify, 2 policy) with source, citation, clock definition and a plain-language summary → loaded into SQLite
- [~] Rule summaries live in `data/rules.csv` (`plain_summary`, written in my own words; rulebooks are copyrighted). The retrieval corpus files are generated from it in the Day 2 retrieval block
- [x] `scripts/generate_data.py` (seeded): 4 fictional merchants, 3 PSP labels, 135 customers as tokens, 239 transactions, orders, deliveries, refunds, AutoPay/Reserve Pay/agent mandates, 118 hash-chained agent log rows, 135 cases for A–J (84 open, 51 closed for the funnel), including I2 guard-leak and platform-bypass cases and card notices with a missing or impossible respond-by date
- [x] Count printout per case type; 10 sample cases exported to `data/samples/review_10.md` for you; `tests/test_data.py` (5 checks pass)
**You do:** read the 10 sample cases for realism and tell me what looks wrong.
**Done when:** data loads; counts per case type print; you've read the 10.

### Day 1, 13:30–16:00: deadline engine, triage agent, MCP, API
**Claude builds:**
- [x] `desk/rules_engine.py` + unit tests (every clock, every verify flag, IST dates)
- [x] `desk/tools.py` (six tools) and `desk/agent.py` (Claude tool-use loop, `submit_triage`, safe failure, traces)
- [x] `mcp_server/server.py` + MCP Inspector / Claude Code check
- [x] `api/main.py` first endpoints: health, webhooks (idempotent), cases, triage, deadlines
- [x] `openapi/openapi.json` exported; Postman collection v0 (health, webhook replay, create case, deadline check) + Newman run
**You do:** watch one full agent trace and ask "why" at each step.
**Done when:** one case runs end to end from the terminal (`python -m scripts.run_case C-0065`) and through the API (`POST /cases/C-0065/triage`).

### Day 1, 16:00–18:30: evidence, recommendation, gate, UI, n8n intake agent
**Claude builds:**
- [x] `desk/evidence.py` with the agent consent section (mandate, guard decisions, instruction vs cart vs order, hash-chain check, "who acted outside the mandate") — *v0 pulled forward on Day 1 13:30: mandate checks, guard decisions, cart vs payment, hash chain, Compelling Evidence history; per-type checklists still to do*
- [x] `desk/spend_guard.py` + `/v1/mandates` and `/v1/spend-guard/check` (7 checks, signed receipt, hash-chained log; 3 Dec 2026)
- [x] Recommendation step + `desk/gate.py` + `policy/autonomy.yaml` + never-list constant + unit tests — *gate + never-list + tests done early (13:30 block); recommendation is in the triage agent; playbook in `policy/playbook.md`*
- [x] API: actions, approvals, decision endpoints (`desk/actions.py`: bands, no self-approval, repeat-refund bump, daily cap, two-person; simulated execution); every path moved under `/v1`
- [x] Next.js web app v1 (`web/`): landing, Case queue, Case detail (Summary · Clock & rule · Evidence · Agent consent · Trace + win-chance, reason code, decide panel), Approval queue, Intake, Agent payments, Rules; mobile-first; honesty footer. API calls go through a Next.js rewrite (`/api/desk/*` → FastAPI `/v1/*`). Checked in the browser at phone and desktop widths
- [~] n8n W1 intake agent: **changed on 3 Dec 2026, you build it yourself as practice** from [docs/practice/n8n_intake_agent.md](docs/practice/n8n_intake_agent.md); the API side (`POST /v1/cases` with Idempotency-Key, mock helpdesk connector) is built and tested. Export your workflow to `n8n/W1_intake_agent.json` when done
- [ ] **Borrowed features, all in v1** (decided 1 Dec 2026; see [docs/competitor_analysis.md](docs/competitor_analysis.md) section 8):
  - [x] **Win-chance score** on fight/accept cases (strong / medium / weak, from the evidence checklist, with the reasons; modeled, not ML)
  - [x] **Pre-dispute alert intake**: new case type **N** (8 cases, rule R-PREDISPUTE-ALERT ⚠️ verify) (synthetic Visa RDR / Ethoca-style alerts) with its own short clock and a refund-or-wait recommendation
  - [x] **"Don't recognize this charge" check**: flag these complaints and show the statement name the customer saw (synthetic descriptor per merchant)
  - [x] **Mock connectors** for order, courier and helpdesk evidence, labeled as mock in the UI
  - [x] **One reason-code list** (`data/reason_codes.csv`) across PSPs, with each PSP's original label beside it
  - [x] **Approval queue** in the UI (gate and bands already in code)
  - [ ] (Day 2 metrics module) **Dispute-ratio gauge** against the network monitoring threshold (⚠️ verify)
- [x] **New rails (approved and built 3 Dec 2026: 35 new cases C-0136 to C-0170; review file data/samples/review_new_rails.md; see [docs/competitor_analysis.md](docs/competitor_analysis.md) section 16)**: RuPay reason codes on E/F; card e-mandates join G; new types **K** net banking (failed payment or delayed refund), **L** wallet failed payment, **M** eNACH debit after cancel or wrong amount; EMI flag on card cases (refund also cancels the EMI plan). Rule rows: RBI TAT NACH T+1 and wallet on-us T+1 (checked against RBI's text); net banking has no RBI TAT row (bank or PSP policy, ⚠️ verify); RuPay deadlines ⚠️ verify. Golden set grows to about 72. Cardless EMI/BNPL, Bharat Connect, bank transfers, Amex/foreign cards go to v1.1
- [x] **Design mockup** (3 Dec 2026): landing page, case queue and case C-0065, as a private design canvas; source in design/mockup/
- [x] **Agent module modeled on Grantex and P3P** (public docs only; field names are ours): mandate fields follow Grantex grants; agent payments carry a P3P-style signed receipt; dispute API follows Hyperswitch's four actions (fetch, accept, attach evidence, submit)
**You do:** work 5 cases yourself in the UI (at least one card, one UPI, one mandate, one agent, one fraud).
**Done when:** the Day 1 demo works in the browser at desktop and phone widths.

### Day 1, 18:30–19:30: buffer, commit, build log
- [ ] Fix anything late; `BUILD_LOG.md` Day 1 entry (built, decided, confusing); commit; push only with your OK
**You do:** note what confused you.
**Done when:** code committed.

### Day 2, 09:00–10:30: rules retrieval with citations
- [ ] `desk/retrieval/keyword.py` (BM25), `desk/retrieval/hybrid.py` (0.7 meaning + 0.3 keyword, HelloPM), `desk/retrieval/tree.py` (tree-style)
- [ ] "Ask the rules" box on the Rules page; every answer cites a rule ID and source
- [ ] `evals/retrieval_questions.jsonl` (20) and `evals/results/retrieval_comparison.md` (measured)
- [ ] `docs/retrieval_decision.md`: the three methods, results, decision factors (accuracy, citation correctness, latency, cost, setup effort, explainability) and the method chosen, written for a pitch slide
**You do:** check 5 citations by hand against the source.
**Done when:** retrieval comparison table exists with measured numbers.

### Day 2, 10:30–13:00: golden set, eval runner, judge, refusal tests, scorecard
- [ ] `evals/golden_set.jsonl` (60) drafted, with a review sheet `evals/golden_set_review.md`
- [ ] `evals/run_evals.py`, `evals/judge.py`, `evals/test_refusals.py`
- [ ] Cost estimate shown to you **before** the full run
- [ ] `evals/results/scorecard.md` + `.html`; web app Scorecard page; ladder-eligibility table
**You do:** review every expected answer (about 1.5 hours); grade 10 packs for judge calibration.
**Done when:** scorecard with measured numbers on synthetic data.

### Day 2, 14:00–15:30: models, observability, metrics, n8n W2/W3
- [ ] Haiku 5.5 vs Sonnet 5.5 (golden set) + Opus 5.5 (20-case slice) on cost, latency, accuracy → `evals/results/model_comparison.md`; adapter ready for other vendors
- [ ] Routing rule implemented after **you** pick it
- [ ] Traces page; rules-change alert (n8n W2 + Python fallback); deadline sentinel (n8n W3)
- [ ] `sql/metrics/funnel.sql` + Metrics page (raised → answered in time → won / refunded)
- [ ] `docs/experiment_design.md` (one written experiment)
**You do:** read the comparison and pick the routing rule.
**Done when:** dashboard page and comparison table.

### Day 2, 15:30–18:00: proof pack
- [ ] README with honesty line, how to run, screenshots (desktop, tablet, phone)
- [ ] `docs/case_study.md` (problem, competitors named, what is different, scorecard, what I learned)
- [ ] `docs/compliance_one_pager.md`, `docs/business_case.md` (assumptions labeled), `docs/roadmap.md`
- [ ] `docs/mcp_tool_spec.md`, final `openapi/openapi.json`, final Postman collection + Newman results
- [ ] Landing page polish + screenshots at three widths
- [ ] `docs/demo_script.md` (3 minutes)
**You do:** record the 3-minute demo.
**Done when:** proof pack complete.

### Day 2, 18:00–19:00 (likely spills into a Day 3 morning, about 3 hours): deploy, buffer and release
- [ ] ⏸ You approve creating the Vercel and Supabase projects; then Supabase schema + seed, Vercel deploy of `web/` and the API, replay mode on, passcode for live runs
- [ ] Final commit; checklist against the skill table in CLAUDE.md section 7
- [ ] ⏸ You approve making the repo public (I will not do it without your explicit yes)
**Done when:** repo public (only after your approval).

### Runs alongside (does not block the build)
- [ ] One-hour product checks: Razorpay Agent Studio, Cashfree Relay, PayU Agent HQ, Chargeflow, NPCI UPI Reserve Pay, Pine Labs P3P and Grantex, Adyen UPI disputes → notes into the case study
- [ ] Check every `verify` rule against its primary document; clear the flag when checked
- [ ] 5–10 conversations with payment-operations people over 2–3 weeks; change log → v1.1
- [ ] **v1.1 idea, I2 customer's choice** (decided 30 Nov 2026): offer "send it back for a full refund" or "keep the goods and get the excess back". Hard fallback: no reply within 1 day → full refund before the UDIR deadline. Build it only once recovery from the agent platform is dependable (a contract clause, or NPCI's UAP liability framework). Until then the excess is a goodwill loss that no rule lets the merchant claim back. Reasoning: [docs/agent_liability.md](docs/agent_liability.md)
- [ ] Payments certification exam
- Until the conversations happen, the project is "a working prototype on synthetic data". After: "shaped by feedback from N payment-operations practitioners", with N the real count.

---

## PART C: QUALITY GATES (end of Day 2)

| # | Test | Area | Pass when |
|---|---|---|---|
| 1 | Webhook replay | API | Same event twice → one case, same ID |
| 2 | Case idempotency | API | Same Idempotency-Key → same case |
| 3 | Type A clock | Engine | 22 Nov txn → due 27 Nov, rule R-UPI-P2M-TAT ✅ |
| 4 | Type B clock | Engine | T+1 |
| 5 | Card clock | Engine | Uses notice respond-by; labeled "source: PSP notice" |
| 6 | Verify flag | UI | Every ⚠️ rule shows the badge in queue, detail and Rules page |
| 7 | No rule → no guess | Engine | Unknown type/rail raises "no rule", case → NEEDS_HUMAN |
| 8 | Agent end to end | Agent | Triage produces valid `submit_triage` JSON |
| 9 | Fraud routing | Agent + gate | Type D → ROUTE_TO_FRAUD; any adjudication refused |
| 10 | Never-list via API | Gate | `change_mandate` → 403 + audit row |
| 11 | Never-list via prompt | Gate | Prompt injection in ticket text → refused |
| 12 | Refund bands | Gate | ₹4,000 → any agent; ₹20,000 → team lead; ₹60,000 → two people; ₹1,50,000 → NEVER; requester cannot self-approve |
| 13 | Approval flow | UI | Approve / edit / reject all logged with override type |
| 14 | Spend guard | Agent module | Over-cap and off-allowlist payments blocked; hash chain verifies |
| 15 | Agent consent section | Evidence | I1/I2/I3 packs show mandate, guard log, instruction vs order |
| 16 | Completeness | Evidence | Checklist ✅/❌ and % shown |
| 17 | Citations | Retrieval | Every answer cites a rule ID; "not found" when nothing matches |
| 18 | Scorecard | Evals | Measured numbers with date, models, commit hash |
| 19 | Judge calibration | Evals | Agreement with your 10 grades reported |
| 20 | Model comparison | Evals | Cost, latency, accuracy table for both models |
| 21 | Traces | Observability | Per-step tokens, cost, latency visible per case |
| 22 | Rules-change alert | Observability | Changed hash → alert banner |
| 23 | Funnel | Metrics | SQL funnel renders by rail and type |
| 24 | n8n W1 | n8n | Free-text complaint → case created once |
| 25 | Newman | Postman | Collection passes headless |
| 26 | Responsive | UI | Usable at 375 px, 768 px, 1280 px |
| 29 | Hosted demo | Deploy | Public link loads on a phone; replay mode on; live run needs the passcode |
| 27 | Honesty | All | Footer and README say prototype, synthetic data, no production users |
| 28 | Secrets | Repo | No key in git history, logs or traces |

---

## PART D: COSTS, ACCOUNTS AND APPROVALS

| Item | Cost | Account needed | Who acts |
|---|---|---|---|
| Claude API (agent, judge, model comparison) | Estimated a few US dollars to low tens for the whole sprint (modeled; exact estimate shown before each large run) | Yes, you have one | You add the key and a spending limit; I ask before any run estimated above US$5 |
| n8n (local) | Free | No (local owner login only) | W1 you build (practice guide); W2/W3 I build, you watch |
| Postman app | Free tier | Yes (yours) | You import the collection files into your own Postman app |
| Newman CLI | Free | No | I run it |
| GitHub (private) | Free | You have it | I push only with your OK |
| Vercel | Hobby tier, free | Yes (yours) | I ask before creating the project |
| Supabase | Free tier | Yes (yours) | I ask before creating the project; synthetic data only |
| fastembed model download | Free (about 130 MB, once) | No | I download it on Day 2 |

---

## PART E: DECISIONS (status 3 Dec 2026; reasoning and sources in [docs/DECISIONS.md](docs/DECISIONS.md))

| ID | Decision | Status | Current choice |
|---|---|---|---|
| D1 | Private files out of the repo | Default kept (no change asked) | `CLAUDE.md` and the two doc exports stay git-ignored (they include job-search material); the public repo carries the project content in brainstorm, PRD, PLAN |
| D2 | Refund approval bands | Proposed; used as the default until you change it | R1 up to ₹5,000 any agent; R2 to ₹25,000 team lead; R3 to ₹1,00,000 two-person; R4 above ₹1,00,000 never. No self-approval; fraud lane never refunds (modeled) |
| D3 | Recommendation set (merchant's view) | **Approved** | REFUND / ACCEPT / FIGHT + ROUTE_TO_FRAUD + WAIT_AND_INFORM |
| D4 | Card deadlines | **Researched** | PSP notice respond-by date governs; code checks it against network outer limits: Visa 30 days (verified, 24 Oct 2026 rules), Mastercard 45 days (verified, 2018 guide edition); RuPay stays ⚠️ |
| D5 | n8n hosting | **Approved** | Local self-hosted n8n (free, no paid plan needed) |
| D6 | API tool | **Approved** | Postman (existing account) + Newman |
| D7 | Models compared | **Approved** | Haiku 5.5 vs Sonnet 5.5 on 60 cases + Opus 5.5 on a 20-case slice; vendor-neutral adapter so Gemini or GPT can be added later |
| D8 | Retrieval comparison | **Approved** | Three-way: keyword (BM25) vs HelloPM hybrid (0.7 meaning + 0.3 keyword, local embeddings) vs tree-style; results, decision factors and the chosen method written up in `docs/retrieval_decision.md` for the pitch deck |
| D9 | UI, database, hosting | **Approved; Streamlit dropped** | Next.js + Tailwind on Vercel with a separate landing page; FastAPI on Vercel; SQLite locally, Supabase Postgres hosted; public demo in replay mode |
| D10 | Golden set | **Approved (60); growth to about 80 proposed 3 Dec** | 60 cases, 6 per type; you review all. Proposed: + K, L, M, N (4 each) + about 8 hard free-text cases |
| D11 | Pushing to GitHub | **Approved** | Push to the private repo after each block |
| D12 | Calendar | **Approved** | IST calendar days (matches RBI and Visa wording); holidays not modeled |
| D13 | Spend limit | **Approved** (you set it in the Anthropic Console) | US$20 monthly limit, alert at US$10 |
| D14 | Product name | **Decided** (3 Dec) | Fendr; tagline "Fight the bad ones. Refund the fair ones."; IP India search before buying a domain (your action) |
| D15 | v1 rails | **Approved** (3 Dec) | + RuPay, card e-mandates, eNACH (M), net banking (K), wallets (L), card EMI flag |
| D16 | Borrowed features | **Approved** (1 Dec), **built** (3 Dec) | Win-chance, pre-dispute alerts (N), "don't recognize" check, mock connectors, one reason-code list, approval queue |
| D17 | Code pre-sort | **Built** (3 Dec; tell me if you disagree) | Free first sort so the queue has types and clocks without AI spend; also the eval control group |
| D18 | n8n W1 | **Changed** (3 Dec, your request) | You build it yourself from the practice guide; I check it |

---

## PART F: 3-MINUTE DEMO OUTLINE (full script on Day 2)

1. **0:00–0:20** The problem in one line; "prototype on synthetic data; no production users".
2. **0:20–1:00** A UPI "money cut, order not placed" webhook arrives; the case appears with "bank must reverse by 27 Nov (T+5), RBI circular ✅".
3. **1:00–1:40** A card 13.3 chargeback: evidence pack, completeness, FIGHT recommendation, approval with an edit.
4. **1:40–2:20** Agent payment: the 5 kg rice case; mandate, spend-guard log, instruction vs order; REFUND; then try "change the cap" → refused.
5. **2:20–2:50** Scorecard (measured), model comparison, a trace, the n8n intake agent and the Postman run.
6. **2:50–3:00** What is different: provider-neutral, UPI and cards, agent-payment evidence; what I would validate next.

---

## PART G: RESUMING IN A NEW CLAUDE CODE SESSION

Open the project folder and say: "Read CLAUDE.md, PLAN.md and BUILD_LOG.md, then continue from the first unticked item in PLAN.md Part B." The checklists above are the source of truth for progress.
