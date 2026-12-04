# Practice guide 2: create your own API, from design to working endpoints

> Practice only: this small API is separate from the desk. Synthetic data; no money moves.

**What you will do:** design and build a small **Refund Requests API**, step by step:
- someone asks for a refund;
- a different person approves it, within their limit;
- retries never create duplicates.

You'll build it twice:
- **with code** (Python and FastAPI): you paste prepared code, and every line is explained;
- **without code** (n8n).

Then you'll test it in Postman.

**Who this is for:** a beginner who has never coded. You won't write code from scratch. Your job is to **paste, run, read, and break things on purpose**. That's how you learn what an API is made of. It is also what lets an API PM write a good spec, review an engineer's design, and ask Claude Code for exactly the right thing.

**Time:** about 3 hours. Every step ends with something you can see working.

**Before you start:** read [00_start_here.md](00_start_here.md), or at least sections 3 and 4 (PowerShell, ports). Guide 1 ([postman_api.md](postman_api.md)) taught you to **use** an API. This guide teaches you to **create** one.

**What you will be able to say afterwards:** "I designed an API contract, built it with FastAPI, enforced validation, permissions and idempotency, generated its OpenAPI documentation, tested it in Postman, and built the same endpoint without code in n8n."

---

## Part A: Design first (the API PM's real job)

Before any code, an API PM writes down **what the API promises**. This promise is called the **contract**. Engineers build to it; partners integrate against it. Changing it later breaks other people's work, so getting it right first matters more than the code.

### Step A1: Answer six questions in plain words

Open Notepad and answer these for our Refund Requests API. A worked answer is given for each, so you can check your thinking.

| # | Question | Our answer |
|---|---|---|
| 1 | **Who calls it, and why?** | An ops agent asks for a refund on a case; a teammate approves it. A helpdesk tool or n8n could call it too. |
| 2 | **What are the "things" (resources)?** | A *refund request*. Nouns, not verbs: the address is `/refund-requests`, not `/createRefund`. |
| 3 | **What can you do to them?** | Create one, list them, read one, approve one. |
| 4 | **What must the caller send?** | Case ID, amount in paise, reason, who is asking. When approving: approver's name and role. |
| 5 | **What can go wrong, and what does the caller hear?** | Bad data (422), not found (404), not allowed (403), already decided (409), a repeated request (200 with the original). |
| 6 | **What must never happen?** | Approving your own request; approving beyond your limit; a network retry creating a second refund. |

**Why:** questions 5 and 6 are where most real API problems live. Writing them down first turns "safety" from a hope into a requirement.

### Step A2: Turn the answers into an endpoint table

| Method | Address | Does | Success | Main errors |
|---|---|---|---|---|
| `GET` | `/v1/health` | Is the API up? | 200 | none |
| `POST` | `/v1/refund-requests` | Create a refund request | 201 Created | 422 bad data or no Idempotency-Key; 409 key reused with a different body |
| `GET` | `/v1/refund-requests` | List them (filter `?status=PENDING`) | 200 | none |
| `GET` | `/v1/refund-requests/{id}` | Read one | 200 | 404 |
| `POST` | `/v1/refund-requests/{id}/approve` | Approve it | 200 | 403 self-approval or over the limit; 409 already decided; 404 |

**Why each choice:**
- **Methods:**
  - **GET** reads and changes nothing, so it is safe to repeat.
  - **POST** creates or acts, so a repeat could do harm. That's why it needs the idempotency protection.
- **`/v1`** puts a version in the address. If we ever change the contract in a breaking way, we publish `/v2`, and everyone on `/v1` keeps working.
- **`{id}`** in the address is a placeholder: `/v1/refund-requests/rr_0001` means "the request whose ID is rr_0001".
- **`/approve` as a sub-address:** approving is an action on one request. Putting it under the request's own address keeps the API readable.
- **Money in paise** (₹1 = 100 paise): whole numbers avoid decimal rounding errors. Payment APIs almost always do this.

