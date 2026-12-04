# Start here: open the desk, and the basics you need for the practice guides

> Prototype on synthetic data; no production users. Everything runs on your own laptop.

This page assumes you have never used a terminal. Read it once, top to bottom. It takes about 20 minutes.

**Order of the practice guides:**

| # | Guide | You learn to… |
|---|---|---|
| 0 | This page | open the desk, use a terminal, read addresses like `localhost:3000` |
| 1 | [postman_api.md](postman_api.md) | **use** an API someone else built: send requests, read answers, write tests |
| 2 | [build_your_own_api.md](build_your_own_api.md) | **create** your own small API, first with code (copy-paste), then without code in n8n |
| 3 | [n8n_intake_agent.md](n8n_intake_agent.md) | **create** an AI agent workflow that uses an API |

To understand why the product has agents and APIs at all, read [../how_fendr_uses_agents_and_apis.md](../how_fendr_uses_agents_and_apis.md).

---

## 1. The fastest way: double-click to open the desk

1. Open **File Explorer** (the yellow folder icon on your taskbar).
2. Go to the project folder: `E:\Job\AI PM\Payments - project\payments-dispute-desk`.
3. Double-click **`start_desk.bat`**. If Windows shows "Windows protected your PC", click **More info → Run anyway**. It's your own file, written for this project. You can open it in Notepad first to read what it does: every line has a comment.

**What happens:**
- A small "Fendr launcher" window appears and prints what it is doing.
- One or two black windows open:
  - **"Fendr API - keep this window open"**: the desk's engine.
  - **"Fendr web app - keep this window open"**: the screens.
- After about 15 seconds, your browser opens **http://localhost:3000**.

If the browser says **"This site can't be reached"**, wait 10 seconds and press **F5** to refresh. The web app takes a little while to start the first time.

**To stop the desk:** close the two "keep this window open" windows.

**Why it didn't open for you before:** an address like `localhost:3000` only works while a program on your laptop is running and answering at that address. Nothing was running, so the browser had nobody to talk to. The website doesn't live on the internet; your laptop **is** the server.

---

## 2. What you'll find in the web app

| Address | What it is |
|---|---|
| http://localhost:3000 | Landing page: what Fendr is |
| http://localhost:3000/desk | **Case queue**: every open case, most urgent first. Click a case ID to open it. |
| http://localhost:3000/desk/approvals | **Approvals**: refunds and replies waiting for a person to approve |
| http://localhost:3000/desk/intake | **New case**: type a customer complaint and open a case |
| http://localhost:3000/desk/agent-payments | **Agent payments**: what customers allowed their AI agents to buy, and the spend-guard checks |
| http://localhost:3000/desk/rules | **Rules**: every deadline rule, its source, and whether it has been checked (⚠️ verify) |
| http://127.0.0.1:8000/docs | The API's own documentation page, where you can try every API call in the browser |

**A 5-minute tour:**
1. On the queue, click **C-0065** (an AI agent paid outside what the customer allowed).
2. Read the tabs, then click **Propose refund** with your name.
3. Go to **Approvals**, change the name to someone else, and click **Approve**.

The refund is simulated; no money moves.

---

## 3. What is PowerShell? Is it the same as Command Prompt?

A **terminal** is a window where you type instructions to the computer instead of clicking. Windows has two:

| | Command Prompt (`cmd`) | PowerShell |
|---|---|---|
| Age | The old one, from the 1980s | The newer one, from 2006 |
| Looks like | Black window, `C:\>` | Blue or black window, `PS C:\>` |
| For this project | Works for every command | Works for every command, if you use `npm.cmd` and `npx.cmd` (see 3.3) |

The practice guides use **PowerShell** because it is the default on Windows 11. Think of both as a chat with your computer: you type one instruction, press **Enter**, and it replies in text.

### 3.1 Open PowerShell already "inside" the project folder (the easy trick)

1. In File Explorer, go to `E:\Job\AI PM\Payments - project\payments-dispute-desk`.
2. Click once in the **address bar** at the top (where the folder path is shown). The path turns blue.
3. Type `powershell` and press **Enter**.

A PowerShell window opens, and its prompt ends with `payments-dispute-desk>`. That means it is "standing in" the project folder.

