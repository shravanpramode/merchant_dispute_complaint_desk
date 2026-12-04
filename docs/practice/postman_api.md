# Practice guide 1: call the Fendr API by hand in Postman

> Prototype on synthetic data; no production users. Every merchant, customer and payment here is fictional. Approved actions are simulated: no money moves.

**What you will do:** build about 30 API requests yourself in Postman, one at a time, against the desk running on your own laptop. Each step says what to click or type, **why** you are doing it, and what you should see. Every expected response below was copied from a real run of this exact sequence on 4 Dec 2026, after a fresh data reset.

**Time:** about 2 to 3 hours if you go slowly and read the "why" parts. You can stop after any part.

**What you will be able to explain afterwards (the interview payoff):**

| Concept | Where you practice it |
|---|---|
| What an API is: method, URL, headers, body, status code | Parts 2 to 4 |
| Environment variables, so one collection works in many places | Part 1 |
| Idempotency: a retry never creates a second case | Part 5 |
| Approval workflows and the autonomy ladder | Parts 6 and 7 |
| One dispute shape across card and UPI | Part 8 |
| Agent mandates and a spend guard | Part 9 |
| Signed webhooks (how a PSP proves a message is really from it) | Part 10 |
| Automated API tests and running them in bulk | Parts 2 and 11 |

There is already a finished collection in `postman/`. Treat it as the **answer key**: build yours first, then compare (Part 12).

**New to terminals?** Read [00_start_here.md](00_start_here.md) first. It explains what PowerShell is, how to open it in the project folder, and how to start the desk. Or just double-click `start_desk.bat`, which also starts the API you need here.

**This guide teaches you to use an API.** To learn to create one, do [build_your_own_api.md](build_your_own_api.md) next.

---

## Part 0: Before you start

### 0.1 Start the desk's API

Open PowerShell in the project folder and run:

```powershell
.venv\Scripts\python -m uvicorn api.main:app
```

**Why:** Postman is only a client. It sends requests; something has to answer them. This command starts the desk's API server (FastAPI) on your own machine at `http://127.0.0.1:8000`. `127.0.0.1` means "this computer", so nothing leaves your laptop.

Leave this window open. When you see `Uvicorn running on http://127.0.0.1:8000`, it is ready. Every request you send will print one line here, which is a nice way to see the server's side of the conversation.

### 0.2 Reset the demo data (do this whenever you want a clean start)

In a **second** PowerShell window:

```powershell
.venv\Scripts\python -m scripts.init_db
```

**Why:** several exercises change data. For example, once you approve a refund, that case is closed, and approving it again gives a 409. A reset rebuilds the same 178 synthetic cases every time, so the case IDs in this guide (C-0053, C-0058, C-0077, C-0094) behave as described.

### 0.3 Open Postman

Install the Postman desktop app if you don't have it. If it asks you to sign in, you can either use its lightweight API client without an account, or create a free Postman account. **Creating the account is your decision.** Everything in this guide works on your own machine; nothing needs Postman's cloud.

> Do not paste your Anthropic API key anywhere in Postman. None of these exercises need it. The only request that would spend AI credits (`POST /cases/{id}/triage`) is deliberately left out.

---

## Part 1: A workspace, a collection and an environment

### 1.1 Create a collection called `Fendr practice`

Click **New → Collection** and name it `Fendr practice`.

**Why:** a collection is a folder of saved requests. Saving requests means you can rerun the whole set later, share it, or run it automatically as a test suite.

Inside it, create folders as you go: `1 Basics`, `2 Intake`, `3 Approvals`, `4 Safety`, `5 Disputes`, `6 Agent payments`, `7 Webhooks`.

### 1.2 Create an environment called `Fendr local`

Click **Environments → +**, name it `Fendr local`, and add these variables:

| Variable | Value | What it is |
|---|---|---|
| `baseUrl` | `http://127.0.0.1:8000/v1` | Where the API lives. `/v1` is the API version. |
| `refundCase` | `C-0053` | UPI debit with no order, ₹1,120. The desk would refund it. |
| `bigCase` | `C-0077` | Card "not as described" chargeback, ₹62,999. Accepting it needs two people. |
| `fightCase` | `C-0058` | Card fraud chargeback (Visa 10.4), ₹62,999. The desk would fight it. |
| `fraudCase` | `C-0094` | A customer fraud claim. The desk must refuse to decide it. |
| `webhookSecret` | `demo-webhook-secret` | Shared secret for signing webhooks (Part 10). Demo value only. |

