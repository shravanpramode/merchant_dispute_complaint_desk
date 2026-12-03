-- Merchant Dispute and Complaint Desk: database schema
-- Prototype on synthetic data; no production users.
-- Written in plain SQL that runs on SQLite (local tests and evals) and Postgres (Supabase, hosted demo).
-- Money is stored in paise as whole numbers (Rs 1 = 100 paise) so there are no rounding errors.
-- Times are ISO-8601 strings in India Standard Time (+05:30).

CREATE TABLE IF NOT EXISTS merchants (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  city TEXT,
  refund_sla_days INTEGER NOT NULL,         -- the merchant's own refund promise (policy, not regulation)
  statement_descriptor TEXT                 -- the short name printed on the customer's bank or card statement (fictional)
);

-- PSP = payment service provider: connects the merchant to banks and card networks. Labels are fictional.
CREATE TABLE IF NOT EXISTS psps (
  id TEXT PRIMARY KEY,
  label TEXT NOT NULL,
  card_dispute_sla_days INTEGER NOT NULL     -- days the PSP gives the merchant to reply to a chargeback (modeled)
);

-- Customers appear only as tokens (random stand-ins), never real identities.
CREATE TABLE IF NOT EXISTS customers (
  token TEXT PRIMARY KEY,
  display_name TEXT NOT NULL,                -- fictional name for the demo UI
  masked_handle TEXT                         -- masked contact, e.g. pr***@example.test
);

-- Mandate = a standing permission from the customer: UPI AutoPay, UPI Reserve Pay, or an AI-agent mandate.
CREATE TABLE IF NOT EXISTS mandates (
  id TEXT PRIMARY KEY,
  type TEXT NOT NULL CHECK (type IN ('autopay','reserve_pay','agent','enach','card_emandate')),
  customer_token TEXT NOT NULL REFERENCES customers(token),
  merchant_id TEXT REFERENCES merchants(id), -- for AutoPay / Reserve Pay: the merchant that may debit
  agent_id TEXT,                             -- for agent mandates
  agent_platform TEXT,
  agent_login_id TEXT,                       -- login the customer used at the agent platform (Visa CE evidence)
  instruction_text TEXT,
  scope_json TEXT,                           -- categories, merchant allowlist
  per_payment_cap_paise INTEGER,
  total_cap_paise INTEGER,                   -- for Reserve Pay: the blocked amount
  valid_from TEXT NOT NULL,
  expires_at TEXT,
  revoked_at TEXT,
  notice_log_json TEXT,                      -- AutoPay pre-debit notices sent
  rail TEXT NOT NULL,
  signature TEXT NOT NULL                    -- mock HMAC-SHA256, for demonstration only
);

