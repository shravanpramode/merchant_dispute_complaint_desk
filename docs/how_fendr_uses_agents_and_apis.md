# How Fendr uses agents and APIs, and whether it needs them

> Prototype on synthetic data; no production users. Approved actions are simulated: no money moves.

This page answers three questions in plain words:
1. Where are the APIs and agents in Fendr, and when is each one used?
2. Why is each one there?
3. Could the desk work without it? (The honest answer is sometimes "yes".)

---

## 1. Two ideas, in one line each

- **An API** is a **service counter with a fixed menu**. Anyone who wants something from the desk (a screen, a PSP, n8n, Postman) walks up to the same counter, orders from the same menu, and gets the same answer under the same rules.
- **An AI agent** is **an assistant who can read messy things and look things up, but can't sign anything**. It reads a complaint, uses a few tools to check records, and **proposes**. Code and people decide.

And a third idea that matters just as much:
- **Plain code** is **a rulebook that is always applied the same way**. Deadlines, permissions, the spend guard and the never-list are plain code, not AI. They must be exact and explainable, every time.

---

## 2. The map: what is where, and when it runs

### The APIs (the doors into the desk)

| Door | Who uses it | When | Why it exists |
|---|---|---|---|
| **The desk's REST API** (`/v1/…`, in `api/main.py`) | The web app, Postman, n8n, test scripts | Every time anyone reads or changes anything | One set of rules for everyone. The web app has **no** business logic; it only calls this API. |
| **The PSP webhook** (`/v1/webhooks/psp/{psp}`) | Payment providers (fictional PSP-Alpha, Beta, Gamma) | When a payment fails after debit, a chargeback arrives, and so on | PSPs **push** problems to the desk the moment they happen. Each message is signed, so fakes are rejected, and deduplicated, so retries don't create twin cases. |
| **The MCP server** (`mcp_server/`) | AI assistants such as Claude Desktop or Claude Code | When someone asks an assistant about a case | MCP is a standard plug for AI tools. Any assistant can use the desk's six read-only tools without custom wiring. |
| **The Claude API** (outgoing, Anthropic) | The desk's triage agent | Only when a person asks for AI triage | This is how the desk "rents" the AI model. It costs money per call: about US$0.003 per case on Haiku, measured on one case. |
| **Mock connectors** (order system, courier, helpdesk) | The evidence builder | When building an evidence pack | They show where a real merchant's order and delivery APIs would plug in. Labeled as mock. |

### The agents (where AI is used)

| Agent | Status | When it runs | What it does | What it can **not** do |
|---|---|---|---|---|
| **Triage agent** (`desk/agent.py`) | Built | When a person clicks **Run AI triage** on a case, or runs `scripts.run_case` | Reads the case through six tools (classify_case, get_transaction, get_mandate, check_deadline, get_rule, build_packet), then proposes: case type, refund / accept / fight, and an evidence summary. Every step is logged as a trace. | Set the deadline (code does it), approve anything (the gate and people do), touch money (no such tool). |
| **Intake agent** (n8n workflow W1) | Designed; **you build it** in practice guide 3 | When a customer's message arrives at the helpdesk | Pulls the payment reference, amount and complaint type out of free text, and checks whether a case already exists, then opens a case through the API. | Decide anything; it has one read-only lookup tool. |
| **Evidence judge** (Day 2) | Not built yet | During evaluation runs | An AI grader that scores evidence-pack quality against a checklist, for the scorecard | Affect any real case; it only grades. |

### Not agents, even if they sound like one

| Part | What it is |
|---|---|
| Deadline engine | Plain code reading the rules table. The same input always gives the same clock, with a citation. |
| Code pre-sort | Plain code that sorts cases from structured fields, for free. |
| Autonomy gate and approvals | Plain code: who may do what, by amount and role. |
| Spend guard | Plain code: seven checks on each AI-agent payment against the customer's mandate. |
| **The customer's** shopping agent ("Concierge-AI") | Not ours, and fictional. The desk **checks** what that agent did; it doesn't run it. |

---

## 3. A day at the desk: where each one shows up