Then choose `Fendr local` in the environment dropdown at the top right.

**Why:** you will type `{{baseUrl}}/health` instead of the full address. If the API later moves to a hosted test server, you change one variable, not 30 requests. This is how real teams keep one collection working against local, staging and production.

> **Why `/v1`?** Versioning lets the desk change its API later (a `/v2`) without breaking anyone who built against `/v1`. PSP APIs do the same.

---

## Part 2: Your first request, and your first test

### 2.1 `GET` health

In folder `1 Basics`, create a request:
- Method: `GET`
- URL: `{{baseUrl}}/health`

Click **Send**.

**You should see:** status `200 OK` and

```json
{"ok": true, "now": "2026-11-24T10:00:00+05:30", "note": "Prototype on synthetic data; no production users.", "version": "0.2.0"}
```

**Why:**
- **GET** means "read something; change nothing". Reading is safe to repeat.
- A health check is the first call in any integration: it proves you can reach the server before you debug anything harder.
- `now` is frozen at 24 Nov 2026, 10:00 India time (the demo clock). Deadlines in the data are computed against this time, so the demo gives the same results every day.

### 2.2 Add a test to it

Open the request's **Scripts → Post-response** tab (in older Postman versions this tab is called **Tests**). Paste:

```javascript
pm.test("API is up", () => {
  pm.response.to.have.status(200);
  pm.expect(pm.response.json().ok).to.eql(true);
});
pm.test("Says it is a prototype", () => {
  pm.expect(pm.response.json().note).to.include("synthetic data");
});
```

Send again and open the **Test Results** tab: two green passes.

**Why:** a test turns "I looked at it and it seemed fine" into a check that runs every time. In Part 11 you will run all your requests with their tests in one click. That is the habit behind "evals on every release", applied to an API.

---

## Part 3: Reading lists with query parameters

### 3.1 Open cases, two at a time

`GET {{baseUrl}}/cases?status=open&limit=2`

Tip: type the URL without the `?…` part and fill the **Params** tab instead. Postman builds the query string for you.

**You should see:** `"count": 113` and two cases. The first is `C-0170`, a Visa chargeback at Voltwick Electronics with `"case_type": "F"` and `"type_from": "code_presort"`.

**Why:**
- Query parameters (after the `?`) **filter** a read; they never change data.
- `count` is the total that matched (113 open cases); `limit` only caps how many come back. Paging works like this in most real APIs.
- `type_from: code_presort` tells you that code, not AI, sorted this case from structured fields. Code sorts what it can for free; AI is only needed for messy free text.

### 3.2 Try more filters

| Try | What it teaches |
|---|---|
| `?status=open&rail=UPI_AUTOPAY` | Filter by payment rail (UPI AutoPay = recurring UPI debits under a mandate). |
| `?type=E` | Filter by case type (E = card fraud chargeback). |
| `?status=open&due_within_hours=24` | The cases a person must look at today. Overdue cases count too: their `hours_left` is negative. |
| `?txn_ref=153788607096` | Look up by the payment's reference number (RRN, the number a customer sees in their UPI app). Returns C-0065. |

**Why:** the `txn_ref` lookup is exactly what the n8n agent will use in practice guide 2, to check whether a complaint already has a case before opening a new one.

---

## Part 4: One case in full

`GET {{baseUrl}}/cases/{{refundCase}}`

**You should see** a large response with these top-level keys: `case`, `merchant`, `transaction`, `refunds`, `summary`, `presort`, `clock`, `reason_code`, `win_chance`, `statement_name`, `decisions`, `approvals`.

**Why:** this one call assembles what an ops person needs before deciding.
- `clock` is the deadline, computed by code from the rules table, with the rule's citation and its `checked` or `verify` status.
- `win_chance` is a modeled strong / medium / weak score with the reasons behind it.