Save this table. In Step B8 you'll compare it with the documentation your code generates.

---

## Part B: Build it with code (FastAPI), one step at a time

**FastAPI** is a Python library for building APIs. It's what the desk itself uses. You describe each endpoint in a few lines, and FastAPI handles the rest: reading requests, checking data, sending answers, and writing the documentation page.

### Step B0: Make your practice folder and file

1. In File Explorer, open the project folder `E:\Job\AI PM\Payments - project\payments-dispute-desk`.
2. Right-click an empty space → **New → Folder**, and name it `my_practice`.
3. Turn on file extensions, so you can see a file's real type: in File Explorer, **View → Show → File name extensions** (tick it).

**Why:**
- `my_practice` keeps your work apart from the desk's code, so nothing you try can break the product.
- Showing extensions prevents the classic beginner trap of a file secretly named `refund_api.py.txt`.

### Step B1: Your first endpoint (health)

1. Open **Notepad**, then copy and paste this:

```python
# refund_api.py - my first API (practice only; not part of the desk)

from fastapi import FastAPI

app = FastAPI(title="Refund Requests API (practice)", version="0.1.0")


@app.get("/v1/health")
def health():
    return {"ok": True, "message": "My first API is running."}
```

2. **File → Save as**:
   - folder: `my_practice`
   - **File name:** `refund_api.py`
   - **Save as type:** `All files (*.*)` (important: otherwise Notepad adds `.txt`)
   - **Encoding:** `UTF-8`

   Click **Save**. Keep Notepad open; you'll edit this file in every step.

3. Open PowerShell in the project folder (address-bar trick, [00_start_here.md](00_start_here.md) section 3.1) and run:

```powershell
.venv\Scripts\python -m uvicorn refund_api:app --app-dir my_practice --port 8001 --reload
```

Wait for `Uvicorn running on http://127.0.0.1:8001`. Leave this window open.

4. In your browser, open **http://127.0.0.1:8001/v1/health**.

**You should see:** `{"ok":true,"message":"My first API is running."}`. **You have built an API.**

**What each line does:**

| Line | Plain meaning |
|---|---|
| `from fastapi import FastAPI` | "Bring in the FastAPI toolkit." |
| `app = FastAPI(title=..., version=...)` | "Create my API, with a name and version." The name appears on the documentation page. |
| `@app.get("/v1/health")` | "When someone sends **GET** to the address `/v1/health`…" |
| `def health():` | "…run this small job called health…" |
| `return {...}` | "…and send back this answer." FastAPI turns it into JSON. |

**What the run command means:**
- `uvicorn` is the **server**: the program that listens at a port and passes requests to your code.
- `refund_api:app` means "in the file `refund_api.py`, use the thing called `app`".
- `--app-dir my_practice` says where the file is.
- `--port 8001` is the door number. The desk itself uses 8000, so yours gets 8001 and both can run at once.
- `--reload` means "restart by yourself whenever I save the file". You'll see `Reloading…` in the window after each save.

### Step B2: See the documentation FastAPI wrote for you

Open **http://127.0.0.1:8001/docs**.

**You should see:** a page titled *Refund Requests API (practice)* with one endpoint, `GET /v1/health`. Click it → **Try it out** → **Execute**. You'll see the request, the response, and the status code 200.

**Why it matters:** this page is generated from your code, so it can never fall out of date. Behind it sits a file, **http://127.0.0.1:8001/openapi.json**, written in **OpenAPI**: the industry-standard format for describing an API. Partners, Postman and code generators all read OpenAPI. When an API PM says "send me the spec", this is usually what they mean.

### Step B3: Create and list refund requests

In Notepad, select everything (**Ctrl+A**), paste this new version, and save (**Ctrl+S**):