CREATE TABLE IF NOT EXISTS transactions (
  id TEXT PRIMARY KEY,
  rail TEXT NOT NULL CHECK (rail IN ('UPI','UPI_AUTOPAY','UPI_RESERVE_PAY','CARD','ENACH','NETBANKING','WALLET')),
  upi_flow TEXT,                             -- P2M (person to merchant) or P2P (person to person)
  network TEXT,                              -- VISA, MASTERCARD or RUPAY for cards
  psp_id TEXT NOT NULL REFERENCES psps(id),
  merchant_id TEXT NOT NULL REFERENCES merchants(id),
  customer_token TEXT NOT NULL REFERENCES customers(token),
  amount_paise INTEGER NOT NULL,
  status TEXT NOT NULL,                      -- SUCCESS, DEBITED_NO_CONFIRMATION, DEBITED_NOT_CREDITED, REVERSED
  credit_confirmed INTEGER,                  -- 1 if the merchant's account actually received the money
  card_token TEXT,                           -- tokens only; never a card number
  card_last4 TEXT,
  three_ds TEXT,                             -- card authentication result: Y (authenticated), N (not), U (unavailable)
  vpa_token TEXT,                            -- tokenized UPI ID
  rrn TEXT,                                  -- retrieval reference number (fictional)
  device_id TEXT,
  ip_hash TEXT,
  login_id TEXT,
  mandate_id TEXT REFERENCES mandates(id),
  cart_id TEXT,
  idempotency_key TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY,
  txn_id TEXT REFERENCES transactions(id),
  merchant_id TEXT NOT NULL REFERENCES merchants(id),
  customer_token TEXT NOT NULL REFERENCES customers(token),
  items_json TEXT NOT NULL,
  amount_paise INTEGER NOT NULL,
  status TEXT NOT NULL,                      -- CREATED, NOT_CREATED, DELIVERED, CANCELLED
  disputed INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS deliveries (
  order_id TEXT PRIMARY KEY REFERENCES orders(id),
  status TEXT NOT NULL,                      -- DELIVERED, IN_TRANSIT, LOST, NOT_SHIPPED
  proof_json TEXT,
  delivered_at TEXT
);

CREATE TABLE IF NOT EXISTS refunds (
  id TEXT PRIMARY KEY,
  txn_id TEXT NOT NULL REFERENCES transactions(id),
  amount_paise INTEGER NOT NULL,
  status TEXT NOT NULL,                      -- PENDING, PROCESSED, FAILED
  psp_ref TEXT,
  requested_at TEXT NOT NULL,
  promised_by TEXT,
  processed_at TEXT
);

-- Every step an AI agent took, hash-chained per mandate: each row stores the previous row's hash,
-- so any edit to an earlier row breaks the chain and is detectable.
CREATE TABLE IF NOT EXISTS agent_action_log (
  id INTEGER PRIMARY KEY,
  mandate_id TEXT NOT NULL REFERENCES mandates(id),
  ts TEXT NOT NULL,
  step TEXT NOT NULL,                        -- INSTRUCTION, CART_BUILT, GUARD_CHECK, PAYMENT_SUBMITTED, ORDER_CONFIRMED
  cart_id TEXT,
  payload_json TEXT,
  decision TEXT,                             -- ALLOW / BLOCK for GUARD_CHECK
  reason TEXT,
  prev_hash TEXT,
  hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rules (
  id TEXT PRIMARY KEY,
  role TEXT NOT NULL CHECK (role IN ('clock','reference')),
  title TEXT NOT NULL,
  case_types TEXT,                           -- pipe-separated, e.g. E|I1|I2
  rails TEXT,
  networks TEXT,
  reason_codes TEXT,
  value TEXT NOT NULL,
  clock_def TEXT,
  clock_param INTEGER,
  source_name TEXT NOT NULL,
  source_url TEXT,
  citation TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('checked','verify','policy')),
  last_checked TEXT,
  plain_summary TEXT NOT NULL,
  notes TEXT,
  source_hash TEXT
);

CREATE TABLE IF NOT EXISTS cases (
  id TEXT PRIMARY KEY,
  source TEXT NOT NULL,                      -- psp_webhook, udir_complaint, chargeback_notice, support_ticket, mandate_complaint
  intake_json TEXT NOT NULL,
  txn_id TEXT REFERENCES transactions(id),
  merchant_id TEXT REFERENCES merchants(id),
  psp_id TEXT REFERENCES psps(id),
  customer_token TEXT REFERENCES customers(token),
  amount_paise INTEGER,
  received_at TEXT NOT NULL,
  notice_respond_by TEXT,                    -- from the PSP's chargeback notice, when there is one
  case_type TEXT,                            -- filled by triage
  rail TEXT,
  reason_code TEXT,
  rule_id TEXT,
  clock_start TEXT,
  due_at TEXT,
  status TEXT NOT NULL,                      -- NEW, TRIAGED, AWAITING_APPROVAL, NEEDS_HUMAN, SUBMITTED, CLOSED
  outcome TEXT,                              -- answered_in_time, missed, won, lost, refunded, routed, informed, accepted
  presort_json TEXT,                         -- code-only first sort (type, rail, clock) before any AI runs
  idempotency_key TEXT UNIQUE,
  retain_until TEXT,
  created_at TEXT NOT NULL
);

-- What the generator knows the right answer to be. Never shown to the triage agent; used to draft the golden set.
CREATE TABLE IF NOT EXISTS synthetic_truth (
  case_id TEXT PRIMARY KEY REFERENCES cases(id),
  truth_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evidence_packs (
  case_id TEXT NOT NULL REFERENCES cases(id),
  version INTEGER NOT NULL,
  sections_json TEXT NOT NULL,
  completeness REAL,
  narrative TEXT,
  created_at TEXT NOT NULL,
  PRIMARY KEY (case_id, version)
);

CREATE TABLE IF NOT EXISTS decisions (
  id TEXT PRIMARY KEY,
  case_id TEXT NOT NULL REFERENCES cases(id),
  recommendation TEXT NOT NULL,
  confidence REAL,
  proposed_action_json TEXT,
  autonomy_level TEXT,
  approval_band TEXT,
  status TEXT NOT NULL,
  approver TEXT,
  override_type TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS approvals (
  id TEXT PRIMARY KEY,
  decision_id TEXT NOT NULL REFERENCES decisions(id),
  action TEXT NOT NULL,
  amount_paise INTEGER,
  band TEXT,
  requested_by TEXT,
  requested_at TEXT NOT NULL,
  decided_by TEXT,
  decided_at TEXT,
  outcome TEXT,
  reason TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY,
  ts TEXT NOT NULL,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  target TEXT,
  result TEXT NOT NULL,
  details_json TEXT
);

CREATE TABLE IF NOT EXISTS traces (
  id INTEGER PRIMARY KEY,
  case_id TEXT,
  run_id TEXT NOT NULL,
  step INTEGER NOT NULL,
  tool TEXT,
  model TEXT,
  tokens_in INTEGER,
  tokens_out INTEGER,
  cost_usd REAL,
  latency_ms INTEGER,
  ok INTEGER,
  summary TEXT,
  ts TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS webhook_events (
  event_id TEXT PRIMARY KEY,
  psp_id TEXT NOT NULL,
  received_at TEXT NOT NULL,
  payload_hash TEXT NOT NULL,
  case_id TEXT,
  result TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS alerts (
  id INTEGER PRIMARY KEY,
  kind TEXT NOT NULL,
  target TEXT,
  message TEXT NOT NULL,
  created_at TEXT NOT NULL,
  cleared_at TEXT
);

-- Spend-guard receipts: when the guard allows an agent payment, it issues a signed receipt (modeled on the
-- signed payment receipts that agent-payment protocols describe). The merchant can later attach it as evidence.
CREATE TABLE IF NOT EXISTS agent_receipts (
  id TEXT PRIMARY KEY,
  mandate_id TEXT NOT NULL REFERENCES mandates(id),
  cart_id TEXT,
  merchant_id TEXT,
  amount_paise INTEGER NOT NULL,
  decision TEXT NOT NULL,                    -- ALLOW or BLOCK
  payload_json TEXT NOT NULL,
  signature TEXT NOT NULL,                   -- mock HMAC-SHA256, for demonstration only
  issued_at TEXT NOT NULL
);

-- Extra evidence an ops person attaches to a dispute (the "attach evidence" step of the dispute API).
CREATE TABLE IF NOT EXISTS evidence_attachments (
  id TEXT PRIMARY KEY,
  case_id TEXT NOT NULL REFERENCES cases(id),
  kind TEXT NOT NULL,                        -- delivery_proof, invoice, chat_log, mandate_record, agent_receipt, other
  description TEXT NOT NULL,
  source TEXT,                               -- where it came from (a mock connector, a person, a file name)
  added_by TEXT NOT NULL,
  added_at TEXT NOT NULL
);

-- Idempotency for POST requests: the first response is stored and returned again for a repeat with the same key.
CREATE TABLE IF NOT EXISTS idempotency_keys (
  key TEXT PRIMARY KEY,
  endpoint TEXT NOT NULL,
  request_hash TEXT NOT NULL,
  response_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);
