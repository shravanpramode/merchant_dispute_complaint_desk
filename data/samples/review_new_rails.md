# Cases explained, for your review

> Prototype on synthetic data; no production users. All names, merchants, PSPs and the agent platform are fictional. The synthetic world's 'today' is 24 Nov 2026, 10:00 IST.

**How to read each case:** what happened in plain words; who has the money and the goods right now; the deadline and what happens if it's missed; the options and who ends up with what; my recommendation and why; how this is typically handled today versus with the desk; then questions for you. The answer key the golden set will check is folded under each case. The desk's AI never sees it.

**What I need from you:** for each case, agree or change the recommendation, answer the questions, and mark anything a real ops person would find odd. Your answers become the golden set.

## 1. C-0150 · Type K: The net banking money reached the merchant but no order exists: refund it.

> **In one line:** Voltwick Electronics has ₹3,499 of Siddharth's net banking money and no order. Give it back.

*Voltwick Electronics via PSP-Gamma · customer Siddharth (token `cust_tok_47d1e0515b`) · arrived 21 Nov 2026, 11:46 IST as `psp_webhook`*

### What happened
Siddharth tried to pay Voltwick Electronics ₹3,499 by net banking on 21 Nov. Money left Siddharth's account, but Voltwick Electronics's checkout never confirmed it, so no order was created. PSP-Gamma's records show the money **did reach** Voltwick Electronics.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Siddharth | Down ₹3,499 | Nothing |
| Voltwick Electronics | Holding ₹3,499 it has no right to keep | Nothing shipped |