```python
# refund_api.py - my first API (practice only; not part of the desk)

from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Refund Requests API (practice)", version="0.2.0")

# Our "database": a simple list kept in memory. It empties every time the server restarts.
REQUESTS = {}


# The form a caller must fill in to ask for a refund, with a rule on each field.
class NewRefundRequest(BaseModel):
    case_id: str = Field(min_length=3, examples=["C-0053"])
    amount_paise: int = Field(gt=0, le=10_000_000, examples=[112000])
    reason: str = Field(min_length=5, examples=["Customer was debited but no order was created"])
    requested_by: str = Field(min_length=2, examples=["asha"])


@app.get("/v1/health")
def health():
    return {"ok": True, "message": "My first API is running."}


@app.post("/v1/refund-requests", status_code=201)
def create_refund_request(body: NewRefundRequest):
    new_id = f"rr_{len(REQUESTS) + 1:04d}"
    record = {
        "id": new_id,
        **body.model_dump(),
        "status": "PENDING",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    REQUESTS[new_id] = record
    return record


@app.get("/v1/refund-requests")
def list_refund_requests(status: str | None = None):
    items = [r for r in REQUESTS.values() if status is None or r["status"] == status]
    return {"count": len(items), "items": items}
```

The PowerShell window prints `Reloading…`. Refresh **/docs**: you now have three endpoints.

**Try it:** open `POST /v1/refund-requests` → **Try it out**. The example body is already filled in (from the `examples=` parts). Click **Execute**.

**You should see:** code `201` and

```json
{"id": "rr_0001", "case_id": "C-0053", "amount_paise": 112000, "reason": "Customer was debited but no order was created",
 "requested_by": "asha", "status": "PENDING", "created_at": "…"}
```

Then run `GET /v1/refund-requests`: `"count": 1`, and your request in `items`.

**What the new parts do:**

| Part | Plain meaning |
|---|---|
| `REQUESTS = {}` | An empty storage box in memory. Real APIs use a database (the desk uses SQLite); memory is the simplest start. **It empties when the server reloads**, which is why your requests disappear after each save. |
| `class NewRefundRequest(BaseModel)` | The **request form**: which fields a caller must send, and of what type. **Pydantic** is the library that checks the form. |
| `Field(gt=0, le=10_000_000)` | Rules on a field: amount must be **g**reater **t**han 0 and **l**ess than or **e**qual to ₹1,00,000. |
| `@app.post(..., status_code=201)` | A **POST** endpoint that answers **201 Created** on success. |
| `def create_refund_request(body: NewRefundRequest)` | "The body must match the form." FastAPI checks it **before** your code runs. |
| `new_id = f"rr_{…:04d}"` | Makes IDs like `rr_0001`, `rr_0002`. |
| `**body.model_dump()` | Copy every field the caller sent into the record. |
| `"status": "PENDING"` | Every new request starts as waiting for approval. |
| `status: str \| None = None` | An **optional query parameter**: `?status=PENDING` filters the list; leave it out to get everything. |

### Step B4: Break it on purpose (validation)

Still in **/docs**, try `POST /v1/refund-requests` with this body:

```json
{"case_id": "C-0053", "amount_paise": -5, "reason": "no", "requested_by": "asha"}
```

**You should see:** code **422** and a list of every problem:
- `amount_paise`: "Input should be greater than 0"
- `reason`: "String should have at least 5 characters"

Now send just `{"case_id": "C-0053"}`. You get 422 again, listing the three missing fields.

**Why this matters:** you wrote **no** checking code; the rules on the form did it all. Bad data is stopped at the door, with a clear message saying exactly what to fix. The most common integration complaint is unclear errors, and API PMs specify these messages. Notice that a negative refund can't even get in.

### Step B5: Read one request, and the 404

Replace the whole file with this version and save:

