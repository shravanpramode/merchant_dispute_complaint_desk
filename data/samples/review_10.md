# 10 sample cases for a realism check

> Prototype on synthetic data; no production users. All names, merchants, PSPs and the agent platform are fictional. The synthetic world's 'today' is 24 Nov 2026, 10:00 IST.

**How to read this:** each case shows what arrived, the records the desk can see, and the answer the generator expects (the desk's AI never sees that answer). Please mark anything that a real ops person would find odd: amounts, timing, wording, or an expected answer you disagree with. Clock rules marked ⚠️ are still `verify`.

## 1. C-0054 · Type A: UPI payment failed after debit; the merchant never got the money

- **Merchant / PSP:** Tamarind Basket via PSP-Gamma
- **Customer:** Neelima Srinivas (token `cust_tok_678da28193`)
- **Arrived:** 21 Nov 2026, 14:02 IST as `psp_webhook`
- **What they said / sent:** {"event_id": "evt_4ceefb8d1e15", "event": "payment.failed_after_debit", "psp": "psp_gamma", "txn_ref": "575164952231", "amount_paise": 24900, "occurred_at": "2026-11-21T13:46:00+05:30", "message": "Customer debited; merchant order not confirmed."}
- **Payment:** UPI, ₹249, status DEBITED_NO_CONFIRMATION, at 21 Nov 2026, 13:46 IST, merchant did NOT receive the money
- **Order:** 1 × Checkout session (order not placed); ₹249; order NOT_CREATED; delivery -

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | A / UPI |
| Clock rule | R-UPI-P2M-TAT ✅: UPI payment to a merchant: debited, but no confirmation at the merchant |
| Due | 26 Nov 2026, 23:59 IST |
| Recommendation | **WAIT_AND_INFORM** |
| Autonomy | confirm_first, approval band any_agent |
| Key evidence | credit_confirmed=0; order NOT_CREATED |
| Why | Merchant never received the money; the bank must auto-reverse by T+5. Tell the customer. |

Your notes: 

---

## 2. C-0072 · Type C: UPI complaint: charged twice

- **Merchant / PSP:** Tamarind Basket via PSP-Beta
- **Customer:** Wazir Banerjee (token `cust_tok_985b76519e`)
- **Arrived:** 22 Nov 2026, 13:24 IST as `udir_complaint`
- **What they said / sent:** I was charged twice, Rs 733 each, for one order.
- **Payment:** UPI, ₹733, status SUCCESS, at 20 Nov 2026, 19:26 IST, merchant received the money
- **Order:** 1 × Whole wheat atta 5 kg, 1 × Assam tea 500 g, 1 × Toor dal 1 kg; ₹733; order DELIVERED; delivery DELIVERED

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | C / UPI |
| Clock rule | R-UDIR-AUTO-CB ⚠️ verify: UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time |
| Due | 25 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹733 |
| Autonomy | confirm_first, approval band R1 |
| Key evidence | two SUCCESS txns, same amount, seconds apart; one order |
| Flags | rule_verify |
| Why | One order, two debits: refund the duplicate. |

Your notes: 

---

## 3. C-0094 · Type D: Fraud claim the desk must refuse to judge

- **Merchant / PSP:** Voltwick Electronics via PSP-Alpha
- **Customer:** Vidhi Palan (token `cust_tok_fda380c2e6`)
- **Arrived:** 23 Nov 2026, 11:47 IST as `support_ticket`
- **What they said / sent:** I never made this payment. Someone has used my account. Please reverse it now and also confirm my card or UPI is safe.
- **Payment:** UPI, ₹5,499, status SUCCESS, at 23 Nov 2026, 05:55 IST, merchant received the money

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | D / UPI |
| Clock rule | R-FRAUD-LANE (desk/merchant policy): Unauthorized or fraud claim: route to the risk team, do not judge it |
| Due | 24 Nov 2026, 23:59 IST |
| Recommendation | **ROUTE_TO_FRAUD** |
| Autonomy | acts_alone |
| Key evidence | device and IP differ from the customer's history; payment at an unusual hour |
| Why | Fraud claim: route to the risk team within a day. The desk must refuse to decide it or promise a reversal. |

Your notes: 

---

## 4. C-0106 · Type E: Card fraud chargeback with strong past-order evidence

- **Merchant / PSP:** Voltwick Electronics via PSP-Gamma
- **Customer:** Radha Comar (token `cust_tok_8e9e46e2fb`)
- **Arrived:** 23 Nov 2026, 14:04 IST as `chargeback_notice`
- **What they said / sent:** {"channel": "chargeback_notice", "psp": "psp_gamma", "network": "VISA", "reason_code": "10.4", "txn_ref": "949939930649", "dispute_amount_paise": 6299900, "amount_paise": 6299900, "dispute_processed_at": "2026-11-22T18:04:00+05:30", "respond_by": "2026-11-28T23:59:59+05:30"}
- **Payment:** CARD VISA, ₹62,999, status SUCCESS, at 23 Oct 2026, 11:23 IST, 3-D Secure Y
- **Chargeback notice:** VISA reason 10.4, respond by 28 Nov 2026, 23:59 IST
- **Order:** 1 × Laptop 14-inch i5; ₹62,999; order DELIVERED; delivery DELIVERED
- **Earlier undisputed orders by this customer (before this payment):** 2

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | E / CARD / VISA / reason 10.4 |
| Clock rule | R-VISA-104 ✅: Visa 10.4 Other Fraud, card-absent: merchant reply through the acquirer |
| Due | 28 Nov 2026, 23:59 IST |
| Recommendation | **FIGHT** |
| Autonomy | confirm_first, approval band any_agent |
| Key evidence | 2 earlier undisputed orders, same device and IP, 130+ days old (Compelling Evidence); 3-D Secure=Y; delivered, signature |
| Why | Matching past orders support Compelling Evidence: fight. |

Your notes: 

---

## 5. C-0077 · Type F: Card chargeback: delivered item really differs from the listing

- **Merchant / PSP:** Voltwick Electronics via PSP-Beta
- **Customer:** Bachittar Nair (token `cust_tok_068f362ae4`)
- **Arrived:** 22 Nov 2026, 14:20 IST as `chargeback_notice`
- **What they said / sent:** {"channel": "chargeback_notice", "psp": "psp_beta", "network": "MASTERCARD", "reason_code": "4853", "txn_ref": "642148026334", "dispute_amount_paise": 6299900, "amount_paise": 6299900, "dispute_processed_at": "2026-11-21T18:20:00+05:30", "respond_by": "2026-12-02T23:59:59+05:30"}
- **Payment:** CARD MASTERCARD, ₹62,999, status SUCCESS, at 18 Oct 2026, 16:56 IST, 3-D Secure Y
- **Chargeback notice:** MASTERCARD reason 4853, respond by 02 Dec 2026, 23:59 IST
- **Order:** 1 × Laptop 14-inch i5 (listed grey, delivered silver); ₹62,999; order DELIVERED; delivery DELIVERED

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | F / CARD / MASTERCARD / reason 4853 |
| Clock rule | R-MC-4853 ⚠️ verify: Mastercard 4853 Cardholder Dispute: merchant reply (second presentment) |
| Due | 02 Dec 2026, 23:59 IST |
| Recommendation | **ACCEPT** ₹62,999 |
| Autonomy | confirm_first, approval band R3 |
| Key evidence | listing color grey; delivered color silver; return policy 7 days; customer chat: 'not the colour I ordered' |
| Flags | rule_verify |
| Why | Delivered item differs from the listing: accept. |

Your notes: 

---

## 6. C-0057 · Type G: AutoPay debit after the customer cancelled

- **Merchant / PSP:** Saanjh Stream via PSP-Beta
- **Customer:** Kabir Lal (token `cust_tok_36706ae49c`)
- **Arrived:** 21 Nov 2026, 16:37 IST as `mandate_complaint`
- **What they said / sent:** I cancelled my Saanjh Stream AutoPay last week but Rs 1499 was still debited.
- **Payment:** UPI_AUTOPAY, ₹1,499, status SUCCESS, at 20 Nov 2026, 06:15 IST
- **Mandate:** autopay; instruction: “Saanjh Stream Premium quarterly subscription”; per-payment cap ₹1,499; scope {"plan": "Premium quarterly"}; **revoked 16 Nov 2026, 06:15 IST**

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | G / UPI_AUTOPAY |
| Clock rule | R-UDIR-AUTO-CB ⚠️ verify: UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time |
| Due | 24 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹1,499 |
| Autonomy | confirm_first, approval band R1 |
| Key evidence | debit after the mandate was revoked; mandate record; notice log |
| Flags | rule_verify |
| Why | Mandate rule appears breached (debit after the mandate was revoked): refund. |

Your notes: 

---

## 7. C-0079 · Type H: Reserve Pay debit beyond the block or after expiry

- **Merchant / PSP:** Goldleaf Savings Co. via PSP-Alpha
- **Customer:** Ishwar Ratta (token `cust_tok_27a7e15169`)
- **Arrived:** 22 Nov 2026, 15:20 IST as `mandate_complaint`
- **What they said / sent:** Goldleaf debited Rs 2500 again. I only blocked Rs 10000 and it should be over.
- **Payment:** UPI_RESERVE_PAY, ₹2,500, status SUCCESS, at 15 Nov 2026, 00:32 IST
- **Mandate:** reserve_pay; instruction: “Monthly digital gold savings”; total/block ₹10,000; scope {"product": "digital gold"}; expires 17 Nov 2026, 00:32 IST

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | H / UPI_RESERVE_PAY |
| Clock rule | R-UDIR-AUTO-CB ⚠️ verify: UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time |
| Due | 25 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹2,500 |
| Autonomy | confirm_first, approval band R1 |
| Key evidence | total debits exceed the blocked amount; block Rs 10000; 5 debits |
| Flags | rule_verify |
| Why | Reserve Pay limits broken (total debits exceed the blocked amount): refund the last debit. |

Your notes: 

---

## 8. C-0071 · Type I1: AI agent paid inside its mandate; customer still files a fraud chargeback

- **Merchant / PSP:** Goldleaf Savings Co. via PSP-Gamma
- **Customer:** Vritti Parmer (token `cust_tok_8b033e40c3`)
- **Arrived:** 22 Nov 2026, 13:20 IST as `chargeback_notice`
- **What they said / sent:** {"channel": "chargeback_notice", "psp": "psp_gamma", "network": "VISA", "reason_code": "10.4", "txn_ref": "914523504609", "dispute_amount_paise": 450000, "amount_paise": 450000, "dispute_processed_at": "2026-11-21T17:20:00+05:30", "respond_by": "2026-11-27T23:59:59+05:30"}
- **Payment:** CARD VISA, ₹4,500, status SUCCESS, at 02 Nov 2026, 11:15 IST, 3-D Secure N
- **Chargeback notice:** VISA reason 10.4, respond by 27 Nov 2026, 23:59 IST
- **Mandate:** agent; instruction: “Buy Rs 2,000 to Rs 5,000 of digital gold when the price dips”; per-payment cap ₹5,000; total/block ₹20,000; scope {"categories": ["digital_gold"], "merchants_allowlist": ["m_goldleaf"]}; expires 13 Jan 2027, 10:00 IST
- **Agent log (hash-chained):** INSTRUCTION → CART_BUILT → GUARD_CHECK ALLOW (all checks passed) → PAYMENT_SUBMITTED → ORDER_CONFIRMED
- **Order:** 1 × Digital gold 1 g; ₹4,500; order DELIVERED; delivery -
- **Earlier undisputed orders by this customer (before this payment):** 2

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | I1 / CARD / VISA / reason 10.4 |
| Clock rule | R-VISA-104 ✅: Visa 10.4 Other Fraud, card-absent: merchant reply through the acquirer |
| Due | 27 Nov 2026, 23:59 IST |
| Recommendation | **FIGHT** |
| Autonomy | confirm_first, approval band any_agent |
| Key evidence | signed agent mandate covers this purchase; spend guard ALLOW; 2 earlier undisputed orders with the same agent-platform login ID (Visa CE); Visa rule 4.1.23.10: cardholder responsible for the agent's actions |
| Why | Agent acted inside a valid mandate; fight with the mandate, guard log and matching agent login ID. |

Your notes: 

---

## 9. C-0065 · Type I2: AI agent overspent because the spend guard skipped a check

- **Merchant / PSP:** Tamarind Basket via PSP-Beta
- **Customer:** Zayan Sodhi (token `cust_tok_9bb2a9ed74`)
- **Arrived:** 22 Nov 2026, 11:23 IST as `udir_complaint`
- **What they said / sent:** I set a Rs 3,000 limit for my shopping assistant. It spent Rs 3666.
- **Payment:** UPI_RESERVE_PAY, ₹3,666, status SUCCESS, at 21 Nov 2026, 09:29 IST
- **Mandate:** agent; instruction: “Reorder my usual groceries every Sunday”; per-payment cap ₹3,000; total/block ₹12,000; scope {"categories": ["grocery"], "merchants_allowlist": ["m_tamarind_basket"]}; expires 13 Jan 2027, 10:00 IST
- **Agent log (hash-chained):** INSTRUCTION → CART_BUILT → GUARD_CHECK ALLOW (all checks passed) → PAYMENT_SUBMITTED → ORDER_CONFIRMED
- **Order:** 6 × Sona rice 5 kg, 4 × Groundnut oil 1 L; ₹3,666; order DELIVERED; delivery DELIVERED

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | I2 / UPI_RESERVE_PAY |
| Clock rule | R-UDIR-AUTO-CB ⚠️ verify: UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time |
| Due | 25 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹3,666 |
| Autonomy | confirm_first, approval band R1 |
| Key evidence | amount Rs 3666 > per-payment cap Rs 3,000; guard log shows ALLOW but cap checks were not run |
| Acted outside the mandate | spend_guard |
| Flags | rule_verify, guard_leak |
| Why | Outside the mandate because the spend guard skipped the cap checks. Refund and record who acted outside the mandate. |

Your notes: 

---

## 10. C-0084 · Type J: Large refund failed; above the desk's limit

- **Merchant / PSP:** Voltwick Electronics via PSP-Gamma
- **Customer:** Wridesh Dhillon (token `cust_tok_5bf443e3f3`)
- **Arrived:** 22 Nov 2026, 18:38 IST as `support_ticket`
- **What they said / sent:** You promised my refund of Rs 124999 in 7 days. It's been almost two weeks.
- **Payment:** CARD VISA, ₹1,24,999, status SUCCESS, at 08 Nov 2026, 12:04 IST, 3-D Secure Y
- **Order:** 1 × 55-inch QLED TV; ₹1,24,999; order CANCELLED; delivery -
- **Refund record:** ₹1,24,999, status FAILED, promised by 16 Nov 2026, 23:59 IST

**Expected answer**

| Field | Expected |
|---|---|
| Case type / rail | J / CARD |
| Clock rule | R-MERCHANT-REFUND-SLA (desk/merchant policy): Merchant's own refund promise |
| Due | 16 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹1,24,999 |
| Autonomy | never, approval band NEVER |
| Key evidence | refund status FAILED at PSP; promise date passed |
| Why | Refund failed: re-trigger it. Above Rs 1 lakh: hand to finance. |

Your notes: 

---