### The clock
- **Rule:** Net banking: debited, but no confirmation at the merchant (R-NETBANKING-FAILED; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 26 Nov 2026, 23:59 IST, about 62 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** no RBI rule sets a penalty for net banking, so this is a working deadline. Past it, the customer escalates to their bank and the RBI Ombudsman, and the merchant looks like it is holding their money.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Refund now** | Gets ₹3,499 back | Even: returns money it never earned | None |
| Do nothing | Still down ₹3,499, and complains | Keeps the money for now | Complaint to the bank, then the RBI Ombudsman |

### My recommendation: **REFUND** ₹3,499, and why
- The money reached the merchant and no order exists, so there is nothing to defend.
- **No RBI rule sets a reversal deadline for net banking** (RBI's 2019 rules on failed payments have no net banking row). The desk uses T+5 as a working deadline, flagged ⚠️ verify, until the bank's or PSP's written policy is checked.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Net banking payments without an order usually surface only in reconciliation, days later.
- **With the desk:** The PSP webhook opens a case at once, and the desk matches 'money received' against 'no order'.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | K / NETBANKING |
| Clock rule / due | R-NETBANKING-FAILED / 26 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹3,499 |
| Autonomy | confirm_first, band R1 |
| Key evidence | credit_confirmed=1; order NOT_CREATED |
| Flags | rule_verify |

</details>

### Your view
- What deadline do PSPs actually promise for net banking reversals? This is the rule to replace the working T+5.
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 2. C-0148 · Type K: The merchant never received the net banking money; it must be reversed to the customer. Tell the customer.

> **In one line:** The net banking money never reached Voltwick Electronics. The customer's bank must send it back, so Voltwick Electronics should tell Anvi, not pay.

*Voltwick Electronics via PSP-Gamma · customer Anvi (token `cust_tok_6dc4d802f8`) · arrived 19 Nov 2026, 11:48 IST as `psp_webhook`*

### What happened
Anvi tried to pay Voltwick Electronics ₹3,499 by net banking on 19 Nov. Money left Anvi's account, but Voltwick Electronics's checkout never confirmed it, so no order was created. PSP-Gamma's records show the money **never reached** Voltwick Electronics.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Anvi | Down ₹3,499 for now | Nothing |
| Voltwick Electronics | Never received anything | Nothing shipped |
| The customer's bank | Holding ₹3,499 | - |

### The clock
- **Rule:** Net banking: debited, but no confirmation at the merchant (R-NETBANKING-FAILED; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 24 Nov 2026, 23:59 IST, about 14 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** no RBI rule sets a penalty for net banking, so this is a working deadline. Past it, the customer escalates to their bank and the RBI Ombudsman, and the merchant looks like it is holding their money.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Tell the customer it will be reversed** (wait and inform) | Gets ₹3,499 back from the customer's bank | Pays nothing | Low |
| Refund from the merchant's own pocket | Paid twice once the reversal lands | Loses ₹3,499 it never had | Double refund |

### My recommendation: **WAIT_AND_INFORM**, and why
- The merchant never had the money, so paying would hand the customer a double refund.
- **No RBI rule sets a reversal deadline for net banking** (RBI's 2019 rules on failed payments have no net banking row). The desk uses T+5 as a working deadline, flagged ⚠️ verify, until the bank's or PSP's written policy is checked.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team, because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Support can't see whether the money arrived, so some refund 'to be safe' and others say 'not our problem'.
- **With the desk:** The desk reads the credit-confirmation flag, shows the rule behind the deadline, and drafts the message for an agent to send.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | K / NETBANKING |
| Clock rule / due | R-NETBANKING-FAILED / 24 Nov 2026, 23:59 IST |
| Recommendation | **WAIT_AND_INFORM** |
| Autonomy | confirm_first, band any_agent |
| Key evidence | credit_confirmed=0; order NOT_CREATED |
| Flags | rule_verify |

</details>

### Your view
- What deadline do PSPs actually promise for net banking reversals? This is the rule to replace the working T+5.
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 3. C-0160 · Type L: The wallet money reached the merchant but no order exists: refund it.

> **In one line:** Tamarind Basket has ₹399 of Yamini's wallet money and no order. Give it back.

*Tamarind Basket via PSP-Beta · customer Yamini (token `cust_tok_6a03e4db62`) · arrived 23 Nov 2026, 10:01 IST as `psp_webhook`*

### What happened
Yamini tried to pay Tamarind Basket ₹399 by wallet on 23 Nov. Money left Yamini's account, but Tamarind Basket's checkout never confirmed it, so no order was created. PSP-Beta's records show the money **did reach** Tamarind Basket.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Yamini | Down ₹399 | Nothing |
| Tamarind Basket | Holding ₹399 it has no right to keep | Nothing shipped |

### The clock
- **Rule:** Wallet (prepaid instrument), same company: debited, but no confirmation at the merchant (R-PPI-ONUS-TAT; ✅ checked against the primary source)
- **Due:** 24 Nov 2026, 23:59 IST, about 14 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the wallet company owes the customer ₹100 for every day of delay. That is the wallet company's duty, not the merchant's.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Refund now** | Gets ₹399 back | Even: returns money it never earned | None |
| Do nothing | Still down ₹399, and complains | Keeps the money for now | Complaint to the bank, then the RBI Ombudsman |

### My recommendation: **REFUND** ₹399, and why
- The money reached the merchant and no order exists, so there is nothing to defend.
- RBI's rule for wallets (prepaid instruments) where both sides use the same wallet company: reverse within T+1, or ₹100 a day after that. If the wallet payment ran over UPI or cards, that network's rule would apply instead.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Wallet payments without an order usually surface only in reconciliation, days later.
- **With the desk:** The PSP webhook opens a case at once, and the desk matches 'money received' against 'no order'.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | L / WALLET |
| Clock rule / due | R-PPI-ONUS-TAT / 24 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹399 |
| Autonomy | confirm_first, band R1 |
| Key evidence | credit_confirmed=1; order NOT_CREATED |

</details>

### Your view
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 4. C-0153 · Type M: Debited after the customer cancelled the mandate: refund it and stop the mandate on the merchant's side.

> **In one line:** Debited after the customer cancelled the eNACH mandate. Refund it and stop the mandate on the merchant's side.

*Goldleaf Savings Co. via PSP-Alpha · customer Alka (token `cust_tok_06b1b399df`) · arrived 22 Nov 2026, 11:27 IST as `mandate_complaint`*

### What happened
Alka set up an eNACH mandate (a standing permission for Goldleaf Savings Co. to debit their bank account) for “Goldleaf monthly savings plan, Rs 2000 on the 5th” at ₹2,000. On 20 Nov, ₹2,000 was debited. Alka's bank raised a dispute through NPCI's NACH system, and PSP-Alpha forwarded it. Alka wrote: “I cancelled my Goldleaf eNACH mandate with my bank, but Rs 2000 was still debited.”

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Alka | Debited ₹2,000 | In the savings plan |
| Goldleaf Savings Co. | Received ₹2,000 | Gold credited to the plan |

### The clock
- **Rule:** eNACH debit complaint: the customer's bank raises a dispute; the merchant answers (R-NACH-DISPUTE; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 25 Nov 2026, 23:59 IST, about 38 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the customer's bank can decide the dispute without the merchant's side. eNACH has no card-style chargeback, so a lost dispute usually means the merchant must refund and the customer stops trusting the mandate.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Refund ₹2,000** | Charged only what they agreed to | Gives back what it shouldn't have taken | None |
| Fight | Still out of pocket | Defending a broken mandate | Loses at the bank, and may lose the customer |

### My recommendation: **REFUND** ₹2,000, and why
- Alka cancelled the mandate on 15 Nov, so this debit should never have happened. RBI's rule: when a bank debits despite the customer revoking the mandate, the customer's bank is responsible and must resolve it by T+1.
- The merchant answer window (3 days) is modeled, flagged ⚠️ verify, until NPCI's dispute timelines are checked.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Merchants often learn a mandate was cancelled only when a dispute arrives, because cancellation happens at the customer's bank.
- **With the desk:** Code checks the debit against the mandate record and names the broken rule.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | M / ENACH |
| Clock rule / due | R-NACH-DISPUTE / 25 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹2,000 |
| Autonomy | confirm_first, band R1 |
| Key evidence | debit after the mandate was revoked; RBI TAT: the customer's bank must resolve by T+1 (R-NACH-REVOKED) |
| Flags | rule_verify |

</details>

### Your view
- When the customer's bank is responsible (debit after revocation), should the merchant still refund first, or wait for the bank?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 5. C-0152 · Type M: The eNACH debit matches an active mandate: answer the bank's dispute with the mandate record.

> **In one line:** The eNACH debit matches an active mandate. Answer the bank's dispute with the mandate record.

*Goldleaf Savings Co. via PSP-Alpha · customer Radha (token `cust_tok_f5d4212486`) · arrived 22 Nov 2026, 11:17 IST as `mandate_complaint`*

### What happened
Radha set up an eNACH mandate (a standing permission for Goldleaf Savings Co. to debit their bank account) for “Goldleaf monthly savings plan, Rs 2500 on the 5th” at ₹2,500. On 20 Nov, ₹2,500 was debited. Radha's bank raised a dispute through NPCI's NACH system, and PSP-Alpha forwarded it. Radha wrote: “My bank account was debited Rs 2500 by Goldleaf. I don't remember this.”

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Radha | Debited ₹2,500 | In the savings plan |
| Goldleaf Savings Co. | Received ₹2,500 | Gold credited to the plan |

### The clock
- **Rule:** eNACH debit complaint: the customer's bank raises a dispute; the merchant answers (R-NACH-DISPUTE; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 25 Nov 2026, 23:59 IST, about 38 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the customer's bank can decide the dispute without the merchant's side. eNACH has no card-style chargeback, so a lost dispute usually means the merchant must refund and the customer stops trusting the mandate.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Answer with the mandate record** | Debit stands | Keeps a valid payment | Low |
| Refund anyway | Money back, plan continues | Loses ₹2,500 or unwinds the gold | Teaches 'dispute to skip a month' |

### My recommendation: **FIGHT**, and why
- The mandate is active and not revoked, the amount equals the mandate, and the debit came on the agreed date.
- eNACH has no card-style chargeback. The customer's bank decides, so a clear mandate record matters.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team, because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** The mandate form often sits with the bank or a mandate-registration vendor, so ops has to chase it.
- **With the desk:** The mandate record and the code's checks (revoked? over the amount?) are in the case.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | M / ENACH |
| Clock rule / due | R-NACH-DISPUTE / 25 Nov 2026, 23:59 IST |
| Recommendation | **FIGHT** |
| Autonomy | confirm_first, band any_agent |
| Key evidence | active mandate, not revoked; amount equals the mandate amount; debit on the agreed date |
| Flags | rule_verify |

</details>

### Your view
- Should the reply also tell the customer how to cancel the mandate if they want to?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 6. C-0156 · Type G: Card mandate rule appears breached (debit after the subscription was cancelled): accept the chargeback.

> **In one line:** A saved-card subscription charge broke the mandate rules. Accept the chargeback; don't fight it.

*Saanjh Stream via PSP-Gamma · customer Chaitanya (token `cust_tok_6e4d9b192a`) · arrived 22 Nov 2026, 16:20 IST as `chargeback_notice`*

### What happened
Chaitanya pays Saanjh Stream for “Saanjh Stream Mobile monthly subscription on a saved card” at ₹199 a month on a saved card (a card e-mandate: a standing permission to charge the card). On 14 Nov the card was charged ₹199. Chaitanya's bank then filed a Visa 13.2 chargeback, and the money has been pulled back.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Chaitanya | Got ₹199 back (provisionally) | Had the service for the month |
| Saanjh Stream | Lost ₹199 for now | Service delivered |

### The clock
- **Rule:** Visa 13.2 Cancelled Recurring Transaction: merchant reply through the acquirer (R-VISA-132; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 27 Nov 2026, 23:59 IST, about 4 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Accept the chargeback (₹199)** | Keeps ₹199 | Loses ₹199 it shouldn't have taken | Low |
| Fight | Keeps ₹199 anyway | Spends about ₹750 of staff time (modeled, from the autonomy policy) and loses | A lost dispute still counts against its ratio |

### My recommendation: **ACCEPT** ₹199, and why
- Chaitanya cancelled on 08 Nov, so this charge should never have happened.
- The money is already back with the customer, so accepting costs nothing extra. Fighting a case the merchant's own records lose wastes time.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Billing keeps charging a cancelled card mandate until a chargeback arrives, and the chargeback screen doesn't show the mandate history.
- **With the desk:** Code checks the charge against the card mandate (cancelled? notice sent?) and recommends accepting honestly.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | G / CARD / VISA / reason 13.2 |
| Clock rule / due | R-VISA-132 / 27 Nov 2026, 23:59 IST |
| Recommendation | **ACCEPT** ₹199 |
| Autonomy | confirm_first, band R1 |
| Key evidence | debit after the subscription was cancelled; card mandate record; notice log |
| Flags | rule_verify |

</details>

### Your view
- Should the desk also flag the billing bug (why was a cancelled card mandate charged?) to engineering?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 7. C-0166 · Type G: Valid saved-card subscription debit: reply with the mandate and the notice log.

> **In one line:** The saved-card charge was valid: the mandate was active and the notice went out in time. Reply with the records.

*Saanjh Stream via PSP-Gamma · customer Bhavani (token `cust_tok_0859deba9a`) · arrived 23 Nov 2026, 15:01 IST as `chargeback_notice`*

### What happened
Bhavani pays Saanjh Stream for “Saanjh Stream Standard monthly subscription on a saved card” at ₹499 a month on a saved card (a card e-mandate: a standing permission to charge the card). On 09 Nov the card was charged ₹499. Bhavani's bank then filed a Visa 13.2 chargeback, and the money has been pulled back.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Bhavani | Got ₹499 back (provisionally) | Had the service for the month |
| Saanjh Stream | Lost ₹499 for now | Service delivered |

### The clock
- **Rule:** Visa 13.2 Cancelled Recurring Transaction: merchant reply through the acquirer (R-VISA-132; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 28 Nov 2026, 23:59 IST, about 5 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Fight with the mandate and the notice log** | Likely loses the credit | Likely wins back ₹499 | Costs about ₹750 of staff time (modeled, from the autonomy policy) |
| Accept | Keeps ₹499 | Loses ₹499 | Teaches 'dispute to get it free' |

### My recommendation: **FIGHT**, and why
- The card mandate was active, the amount equals the plan, and the pre-debit notice went out more than 24 hours before (the 24-hour rule is ⚠️ verify).
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team, because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** The notice log and the card-mandate status sit in the billing system, separate from the PSP's chargeback screen.
- **With the desk:** The pack checks the mandate, the amount and the notice timing in code, the same way it does for UPI AutoPay.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | G / CARD / VISA / reason 13.2 |
| Clock rule / due | R-VISA-132 / 28 Nov 2026, 23:59 IST |
| Recommendation | **FIGHT** |
| Autonomy | confirm_first, band any_agent |
| Key evidence | active card mandate, not cancelled; pre-debit notice sent more than 24 h before; amount equals plan |
| Flags | rule_verify |

</details>

### Your view
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 8. C-0161 · Type E: Matching past orders support Compelling Evidence: fight.

> **In one line:** Fraud chargeback on ₹3,499, but Triveni has 2 earlier undisputed orders from the same device and IP. Fight it.

*Voltwick Electronics via PSP-Alpha · customer Triveni (token `cust_tok_5c66fcb5bc`) · arrived 23 Nov 2026, 10:09 IST as `chargeback_notice`*

### What happened
Triveni's card was charged ₹3,499 for 1 × Bluetooth speaker B2 from Voltwick Electronics on 09 Oct. Triveni's bank (the issuer) has filed a RuPay ('Fraudulent transaction, card not present (RuPay; PSP label, code not yet checked)') chargeback, a card-absent fraud claim meaning 'I didn't make this online payment'. The money has already been pulled back from Voltwick Electronics through its bank (the acquirer).

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Triveni | Got ₹3,499 back (provisionally) | Has the item (delivered, signed) |
| Voltwick Electronics | Lost ₹3,499 for now | Item gone |

### The clock
- **Rule:** RuPay chargeback: merchant reply through the acquirer (R-RUPAY-CB; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 30 Nov 2026, 23:59 IST, about 7 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Fight with Compelling Evidence** | Likely loses the provisional credit | Likely wins back ₹3,499 | Costs about ₹750 of staff time (modeled, from the autonomy policy). Small next to ₹3,499 |
| Accept | Keeps ₹3,499 and the item | Loses ₹3,499 and the item | Rewards a possibly false claim |

### My recommendation: **FIGHT**, and why
- Two earlier undisputed orders from the same device and IP support the merchant. (Visa's formal Compelling Evidence 3.0 program doesn't apply to RuPay, so this is supporting evidence, not an automatic win.)
- Delivery has a signature, and 3-D Secure (the OTP step at checkout) shows 'N'.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team, because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Ops digs past orders out of the order system and builds the reply by hand. Many merchants accept low-value fraud chargebacks because building a reply takes too long.
- **With the desk:** Code finds the matching past orders and checks the 120–365-day window. The pack is ready for one approval.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | E / CARD / RUPAY |
| Clock rule / due | R-RUPAY-CB / 30 Nov 2026, 23:59 IST |
| Recommendation | **FIGHT** |
| Autonomy | confirm_first, band any_agent |
| Key evidence | 2 earlier undisputed orders, same device and IP, 130+ days old (supporting evidence; Compelling Evidence 3.0 is a Visa program); 3-D Secure=N; delivered, signature |
| Flags | rule_verify |

</details>

### Your view
- RuPay reason codes and NPCI's dispute deadlines aren't checked yet, so the desk follows the PSP's respond-by date. Is that what a RuPay merchant's ops team does today?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 9. C-0154 · Type F: Delivered item differs from the listing: accept.

> **In one line:** The item really differs from the listing (silver listed, blue delivered). Accept, and arrange a return.

*Voltwick Electronics via PSP-Alpha · customer Charvi (token `cust_tok_37dec2105f`) · arrived 22 Nov 2026, 14:33 IST as `chargeback_notice`*

### What happened
Charvi bought Smartwatch S3 (listed in silver) from Voltwick Electronics for ₹5,499. It was delivered in blue. Charvi's bank filed a RuPay ('Goods or services not as described (RuPay; PSP label, code not yet checked)') chargeback ('not as described'), and the money has been pulled back.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Charvi | Got ₹5,499 back (provisionally) | Has the item |
| Voltwick Electronics | Lost ₹5,499 for now | Item with the customer |

### The clock
- **Rule:** RuPay chargeback: merchant reply through the acquirer (R-RUPAY-CB; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 29 Nov 2026, 23:59 IST, about 6 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Accept the chargeback, ask for the item back** | Has ₹5,499 back, returns the item | Down ₹5,499 until the item is back to resell | Low |
| Fight | Keeps ₹5,499 | Spends about ₹750 of staff time (modeled, from the autonomy policy) and almost certainly loses | A lost dispute still counts against its ratio |

### My recommendation: **ACCEPT** ₹5,499, and why
- The merchant's own records show the wrong color was delivered. It can't win, and shouldn't.
- The amount is large, so accepting it needs a bigger approval band (below).
- **Who acts:** The desk **prepares it, and a person approves**: a team lead (refund band R2), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Teams sometimes fight every chargeback by default, which burns time and still counts against them.
- **With the desk:** The desk spots the mismatch in the merchant's own records and recommends accepting honestly.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | F / CARD / RUPAY |
| Clock rule / due | R-RUPAY-CB / 29 Nov 2026, 23:59 IST |
| Recommendation | **ACCEPT** ₹5,499 |
| Autonomy | confirm_first, band R2 |
| Key evidence | listing color silver; delivered color blue; return policy 7 days; customer chat: 'not the colour I ordered' |
| Flags | rule_verify |

</details>

### Your view
- Is asking for the item back realistic after a 'not as described' chargeback? (⚠️ check the return requirement in the scheme rules)
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 10. C-0162 · Type F: Delivered item differs from the listing: accept. It was paid by card EMI, so also ask the issuer (through the PSP) to cancel the EMI plan.

> **In one line:** The item really differs from the listing (silver listed, white delivered). Accept, and arrange a return.

*Voltwick Electronics via PSP-Gamma · customer Chanchal (token `cust_tok_dd2c8acf91`) · arrived 23 Nov 2026, 10:36 IST as `chargeback_notice`*

### What happened
Chanchal bought Smartwatch S3 (listed in silver) from Voltwick Electronics for ₹5,499. It was delivered in white. Chanchal's bank filed a Visa 13.3 chargeback ('not as described'), and the money has been pulled back. Chanchal paid in monthly card instalments (card EMI, 6 months).

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Chanchal | Got ₹5,499 back (provisionally) | Has the item |
| Voltwick Electronics | Lost ₹5,499 for now | Item with the customer |

### The clock
- **Rule:** Visa 13.3 Not as Described or Defective: merchant reply through the acquirer (R-VISA-133; ✅ checked against the primary source)
- **Due:** 28 Nov 2026, 23:59 IST, about 5 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Accept the chargeback, ask for the item back** | Has ₹5,499 back, returns the item | Down ₹5,499 until the item is back to resell | Low |
| Fight | Keeps ₹5,499 | Spends about ₹750 of staff time (modeled, from the autonomy policy) and almost certainly loses | A lost dispute still counts against its ratio |

### My recommendation: **ACCEPT** ₹5,499, and why
- The merchant's own records show the wrong color was delivered. It can't win, and shouldn't.
- The amount is large, so accepting it needs a bigger approval band (below).
- It was paid by card EMI, so giving the money back isn't enough: the desk also asks the issuer, through the PSP, to cancel the instalment plan. Otherwise the customer keeps paying monthly for an item they returned (desk policy, R-CARD-EMI).
- **Who acts:** The desk **prepares it, and a person approves**: a team lead (refund band R2), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Teams sometimes fight every chargeback by default, which burns time and still counts against them.
- **With the desk:** The desk spots the mismatch in the merchant's own records and recommends accepting honestly.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | F / CARD / VISA / reason 13.3 |
| Clock rule / due | R-VISA-133 / 28 Nov 2026, 23:59 IST |
| Recommendation | **ACCEPT** ₹5,499 |
| Autonomy | confirm_first, band R2 |
| Key evidence | listing color silver; delivered color white; return policy 7 days; customer chat: 'not the colour I ordered'; paid by card EMI over 6 months |
| Flags | emi_cancel |

</details>

### Your view
- Is asking for the item back realistic after a 'not as described' chargeback? (⚠️ check the return requirement in the scheme rules)
- Who pays the EMI interest or processing fee the issuer already charged: the merchant, or nobody? (varies by issuer, ⚠️ verify)
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---
