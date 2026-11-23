# Merchant Dispute and Complaint Desk

> **Prototype on synthetic data; no production users.** All merchants, payment providers, agent platforms and customers in this project are fictional. No real card numbers or customer data are used.

A prototype exploring how a merchant's operations team could resolve UPI and card payment problems in one place, and how evidence from AI-agent payments could reach the dispute.

**What it does (in progress):** takes a failed payment, chargeback, UPI complaint or mandate complaint from any payment provider; classifies it; starts the governing clock with a cited rule (computed by code, never by the AI); builds an evidence pack, including what a customer allowed their AI agent to buy; and recommends refund, accept or fight, acting only at the level the autonomy ladder allows.

**Status:** Day 1 of a 2-day build. See [PRD.md](PRD.md), [PLAN.md](PLAN.md) and [BUILD_LOG.md](BUILD_LOG.md). Run instructions, the eval scorecard and screenshots will be added as the build progresses.

## Run it (so far)

```powershell
.venv\Scripts\python -m scripts.init_db        # builds data/desk.db: rules table + synthetic cases, prints counts
.venv\Scripts\python -m scripts.export_review  # writes data/samples/review_10.md
.venv\Scripts\python -m pytest -q              # data checks
```

**How numbers are labeled here:** *measured* (from this project's own eval runs on synthetic data), *reported* (from a cited source) or *modeled/targeted* (an assumption or goal).

License: MIT.