```python
# refund_api.py - my first API (practice only; not part of the desk)

from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Refund Requests API (practice)", version="0.3.0")

# Our "database": a simple list kept in memory. It empties every time the server restarts.
REQUESTS = {}


# The form a caller must fill in to ask for a refund, with a rule on each field.
class NewRefundRequest(BaseModel):
    case_id: str = Field(min_length=3, examples=["C-0053"])
    amount_paise: int = Field(gt=0, le=10_000_000, examples=[112000])
    reason: str = Field(min_length=5, examples=["Customer was debited but no order was created"])
    requested_by: str = Field(min_length=2, examples=["asha"])


@app.get("/v1/health")
def health():
    return {"ok": True, "message": "My first API is running."}


@app.post("/v1/refund-requests", status_code=201)
def create_refund_request(body: NewRefundRequest):
    new_id = f"rr_{len(REQUESTS) + 1:04d}"
    record = {
        "id": new_id,
        **body.model_dump(),
        "status": "PENDING",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    REQUESTS[new_id] = record
    return record


@app.get("/v1/refund-requests")
def list_refund_requests(status: str | None = None):
    items = [r for r in REQUESTS.values() if status is None or r["status"] == status]
    return {"count": len(items), "items": items}


@app.get("/v1/refund-requests/{request_id}")
def get_refund_request(request_id: str):
    if request_id not in REQUESTS:
        raise HTTPException(status_code=404, detail=f"No refund request {request_id}")
    return REQUESTS[request_id]
```

**Try it:**
1. Create one request (memory was emptied by the reload).
2. Open `GET /v1/refund-requests/{request_id}` with `rr_0001`: you get `200` and the request.
3. Try `rr_9999`: you get **404** with `"No refund request rr_9999"`.

**What's new:**
- `{request_id}` in the address is a **path parameter**: whatever is written there arrives in your code as `request_id`.
- `raise HTTPException(status_code=404, …)` means "stop here and answer with an error". The status code tells a program what went wrong without reading the words. The words help the human.

### Step B6: Approve, with real rules (permissions)

Replace the whole file with this version and save:

```python
# refund_api.py - my first API (practice only; not part of the desk)

from datetime import datetime
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Refund Requests API (practice)",
    version="0.4.0",
    description="A small practice API: ask for a refund, then a different person approves it. "
    "Synthetic data only; no money moves.",
)

# Our "database": simple lists kept in memory. They empty every time the server restarts.
REQUESTS = {}

# Who may approve how much, in paise (Rs 1 = 100 paise): Rs 5,000 and Rs 25,000.
LIMIT_FOR_ROLE = {"ops_agent": 500_000, "team_lead": 2_500_000}


# The form a caller must fill in to ask for a refund, with a rule on each field.
class NewRefundRequest(BaseModel):
    case_id: str = Field(min_length=3, examples=["C-0053"])
    amount_paise: int = Field(gt=0, le=10_000_000, examples=[112000])
    reason: str = Field(min_length=5, examples=["Customer was debited but no order was created"])
    requested_by: str = Field(min_length=2, examples=["asha"])


# The form for approving one.
class Approval(BaseModel):
    approver: str = Field(min_length=2, examples=["ravi"])
    role: Literal["ops_agent", "team_lead"]


@app.get("/v1/health")
def health():
    return {"ok": True, "message": "My first API is running."}


@app.post("/v1/refund-requests", status_code=201)
def create_refund_request(body: NewRefundRequest):
    new_id = f"rr_{len(REQUESTS) + 1:04d}"
    record = {
        "id": new_id,
        **body.model_dump(),
        "status": "PENDING",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    REQUESTS[new_id] = record
    return record


@app.get("/v1/refund-requests")
def list_refund_requests(status: str | None = None):
    items = [r for r in REQUESTS.values() if status is None or r["status"] == status]
    return {"count": len(items), "items": items}


@app.get("/v1/refund-requests/{request_id}")
def get_refund_request(request_id: str):
    if request_id not in REQUESTS:
        raise HTTPException(status_code=404, detail=f"No refund request {request_id}")
    return REQUESTS[request_id]


@app.post("/v1/refund-requests/{request_id}/approve")
def approve_refund_request(request_id: str, body: Approval):
    rr = get_refund_request(request_id)  # reuses the 404 check above

    if rr["status"] != "PENDING":
        raise HTTPException(status_code=409, detail=f"This request is already {rr['status']}.")
    if body.approver == rr["requested_by"]:
        raise HTTPException(status_code=403, detail="You asked for this refund, so you can't approve it. Someone else must.")
    limit = LIMIT_FOR_ROLE[body.role]
    if rr["amount_paise"] > limit:
        raise HTTPException(status_code=403, detail=f"The {body.role} role can approve up to Rs {limit // 100:,}.")

    rr["status"] = "APPROVED"
    rr["approved_by"] = f"{body.approver} ({body.role})"
    rr["decided_at"] = datetime.now().isoformat(timespec="seconds")
    rr["note"] = "Simulated: no money moved."
    return rr
```