**Why this matters:** commands like `.venv\Scripts\python …` are written relative to the project folder. Run from anywhere else, Windows can't find those files and says "not recognized".

*Other way:* right-click an empty spot inside the folder → **Open in Terminal** (Windows 11).

### 3.2 How to run a command from a guide

1. Copy the command from the guide (select it, **Ctrl+C**).
2. Click inside the PowerShell window and paste it with **Ctrl+V** (or right-click).
3. Press **Enter**.

Two kinds of command:
- **Quick commands** finish in seconds and give you the prompt back. Example: `.venv\Scripts\python -m scripts.init_db` rebuilds the demo data.
- **Server commands** keep running and never give the prompt back. Example: `.venv\Scripts\python -m uvicorn api.main:app` starts the API. **That's normal: the window is now busy being a server.** Leave it open. Open another PowerShell window (3.1 again) for your next command.

**To stop a server:** click its window and press **Ctrl+C** (or just close the window).

### 3.3 One Windows gotcha: `npm` and `npx` in PowerShell

On many Windows laptops, typing `npm …` in PowerShell gives a red error: *"running scripts is disabled on this system"*. That's a Windows safety setting. The fix is to type **`npm.cmd`** instead of `npm`, and **`npx.cmd`** instead of `npx`. The guides already do this. (In Command Prompt, plain `npm` works.)

Don't change the Windows safety setting to get around it; the `.cmd` form is enough.

### 3.4 Open the desk by hand (what `start_desk.bat` does for you)

PowerShell window 1 (the API; leave it running):

```powershell
.venv\Scripts\python -m uvicorn api.main:app
```

Wait for `Uvicorn running on http://127.0.0.1:8000`.

PowerShell window 2 (the web app; leave it running):

```powershell
npm.cmd --prefix web run dev
```

Wait for `Ready`, then open http://localhost:3000.

If window 1 says **"address already in use"** or **"only one usage of each socket address"**, the API is already running somewhere, for example from an earlier session. That's fine: skip window 1 and carry on. Restarting your laptop clears any leftovers.

### 3.5 Start fresh (reset the demo data)

```powershell
.venv\Scripts\python -m scripts.init_db
```

**Why:** approving a refund closes that case. A reset brings back the same 178 synthetic cases, so the guides' examples behave as written. You can run it while the API is running.

---

## 4. Words you'll meet in every guide

| Word | Plain meaning |
|---|---|
| **localhost** / **127.0.0.1** | "This computer". Both point to your own laptop, never the internet. |
| **Port** (`:3000`, `:8000`) | A door number on your laptop. Several programs can run at once, each answering at its own door: the web app at 3000, the API at 8000, n8n at 5678, your practice API at 8001. |
| **Server** | A program that waits for requests and answers them. The API is a server; so is the web app. |
| **API** | A menu of requests a program accepts, and the shape of each answer. The web app, Postman and n8n all use the desk through its API. |
| **Endpoint** | One item on that menu, such as `GET /v1/cases` (list cases). |
| **JSON** | The text format APIs use for data: `{"case_id": "C-0053", "amount_paise": 112000}` |
| **`.venv`** | The project's own private copy of Python and its add-ons, so this project never clashes with anything else on your laptop. That's why commands start with `.venv\Scripts\python`. |
| **Terminal / PowerShell / Command Prompt** | The text window where you type commands. |
| **Ctrl+C** (in a terminal) | Stop the running program. (In a terminal it does not copy; select text and right-click to copy.) |

---

## 5. If something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| Browser: "This site can't be reached" at `localhost:3000` | The web app isn't running yet | Double-click `start_desk.bat`, or wait 10 seconds and refresh |
| Web app: "Can't reach the desk API" | The web app runs, but the API doesn't | Start the API (3.4, window 1) |
| PowerShell: `… is not recognized as … command` | You're not in the project folder, or a typo | Open PowerShell with the address-bar trick (3.1) |
| PowerShell: "running scripts is disabled" | The npm gotcha | Use `npm.cmd` / `npx.cmd` (3.3) |
| A black window closes immediately | The program hit an error and quit | Run the same command by hand in PowerShell (3.4) to read the error, then ask Claude Code |