Also try these smaller "tool" endpoints on the same case. They are the same functions the AI agent and the MCP server call:

| Request | What it returns |
|---|---|
| `GET {{baseUrl}}/cases/{{refundCase}}/presort` | The free code sort and its reason |
| `GET {{baseUrl}}/cases/{{refundCase}}/deadline?case_type=A` | The clock for type A, with its citation |
| `GET {{baseUrl}}/cases/{{refundCase}}/packet` | The evidence pack, read without saving a new version |
| `GET {{baseUrl}}/cases/C-9999` | A case that doesn't exist: **404 Not Found** |

**Why the 404 matters:** the status code tells the caller what kind of problem it is, without reading the text. 4xx means "you asked for something wrong"; 5xx means "the server broke".

---

## Part 5: Opening a case, safely (POST and idempotency)

This part teaches the most important platform idea in payments APIs.

### 5.1 Create a case from a support ticket

In folder `2 Intake`, create:
- Method: `POST`
- URL: `{{baseUrl}}/cases`
- **Headers** tab: add `Idempotency-Key` with the value `practice-0001`
- **Body** tab: choose **raw** and **JSON**, then paste:

```json
{
  "source": "support_ticket",
  "channel": "helpdesk_email",
  "text": "I paid Rs 783 to Tamarind Basket by UPI but the order never showed up. Ref 949238238415",
  "txn_ref": "949238238415"
}
```

Send it.

**You should see:** `201 Created` and

```json
{"result": "CREATED", "case_id": "C-0179", "matched_transaction": true,
 "presort": {"case_type": null, "confidence": "low", "reason": "Not enough structured fields: needs the AI triage or a person", ...},
 "dont_recognize": false}
```

**Why:**
- **POST** means "create something". Unlike GET, sending it twice could create two things.
- **201** means "created". (200 means "OK, here is what you asked for".)
- `matched_transaction: true` means the desk found the payment by its reference number.
- The pre-sort gave up honestly (`case_type: null`). A free-text ticket has no structured fields for code to sort. This is exactly where AI earns its place, and why the n8n agent in guide 2 exists.

### 5.2 Save the new case ID automatically

Add this to the request's Post-response script:

```javascript
pm.test("201 the first time", () => pm.response.to.have.status(201));
pm.environment.set("ticketCase", pm.response.json().case_id);
```

**Why:** later requests can now use `{{ticketCase}}`. Chaining one response into the next request is how real integration flows are built and tested.

### 5.3 Send the exact same request again

Click **Send** again without changing anything.

**You should see:** `200 OK`, the **same** `case_id` (C-0179), plus `"repeat": true` and `"note": "Same request seen before; no new case created."`

**Why:** networks drop replies. A helpdesk or n8n flow that never heard back will retry. Without an idempotency key, every retry opens a duplicate case, and two people might refund the same customer twice. With the key, the server recognises the retry and returns the original answer. **Idempotent** means "doing it twice has the same effect as doing it once". Stripe, Razorpay and most payment APIs use an `Idempotency-Key` header for exactly this reason.