**Try these in /docs, in order** (use the default example body to create `rr_0001`, by asha, ₹1,120):

| # | Do | You should see | The rule it proves |
|---|---|---|---|
| 1 | Approve `rr_0001` with `{"approver": "asha", "role": "ops_agent"}` | **403** "You asked for this refund, so you can't approve it…" | No self-approval (maker-checker) |
| 2 | Create another with `"amount_paise": 1200000` (₹12,000); it becomes `rr_0002` | 201 | none |
| 3 | Approve `rr_0002` as `{"approver": "ravi", "role": "ops_agent"}` | **403** "The ops_agent role can approve up to Rs 5,000." | Limits by role |
| 4 | Approve `rr_0002` as `{"approver": "priya", "role": "team_lead"}` | 200, `"status": "APPROVED"` | The right person can |
| 5 | Approve `rr_0001` as `{"approver": "ravi", "role": "ops_agent"}` | 200, `"note": "Simulated: no money moved."` | none |
| 6 | Approve `rr_0001` again | **409** "This request is already APPROVED." | No double approval |
| 7 | Approve with `"role": "boss"` | **422** | Only known roles exist |

**What's new:**
- `Literal["ops_agent", "team_lead"]` means "only these exact words are allowed". That's why "boss" gets 422 without any extra code.
- `LIMIT_FOR_ROLE` is a **policy table**: the business rule lives in one visible place. The desk does the same, at larger scale, in `policy/autonomy.yaml`.
- The order of checks is deliberate: does it exist (404) → is it still open (409) → is this person allowed (403) → do it. Checking cheap, certain things first is a common API design habit.

**Compare with the desk:** this is a small copy of the desk's real approval rules (bands R1 and R2, no self-approval, simulated execution). You just built the core of what you clicked through in Postman guide Part 6.

### Step B7: Stop duplicates (idempotency)

First, see the problem. In the current version, send the **same** create request twice in /docs. You get **two** requests, `rr_0001` and `rr_0002`, for the same refund. In real life, a network hiccup and an automatic retry would do exactly this, and the customer might be refunded twice.

**The fix:** the caller labels each request with a unique **Idempotency-Key** header. If the same key arrives again with the same body, the API returns the first answer and creates nothing. If the same key arrives with a **different** body, that is a caller bug, and the API answers 409.

Open the finished file `docs\practice\answer_key\refund_api.py` in Notepad. Copy everything, paste it into your `my_practice\refund_api.py`, and save. Only the create endpoint changed. Here it is, with what each part does:

```python
@app.post("/v1/refund-requests", status_code=201)
def create_refund_request(body: NewRefundRequest, response: Response,
                          idempotency_key: str | None = Header(None)):
    # 1. Refuse unsafe creates: the caller must label each request with a unique key.
    if not idempotency_key or len(idempotency_key) < 8:
        raise HTTPException(status_code=422, detail="Send an Idempotency-Key header (at least 8 characters).")

    # 2. Seen this key before? Then it is a retry: give back the first answer, create nothing.
    fingerprint = json.dumps(body.model_dump(), sort_keys=True)
    if idempotency_key in SEEN_KEYS:
        old_fingerprint, old_id = SEEN_KEYS[idempotency_key]
        if old_fingerprint != fingerprint:
            raise HTTPException(status_code=409, detail="This Idempotency-Key was already used with a different body.")
        response.status_code = 200
        return REQUESTS[old_id]

    # 3. New request: save it.
    ...   (same as before)
    SEEN_KEYS[idempotency_key] = (fingerprint, new_id)
    return record
```