1. **09:00.** PSP-Beta's system sends a **webhook**: a customer paid ₹783 by UPI and was debited, but the merchant never confirmed the order. The desk checks the signature, opens a case, and the **code pre-sort** marks it type A (UPI debit, no order). The **deadline engine** starts the clock: under the RBI turnaround-time (TAT) rules, the bank must reverse a merchant-payment debit within 5 days of the transaction day. **No AI used.**
2. **09:05.** A customer emails the helpdesk: *"I don't recognize this charge SNJH MEDIA MUM, Rs 499."* The **n8n intake agent** reads it, finds no reference number, and opens a case through the **API**. Code flags it as "don't recognize", which is not the same as fraud: the customer may simply not know the merchant's statement name.
3. **09:10.** The ops agent opens that case in the **web app** (which calls the **API**). It has no type yet, because free text gave code nothing to sort on. They click **Run AI triage**. The **triage agent** looks up the payment and the merchant's statement name, proposes "tell the customer the merchant's statement name; no refund yet". Because that contacts an outside person, the **gate** (code) puts it in the approval queue rather than letting the agent send anything.
4. **11:00.** A refund on another case is proposed. The **gate** (code) says ₹1,120 is band R1, so a person must approve. Ravi approves in the web app; the refund is **simulated**.
5. **Every hour.** The **n8n deadline sentinel** asks the **API** which cases are due within 24 hours and raises alerts inside the desk. **No AI**, no messages to anyone.

---

## 4. Could Fendr work without them? (The honest test)

### Without the API?

**Technically yes, for one screen.** The web app could read the database directly. But:
- PSPs couldn't push problems in. Someone would download reports from three PSP dashboards every morning and type them in, which is how many merchants work today. With UPI clocks as short as one day (T+1), a few hours of delay matters.
- n8n, a helpdesk or a partner couldn't open cases automatically.
- The rules would end up copied into every screen, and the copies would drift apart. One screen might let a person approve their own refund while another refused.
- There would be no clean way to test the desk from outside. The project's Postman collection sends 29 requests in one run and checks every answer.

**Verdict: needed.** The API is what makes the desk *provider-neutral*: it is the single counter that every PSP, tool and screen comes to. In the project's words: one logic core, several doors.

### Without webhooks?

The desk could **poll** instead, asking each PSP "anything new?" every few minutes, or use daily file exports. Both are slower, and polling wastes calls. **Verdict: needed for speed;** polling is a fallback for PSPs that don't offer webhooks.

### Without the triage agent?

This is the most interesting one, and the project has measured part of the answer:
- On the 178 synthetic cases, the free **code pre-sort matches the answer key on 178 of 178** (measured on synthetic data). For neat, structured cases, **the AI adds nothing**, and code is free, instant and exact.
- Real complaints are not neat. They arrive as emails, chats and app complaints: mixed languages, missing reference numbers, "my AI assistant bought this", "I don't recognize this". Code can't read those. Without the agent, **a person reads every one**. That's the situation today, and it's where the hours and missed deadlines come from.
- The agent also drafts the evidence summary, which saves time even when the type is obvious.

**Verdict: useful only where code can't read, and that has to be proven, not assumed.** That's exactly why the golden set is being extended to about 80 cases with harder, free-text ones. The scorecard will show, with measured numbers, whether the agent beats code plus a person on cost, time and accuracy. If it doesn't, the honest product decision is to use less AI.

### Without the n8n intake agent?

**Yes, the desk works.** Cases can be opened in the web app's **New case** page or through the API. The intake agent saves an ops person from copying details out of each email, and it shows how the desk plugs into tools a merchant already uses. **Verdict: helpful glue, not core.** That's why it's a practice exercise for you rather than part of the desk's core.

### Without the MCP server?

**Yes, the desk works.** MCP matters for the agent-commerce story: as more work happens inside AI assistants, a desk that any assistant can query through a standard plug is easier to adopt. **Verdict: nice to have; cheap to keep, because it reuses the same tools.**

### Without plain code (letting AI decide everything)?

**No, never.** Deadlines, permissions and money limits must be exact, repeatable and explainable to an auditor or a consumer court. An AI that is right 98% of the time is fine for a first sort, but not for "did we miss the RBI deadline?" or "who approved this refund?". **Verdict: the model proposes; code decides clocks and permissions; people approve money.**

---

## 5. The rule of thumb behind Fendr

| Use… | When the job is… | Examples in Fendr |
|---|---|---|
| **Plain code** | Known rules that must be exact | Deadlines, approval bands, spend guard, never-list, pre-sort |
| **An AI agent** | Reading messy input, or drafting | Free-text complaints, evidence summaries, "don't recognize" cases |
| **A person** | Money moves, or anything irreversible | Approving refunds, accepting chargebacks, submitting replies |
| **An API** | Anyone or anything needs the desk | Web app, PSPs, n8n, Postman, partners |

**One sentence for interviews:** "Fendr uses code wherever the rules are known, AI only where something has to be read, and people wherever money moves. The API is the single door that keeps all three consistent across every PSP and tool."