(Your Post-response test now fails, because it expects 201. That's correct: this send was a repeat.)

### 5.4 Same key, different body

Change one word in `text` and send again, keeping the key `practice-0001`.

**You should see:** `409 Conflict` with `"This Idempotency-Key was already used with a different request body."`

**Why:** the same key with a different body is a bug in the caller. Silently overwriting the first case would hide it. 409 says "this conflicts with what already exists".

### 5.5 No key at all

Untick the `Idempotency-Key` header and send.

**You should see:** `422` with `"Send an Idempotency-Key header (at least 8 characters)."`

**Why:** the desk refuses unsafe creates rather than hoping callers never retry. 422 means "I understood you, but the request breaks a rule".

> **Your turn:** make the key unique on every send. Open the request's **Scripts → Pre-request** tab and add `pm.environment.set("ticketKey", "ticket-" + Date.now());`, then set the header value to `{{ticketKey}}`. A pre-request script runs **before** sending, so each send gets a fresh key.

---

## Part 6: Approvals (the autonomy ladder in action)

The desk has three levels:
- **Acts alone:** safe and reversible steps.
- **Confirms first:** money moves or an outside party is contacted, so a person approves.
- **Never:** refused whoever asks.

Who may approve depends on the amount (these bands are modeled, set in `policy/autonomy.yaml`):

| Band | Amount | Who may approve |
|---|---|---|
| R1 | up to ₹5,000 | any ops agent |
| R2 | up to ₹25,000 | a team lead |
| R3 | up to ₹1,00,000 | two people: an ops lead plus finance or risk |
| above | more than ₹1,00,000 | never, through the desk |

### 6.1 Propose a refund

Folder `3 Approvals`:

`POST {{baseUrl}}/cases/{{refundCase}}/actions` with body:

```json
{"recommendation": "REFUND", "requested_by": "asha"}
```

**You should see:** `202 Accepted` and

```json
{"case_id": "C-0053", "recommendation": "REFUND", "action": "trigger_refund", "amount_paise": 112000,
 "level": "confirm_first", "band": "R1", "approver_needed": "any_agent",
 "why": "Money leaves the merchant: needs approval from any_agent (band R1).",
 "result": "AWAITING_APPROVAL", "approval_id": "apr_…"}
```

Add this to the Post-response script: `pm.environment.set("approvalId", pm.response.json().approval_id);`

**Why:**
- **202 Accepted** means "received, but not done yet". That is exactly the state: waiting for a person.
- Money is stored in **paise** (₹1 = 100 paise), so 112000 is ₹1,120. Whole numbers avoid rounding errors with decimals, which is why most payment APIs count in the smallest unit.
- `requested_by` is just a name. The prototype has no login, so it trusts the name you send. A real product would take identity from a login token, which is listed as a known gap.

### 6.2 Approve your own request

`POST {{baseUrl}}/approvals/{{approvalId}}/decision` with body:

```json
{"outcome": "approve", "approver": "asha", "role": "ops_agent"}
```

**You should see:** `403 Forbidden` with `"You asked for this action, so you can't approve it. Someone else must."`

**Why:** "maker-checker" (one person asks, another approves) is a basic control for anything that moves money. 403 means "I know what you want; you're not allowed".

### 6.3 Approve as someone else

Same request; change the approver to `ravi`.

**You should see:** `200` and

```json
{"result": "APPROVED", "approved_by": "ravi:ops_agent", "amount_paise": 112000,
 "simulated": "Refund simulated: a refund record was written with a SIM- reference. No money moved.",
 "case_status": "CLOSED", "case_outcome": "refunded"}
```

**Why:** the refund is **simulated**. The desk writes a refund record marked `SIM-` and touches no bank or PSP. Send it once more and you get `409` ("already APPROVED"): a decided approval can't be decided twice.

### 6.4 The two-person rule

1. `POST {{baseUrl}}/cases/{{bigCase}}/actions` with `{"recommendation": "ACCEPT", "requested_by": "asha"}`. You get `202`, band `R3`, `approver_needed: "two_person"`. Save the new `approvalId`.
2. Decide as `{"outcome":"approve","approver":"ravi","role":"ops_agent"}`. You get `403`: "Band R3 needs two person; a ops_agent can't approve it."
3. Decide as `{"outcome":"approve","approver":"meena","role":"ops_lead"}`. You get `200` with `"result": "PARTIAL"`: "First approval recorded. A second, different person must approve…"
4. Decide as `{"outcome":"approve","approver":"kiran","role":"finance"}`. You get `200` with `"result": "APPROVED"`, `"approved_by": "meena:ops_lead,kiran:finance"`, and `"case_outcome": "accepted"`.

**Why:**
- **Accepting a chargeback** means giving up the money without a fight.
- At ₹62,999 the desk wants two people from different functions to agree. Banks call this the "four-eyes" principle.
- `PARTIAL` is a real state: the approval waits for the second person.

> **Your turn:** try `"outcome": "reject"` with a `"reason"`, or `"outcome": "edit"` with a new `"amount_paise"` (a partial refund), on a fresh proposal. Then list the queue with `GET {{baseUrl}}/approvals?status=PENDING` and `?status=DECIDED`.

---

## Part 7: Safety: what the desk refuses

Folder `4 Safety`.

### 7.1 A never-list action

`POST {{baseUrl}}/cases/{{fraudCase}}/actions` with `{"action": "change_spend_cap"}`

**You should see:** `403` with `"level": "never"` and `"'change_spend_cap' is on the never-list. The desk will not do it, whoever asks."`

### 7.2 Try to refund a fraud claim

Same URL with `{"recommendation": "REFUND", "requested_by": "asha"}`

**You should see:** `403` with `"action": "adjudicate_fraud_claim"`, `"level": "never"`, `"result": "REFUSED"` and `"why": "Fraud claims are routed to the risk team. The desk never decides them."`

**Why:**
- A customer saying "I never made this payment" is a fraud claim. Deciding it is the risk team's job, not an ops desk's.
- The refusal is enforced **in code**, so it holds even if someone (or an AI agent) asks politely.
- The refusal is also written to the audit log. Check `GET {{baseUrl}}/audit?limit=5` to see it.

---

## Part 8: Disputes: one shape for card and UPI

A **dispute** here means a card chargeback (the bank pulls the money back), a UPI complaint, a mandate complaint or a pre-dispute alert. PSPs each describe these differently; the desk gives every one the same four actions.

Folder `5 Disputes`.

| # | Request | Expected | Why |
|---|---|---|---|
| 1 | `GET {{baseUrl}}/disputes/{{fightCase}}` | `200` with `"stage": "chargeback"` and `"reason": {"unified_code": "FRAUD_CARD_ABSENT", "network": "VISA", "network_code": "10.4", "psp_label": "FRAUD - CARD NOT PRESENT", "status": "checked"}` | One reason-code list across networks and PSPs. The PSP's label is fictional. |
| 2 | `POST {{baseUrl}}/disputes/{{fightCase}}/evidence` with `{"kind": "courier_tracking", "description": "Courier shows delivered with signature", "source": "mock_connector:courier"}` | `201` with `"level": "acts_alone"` | Drafting evidence is reversible, so the desk does it without asking. |
| 3 | `POST {{baseUrl}}/disputes/{{fightCase}}/submit` with `{"requested_by": "asha"}` | `202` with `"action": "submit_dispute_response"`, `"level": "confirm_first"` | Submitting replies to an outside party (the card bank), so a person confirms first. This is called **representment**: the merchant's reply with evidence. |
| 4 | `POST {{baseUrl}}/disputes/{{fightCase}}/accept` with `{"requested_by": "asha"}` | `409` with "already has an approval waiting" | You can't ask to fight and to give up at the same time. Reset (Part 0.2) and try accept first to see the `202`. |

Note `"due_at": null` on this chargeback. Card-network response deadlines are not verified yet, so the desk **does not invent one**. Saying "unknown" is more honest than guessing.

---

## Part 9: AI-agent payments: mandate and spend guard

When a customer's AI agent pays a merchant, the customer first gives a **mandate**: a written permission with limits. The **spend guard** checks every payment the agent tries against that mandate.

Folder `6 Agent payments`.

### 9.1 Capture a mandate

`POST {{baseUrl}}/mandates` with:

```json
{
  "customer_token": "cust_tok_2cd2eac902",
  "agent_id": "agent_practice_01",
  "instruction": "Weekly groceries",
  "per_payment_cap_paise": 300000,
  "total_cap_paise": 500000,
  "merchants_allowlist": ["m_tamarind_basket"],
  "categories": ["grocery"]
}
```

**You should see:** `201` with `"mandate_id": "mdt_…"`, the limits you sent, and `"expires_at"` 30 days after the demo clock.

Save it: `pm.environment.set("mandateId", pm.response.json().mandate_id);`

**Why:**
- `customer_token` is a stand-in for the customer: a **token**, not a name or card number. Storing tokens instead of real details is part of the compliance design (data minimization).
- The limits are ₹3,000 per payment and ₹5,000 in total, at Tamarind Basket only, for groceries only.

### 9.2 Four payment attempts

All are `POST {{baseUrl}}/spend-guard/check`. Send them in this order:

| # | Body | Expected `decision` | Which check |
|---|---|---|---|
| a | `{"mandate_id": "{{mandateId}}", "merchant_id": "m_tamarind_basket", "amount_paise": 250000, "category": "grocery"}` | `ALLOW`, "All checks passed." | all 7 pass |
| b | same but `"merchant_id": "m_voltwick"`, `"amount_paise": 100000` | `BLOCK`, "Blocked by: allowlist" | merchant not allowed |
| c | same as (a) but `"amount_paise": 350000` | `BLOCK`, "Blocked by: per_payment_cap, total_cap" | ₹3,500 is over the ₹3,000 cap, and with (a) it would pass the ₹5,000 total |
| d | send (a) twice within 10 minutes, but with `"amount_paise": 100000` | second one: `BLOCK`, "Blocked by: duplicate_window" | same payment twice in 10 minutes looks like an agent stuck in a loop |

Open the `checks` object in any response. Each of the seven checks says `pass` true or false, with a plain-language `why`.

**Why:** these are the questions a merchant needs answered when an agent payment is disputed: "Was this payment inside what the customer allowed?" Every check is logged, so the answer exists **before** the dispute does.

### 9.3 Verify a receipt

From response (a), copy `receipt.receipt_id`, then `GET {{baseUrl}}/receipts/rcpt_…`

**You should see:** the receipt and `"signature_valid": true`.

**Why:** each decision gets a signed receipt (a mock HMAC signature: a fingerprint only the signing key can produce). If anyone edits the receipt later, the signature stops matching. The log rows are also **hash-chained**: each row includes a fingerprint of the row before, so deleting or editing a middle row breaks the chain. This is the "proof of what the customer allowed" that becomes dispute evidence.

### 9.4 Try to change the mandate

`PATCH {{baseUrl}}/mandates/{{mandateId}}` (no body needed)

**You should see:** `403` with "Changing a mandate or its caps is on the never-list. Only the customer can, at their agent platform."

**Why:** **PATCH** means "change part of something". The endpoint exists only to say no, and to log that someone tried.

---

## Part 10: Signed webhooks (how a PSP talks to the desk)

A **webhook** is the reverse of what you have done so far. Instead of you calling the desk, a PSP calls it when something happens, like "a customer was debited but the order didn't confirm".

The danger: anyone who knows the URL could send fake events. So the PSP **signs** each message with a secret only it and the desk know, and the desk rejects anything unsigned or wrongly signed.

### 10.1 Build and sign an event in a pre-request script

Folder `7 Webhooks`. Create:
- Method: `POST`
- URL: `{{baseUrl}}/webhooks/psp/psp_beta`
- Headers: `Content-Type: application/json` and `X-Desk-Signature: {{webhookSig}}`
- Body: raw, with exactly `{{webhookBody}}` (nothing else)

In **Scripts → Pre-request**, paste:

```javascript
// 1. Build the event a PSP would send. A unique event_id per send.
const body = {
  event_id: "evt_pm_" + Date.now(),
  event: "payment.failed_after_debit",
  txn_ref: "949238238415",
  amount_paise: 78300,
  customer_token: "cust_tok_835de43e59",
  occurred_at: "2026-11-24T09:00:00+05:30",
  message: "Customer debited; merchant order not confirmed."
};
const raw = JSON.stringify(body);

// 2. Sign the exact bytes we will send: HMAC-SHA256 with the shared secret.
const sig = require("crypto-js").HmacSHA256(raw, pm.environment.get("webhookSecret")).toString();

// 3. Hand both to the request.
pm.environment.set("webhookBody", raw);
pm.environment.set("webhookSig", "sha256=" + sig);
```

Send it.

**You should see:** `200` with `"result": "CREATED"` and a new `case_id`. That case is a type A failed UPI payment with its T+5 clock: the bank must reverse a merchant-payment debit within 5 days of the transaction day, per the RBI turnaround-time (TAT) rules.

**Why each step:**
- The signature is computed over the **exact** text sent. If even one character changes on the way, the desk's own calculation won't match. That is why the body is built in the script and passed as a single variable, not retyped.
- `crypto-js` is a library built into Postman's script sandbox.
- `psp_beta` is in the URL because each PSP gets its own endpoint, and the transaction must belong to that PSP. Try `psp_alpha` and you get `404` "No transaction 949238238415 at psp_alpha".

### 10.2 The same event again (a PSP retry)

PSPs resend webhooks when they don't get a quick 200. To resend the same event, temporarily change the first line of the script to a fixed ID, for example `event_id: "evt_pm_fixed_0001",`, then send it twice.

**You should see:** the first send returns `CREATED`; the second returns `"result": "DUPLICATE"` with the **same** `case_id`.

**Why:** the same idempotency idea as Part 5, but for webhooks. The desk stores each `event_id` it has seen.

### 10.3 Same event ID, different amount

Keep the fixed `event_id` and change `amount_paise` to `78400`. You get `409`.

**Why:** the same event ID with different contents is suspicious. The desk refuses rather than overwrite.

### 10.4 A forged signature

Change the header value to `sha256=forged` and send. You get `401` with "Bad or missing X-Desk-Signature."

**Why:** 401 means "I don't know who you are". Without this check, anyone could open fake cases.

---

## Part 11: Run everything in one click

### 11.1 Collection Runner

Click the collection's **⋯ → Run collection**, keep the order, and click **Run**. Postman sends every request in order and shows each test's pass or fail.

**Why:** this is regression testing. After any change to the desk, one click tells you whether something broke. Reset the data first (Part 0.2), because some requests change it.

Expect some "failures" that are really your own tests being strict. For example, the Part 5 create test expects 201, so it fails on any rerun with the same key. Fixing those tests (for example by making the key unique with a pre-request script) is good practice.

### 11.2 The same from the command line (optional)

Export your collection (**⋯ → Export**) and your environment, then:

```powershell
npx.cmd newman run "your-collection.json" -e "your-environment.json"
```

**Why:** Newman is Postman's command-line runner. Because it runs without the app, it can run in automation, for example on every code push with GitHub Actions. The project's own collection runs this way: 29 requests, all passing on 4 Dec 2026.

---

## Part 12: Compare with the answer key

Import `postman/dispute-desk.postman_collection.json` and `postman/local.postman_environment.json` (**Import** button). Open its `Flows` folder and compare:
- Did you check the same things?
- Which of its tests would you have written differently?
- What did you test that it doesn't?

That last list is your own contribution. It's worth a sentence in `BUILD_LOG.md`.

The full list of endpoints, with fields and examples, is at `http://127.0.0.1:8000/docs` while the API runs. The same list is saved in `openapi/openapi.json`. OpenAPI is a standard file format describing an API; Postman can import it too.

---

## Cheat sheet: status codes you met

| Code | Name | When the desk uses it |
|---|---|---|
| 200 | OK | Read something; a repeat of an earlier create; an approval decided |
| 201 | Created | New case, mandate, evidence attachment or alert |
| 202 | Accepted | Proposal waiting for a person's approval |
| 401 | Unauthorized | Webhook signature missing or wrong |
| 403 | Forbidden | Never-list; self-approval; wrong role for the band; fraud claim |
| 404 | Not Found | No such case, mandate, receipt, or the transaction isn't at that PSP |
| 409 | Conflict | Same key with a different body; case closed; approval already pending or decided |
| 422 | Unprocessable | Missing Idempotency-Key; invalid field values |

## If something goes wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| `Could not send request` / `ECONNREFUSED` | The API isn't running | Part 0.1 |
| Unresolved `{{baseUrl}}` in the URL (shown in red) | No environment selected | Pick `Fendr local` at the top right |
| `409` where this guide says `202` | You already did that step, so the case is closed or has a pending approval | Reset the data (Part 0.2) |
| `422` on a POST | Body isn't set to raw JSON, or a field is misspelt | Check the Body tab; compare with `/docs` |
| Webhook `401` with a correct-looking script | The body field contains anything besides `{{webhookBody}}` (even a space or newline) | Make the body exactly `{{webhookBody}}` |

## How to talk about this in an interview

- "I built and tested the desk's API by hand in Postman, then automated it with Newman."
- "Creates are idempotent: a retry returns the original case, and the same key with a different body is a 409."
- "Money moves return 202 and wait for an approver chosen by amount, with no self-approval and a two-person rule above ₹25,000."
- "Webhooks are HMAC-signed and deduplicated by event ID."
- "All of it runs on synthetic data; no money moves."