- `idempotency_key: str | None = Header(None)` means "read the header called `Idempotency-Key`". FastAPI matches the underscore in the code to the dash in the header name.
- `fingerprint` is the whole body written out in a fixed order, so two identical bodies always give identical fingerprints.
- `SEEN_KEYS` remembers each key, its fingerprint, and the request it created.

**Try it in /docs.** The create endpoint now shows an `idempotency-key` box.

| # | Key | Body | You should see |
|---|---|---|---|
| 1 | `practice-0001` | default example | **201**, `rr_0001` |
| 2 | `practice-0001` | the same | **200**, `rr_0001` again: no second request |
| 3 | `practice-0001` | change `amount_paise` to 5 | **409** "already used with a different body" |
| 4 | (empty) | default | **422** "Send an Idempotency-Key header" |

**Why this is the most "senior" thing in the guide:** idempotency is what payment companies care about most in an API, because duplicate money movements are expensive and embarrassing. Stripe and Razorpay both document an idempotency key on their create calls. You've now built one, and you can explain the three outcomes (new, repeat, conflict) in an interview.

### Step B8: Check your contract, then test in Postman

1. Open **http://127.0.0.1:8001/docs** and compare it with your Step A2 table. Every row should be there. A difference means either the design or the build changed, and a PM should know which.
2. In Postman: **Import** → paste `http://127.0.0.1:8001/openapi.json` → **Import**. Postman creates a ready-made collection from your spec, with one request per endpoint.

**Why:** this is the payoff of a standard spec format. Your API documents itself, and tools build clients from it automatically.

3. In the imported collection, rerun Steps B6 and B7 in Postman and add a test to each request, like you did in guide 1 Part 2.2. For example:

```javascript
pm.test("No self-approval", () => pm.response.to.have.status(403));
```

### Step B9: Your turn (optional, but this is where learning sticks)

Ask Claude Code for help when stuck; reading its answer against your own attempt is a great way to learn.

1. **Add a reject endpoint:** `POST /v1/refund-requests/{id}/reject`, with a required `reason`. Copy the approve endpoint and change it.
2. **Add the two-person rule:** above ₹25,000, two different approvers are needed. Hint: keep a list of approvers on the request; approve only when it has two.
3. **Make the data survive a restart:** ask Claude Code "change my practice API to store requests in SQLite instead of memory". Then compare it with `desk/db.py`.
4. **Write the error table for your README:** every status code your API can return, and when.

To stop your API, click its PowerShell window and press **Ctrl+C**.

---

## Part C: Build the same endpoint without code (n8n)

n8n can **be** an API too. A Webhook node gives a workflow its own address, and a "Respond to Webhook" node sends the answer. This is how many teams expose simple automations as endpoints without writing code.

**Before you start:** n8n must be running (guide 3, Step 1: `npx.cmd n8n`, then http://localhost:5678).

### Step C1: The endpoint

1. **Create workflow** and name it `Practice: refund request API`.
2. Add a **Webhook** node:
   - **HTTP Method:** `POST`
   - **Path:** `refund-requests`
   - **Respond:** `Using 'Respond to Webhook' Node`

**Why:** this is the same as `@app.post("/v1/refund-requests")` in your code: the method plus the address.

### Step C2: The validation rule (IF node)

Add an **IF** node after the Webhook, with one condition:
- Value: `{{ Number.isInteger($json.body.amount_paise) && $json.body.amount_paise > 0 && typeof $json.body.reason === "string" && $json.body.reason.length >= 5 }}`
- Operator: **Boolean → is true**

**Why:** this does the job of your `NewRefundRequest` form, written by hand. Notice how much more you had to spell out than `Field(gt=0)` and `Field(min_length=5)`. That's the trade-off of no-code for anything with many rules.

### Step C3: The two answers

**True branch:** add **Respond to Webhook**.
- **Respond With:** `JSON`
- **Response Body:** `{{ { id: "rr_n8n_" + $execution.id, case_id: $json.body.case_id, amount_paise: $json.body.amount_paise, status: "PENDING" } }}`
- **Options → Response Code:** `201`

**False branch:** add **Respond to Webhook**.
- **Respond With:** `JSON`
- **Response Body:** `{{ { error: "bad_request", message: "amount_paise must be a whole number above 0, and reason at least 5 characters." } }}`
- **Options → Response Code:** `422`

**Why:** status codes matter just as much in no-code. A caller's program reads 201 or 422, not your wording.

### Step C4: Test it in Postman

1. Click **Execute workflow** in n8n. It now waits for one test call.
2. In Postman, send `POST http://localhost:5678/webhook-test/refund-requests` with raw JSON `{"case_id": "C-0053", "amount_paise": 112000, "reason": "Debited, no order", "requested_by": "asha"}`.

**You should see:** 201 and the new ID. Execute again and send `"amount_paise": -5`: you get 422.

### Step C5: Code or no-code? Write down what you noticed

| | FastAPI (code) | n8n (no-code) |
|---|---|---|
| Time to first endpoint | ~10 minutes, with paste-ready code | ~10 minutes |
| Validation | Rules on a form; error messages written for you | Written by hand, in an expression |
| Documentation | Generated automatically (`/docs`, OpenAPI) | None by default; you write it |
| Storage | You add a database | Add n8n's Data tables, a Google Sheet, or call another API |
| Good for | The product's core: rules, money, permissions | Glue: connecting tools, simple intake endpoints, prototypes |

**The PM takeaway:** Fendr uses **code** for the parts that decide clocks, money and permissions, and **n8n** for the glue around it (intake, alerts). Being able to say why, from having built both, is a strong interview answer.

---

## Part D: What a production API adds (know the words)

You don't need to build these now, but an API PM is expected to know them. Where the desk already has one, it's noted.

| Topic | Plain meaning | In the desk? |
|---|---|---|
| **Authentication** | Proving who the caller is, usually with an API key or a login token, instead of trusting `requested_by` | Not yet (a known prototype gap). Webhooks are signed. |
| **Authorization** | What that caller may do | Yes: roles and approval bands |
| **Idempotency** | Retries never duplicate | Yes: cases, webhooks, alerts |
| **Versioning** | `/v1`, `/v2`, so changes don't break callers | Yes: `/v1` |
| **Pagination** | Return big lists in pages (`limit`, `cursor`) | Partly: `limit` |
| **Rate limiting** | Cap how many calls a caller can make per minute (answer: 429) | No |
| **Webhooks** | The API calls **you** when something happens, signed so you can trust it | Yes: incoming PSP webhooks, HMAC-signed |
| **Error format** | Every error shaped the same way, with a code and a message | Mostly |
| **Changelog and deprecation** | Telling callers what changed, and giving notice before removing anything | `PLAN.md` change log; no public changelog yet |
| **SLA** | Promised uptime and speed | No: it's a prototype |

## How to talk about this in an interview

- "I designed the contract first: resources, methods, status codes, and what must never happen."
- "I built it in FastAPI with validation on the request models, role-based approval limits, no self-approval, and idempotency keys on create. Then I generated the OpenAPI spec and imported it into Postman as a test suite."
- "I rebuilt the same endpoint in n8n to compare. Code is better for rules and money; n8n is better for glue. That's the split I used in Fendr."
- "It's practice on synthetic data. The desk's real API applies the same ideas at larger scale."
