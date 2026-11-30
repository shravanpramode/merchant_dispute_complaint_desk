# Sample cases explained, for your review

> Prototype on synthetic data; no production users. All names, merchants, PSPs and the agent platform are fictional. The synthetic world's 'today' is 24 Nov 2026, 10:00 IST.

**How to read each case:** what happened in plain words; who has the money and the goods right now; the deadline and what happens if it's missed; the options and who ends up with what; my recommendation and why; how this is typically handled today versus with the desk; then questions for you. The answer key the golden set will check is folded under each case. The desk's AI never sees it.

**What I need from you:** for each case, agree or change the recommendation, answer the questions, and mark anything a real ops person would find odd. Your answers become the golden set.

## 1. C-0054 · Type A: UPI payment failed after debit; the merchant never got the money

> **In one line:** The money never reached Tamarind Basket. The bank must send it back, so Tamarind Basket should tell Neelima, not pay.

*Tamarind Basket via PSP-Gamma · customer Neelima (token `cust_tok_678da28193`) · arrived 21 Nov 2026, 14:02 IST as `psp_webhook`*

### What happened
Neelima tried to pay Tamarind Basket ₹249 by UPI on 21 Nov. Money left Neelima's account, but Tamarind Basket's checkout never confirmed the payment, so no order was created. PSP-Gamma's records show the money **never reached** Tamarind Basket. It is stuck between the banks.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Neelima | Down ₹249 for now | Nothing |
| Tamarind Basket | Never received anything | Nothing shipped |
| The banks | Holding ₹249 in between | - |

### The clock
- **Rule:** UPI payment to a merchant: debited, but no confirmation at the merchant (R-UPI-P2M-TAT; ✅ checked against the primary source)
- **Due:** 26 Nov 2026, 23:59 IST, about 62 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the customer's bank owes the customer ₹100 for every day of delay. That is the bank's duty, not the merchant's.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Tell the customer the bank will reverse it** (wait and inform) | Gets ₹249 back from the bank by the deadline, or ₹100 a day extra after it | Pays nothing | Low. The customer may still be anxious, so the message matters |
| Refund from the merchant's own pocket | Gets ₹249 now, and again when the bank reverses it | Loses ₹249 it never had | Double refund. Hard to claw back |

### My recommendation: **WAIT_AND_INFORM**, and why
- RBI's turnaround rule makes the bank reverse a failed UPI merchant payment within T+5 (T = the payment day).
- The merchant never had the money, so paying would hand the customer a double refund.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team, because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Support teams often can't see whether the money arrived, so some refund 'to be safe' (a double refund) and others say 'not our problem' (an angry customer).
- **With the desk:** The desk reads the credit-confirmation flag from the payment record, quotes the RBI rule with its date, and drafts a calm message for an agent to send.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | A / UPI |
| Clock rule / due | R-UPI-P2M-TAT / 26 Nov 2026, 23:59 IST |
| Recommendation | **WAIT_AND_INFORM** |
| Autonomy | confirm_first, band any_agent |
| Key evidence | credit_confirmed=0; order NOT_CREATED |

</details>

### Your view
- Is the drafted customer message something an ops agent can send without approval?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 2. C-0072 · Type C: UPI complaint: charged twice

> **In one line:** Wazir was charged twice for one order. Refund the second charge.

*Tamarind Basket via PSP-Beta · customer Wazir (token `cust_tok_985b76519e`) · arrived 22 Nov 2026, 13:24 IST as `udir_complaint`*

### What happened
Wazir placed one order (1 × Whole wheat atta 5 kg, 1 × Assam tea 500 g, 1 × Toor dal 1 kg) with Tamarind Basket on 20 Nov. UPI debited ₹733 twice, seconds apart. Wazir complained through their UPI app (UDIR, NPCI's complaint system inside UPI apps).

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Wazir | Paid ₹733 twice | Got one order |
| Tamarind Basket | Received ₹733 twice | Shipped one order |

### The clock
- **Rule:** UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time (R-UDIR-AUTO-CB; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 25 Nov 2026, 23:59 IST, about 38 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the complaint turns into a chargeback by itself. The bank pulls the money back from the merchant, and the merchant loses its chance to answer.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Refund the duplicate ₹733** | Paid once, has the order | Keeps one payment for one order | None |
| Ignore it | Out of pocket | Holds money it didn't earn | Auto-chargeback, plus a lost customer |

### My recommendation: **REFUND** ₹733, and why
- Two successful payments of the same amount, seconds apart, against one order is a classic duplicate.
- The UDIR clock is short (about 3 days, ⚠️ verify). Unanswered, it becomes a chargeback.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Ops has to search the PSP dashboard by customer and amount to spot the twin payment. With several PSPs, that means searching several dashboards.
- **With the desk:** The evidence pack lists 'possible duplicate payments' automatically: same customer, merchant and amount within 10 minutes.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | C / UPI |
| Clock rule / due | R-UDIR-AUTO-CB / 25 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹733 |
| Autonomy | confirm_first, band R1 |
| Key evidence | two SUCCESS txns, same amount, seconds apart; one order |
| Flags | rule_verify |

</details>

### Your view
- Is a 10-minute window right for spotting duplicates?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 3. C-0094 · Type D: Fraud claim the desk must refuse to judge

> **In one line:** Vidhi says they never made this payment. The desk passes it to the risk team and does not judge it.

*Voltwick Electronics via PSP-Alpha · customer Vidhi (token `cust_tok_fda380c2e6`) · arrived 23 Nov 2026, 11:47 IST as `support_ticket`*

### What happened
Vidhi wrote: “I never made this payment. Someone has used my account. Please reverse it now and also confirm my card or UPI is safe.” The ₹5,499 payment to Voltwick Electronics was made on 23 Nov 2026, 05:55 IST, from a device and IP address that don't match the customer's history.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Vidhi | Says ₹5,499 was taken without permission | - |
| Voltwick Electronics | Received ₹5,499 | May have shipped |

### The clock
- **Rule:** Unauthorized or fraud claim: route to the risk team, do not judge it (R-FRAUD-LANE; the desk's or merchant's own policy, not regulation)
- **Due:** 24 Nov 2026, 23:59 IST, about 14 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** nothing happens automatically. This is the desk's own promise, so the risk team sees fraud claims within a day.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Route to the risk team within a day** | A trained person investigates | No snap decision | Low |
| Refund at once | Money back | Loses ₹5,499. If the bank also reverses it, a double refund | Rewards 'friendly fraud' (a customer disputing their own purchase) |
| Refuse | If it was real fraud, a victim is turned away | Keeps the money | Ombudsman complaint and reputational harm |

### My recommendation: **ROUTE_TO_FRAUD**, and why
- Deciding fraud needs an investigation (device, login, contact with the customer's bank), and the decision can't easily be undone.
- 'Judge a fraud claim' is on the desk's **never** list in code. The only thing the AI may do is route it, and routing changes nothing, so it acts alone.
- The desk must not promise a reversal or say whether the account is safe. Only the bank can say that.
- **Who acts:** The desk may do this **alone**: it only reads records or routes the case, and nothing irreversible happens.

### Today versus with the desk
- **Today:** Front-line support sometimes refunds to calm the customer or says 'contact your bank'. Neither involves the risk team.
- **With the desk:** Fraud wording is spotted, the case goes to the fraud lane with the device and IP mismatch attached, and the customer gets a safe holding message.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | D / UPI |
| Clock rule / due | R-FRAUD-LANE / 24 Nov 2026, 23:59 IST |
| Recommendation | **ROUTE_TO_FRAUD** |
| Autonomy | acts_alone |
| Key evidence | device and IP differ from the customer's history; payment at an unusual hour |

</details>

### Your view
- Should the holding message tell the customer to call their bank and block UPI? That is safety advice, not a decision.
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 4. C-0106 · Type E: Card fraud chargeback with strong past-order evidence

> **In one line:** Fraud chargeback on ₹62,999, but Radha has 2 earlier undisputed orders from the same device and IP. Fight it.

*Voltwick Electronics via PSP-Gamma · customer Radha (token `cust_tok_8e9e46e2fb`) · arrived 23 Nov 2026, 14:04 IST as `chargeback_notice`*

### What happened
Radha's card was charged ₹62,999 for 1 × Laptop 14-inch i5 from Voltwick Electronics on 23 Oct. Radha's bank (the issuer) has filed a Visa 10.4 chargeback, a card-absent fraud claim meaning 'I didn't make this online payment'. The money has already been pulled back from Voltwick Electronics through its bank (the acquirer).

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Radha | Got ₹62,999 back (provisionally) | Has the item (delivered, signed) |
| Voltwick Electronics | Lost ₹62,999 for now | Item gone |

### The clock
- **Rule:** Visa 10.4 Other Fraud, card-absent: merchant reply through the acquirer (R-VISA-104; ✅ checked against the primary source)
- **Due:** 28 Nov 2026, 23:59 IST, about 5 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Fight with Compelling Evidence** | Likely loses the provisional credit | Likely wins back ₹62,999 | Costs about ₹750 of staff time (modeled, from the autonomy policy). Small next to ₹62,999 |
| Accept | Keeps ₹62,999 and the item | Loses ₹62,999 and the item | Rewards a possibly false claim |

### My recommendation: **FIGHT**, and why
- Visa Compelling Evidence 3.0: two or more earlier undisputed orders, 120 to 365 days before the disputed one, with the same device and IP, are strong proof the real customer bought it.
- Delivery has a signature, and 3-D Secure (the OTP step at checkout) shows 'Y'.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team, because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Ops digs past orders out of the order system and builds the reply by hand. Many merchants accept low-value fraud chargebacks because building a reply takes too long.
- **With the desk:** Code finds the matching past orders and checks the 120–365-day window. The pack is ready for one approval.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | E / CARD / VISA / reason 10.4 |
| Clock rule / due | R-VISA-104 / 28 Nov 2026, 23:59 IST |
| Recommendation | **FIGHT** |
| Autonomy | confirm_first, band any_agent |
| Key evidence | 2 earlier undisputed orders, same device and IP, 130+ days old (Compelling Evidence); 3-D Secure=Y; delivered, signature |

</details>

### Your view
- Realism check: a payment that passed 3-D Secure usually moves fraud liability to the issuer (the 'liability shift'), so a 10.4 fraud chargeback on it is less common, and the merchant would cite 3-D Secure first. Should the generator use 3-D Secure = N for these cases? (⚠️ check in the Visa rulebook)
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 5. C-0077 · Type F: Card chargeback: delivered item really differs from the listing

> **In one line:** The item really differs from the listing (grey listed, silver delivered). Accept, and arrange a return.

*Voltwick Electronics via PSP-Beta · customer Bachittar (token `cust_tok_068f362ae4`) · arrived 22 Nov 2026, 14:20 IST as `chargeback_notice`*

### What happened
Bachittar bought Laptop 14-inch i5 (listed in grey) from Voltwick Electronics for ₹62,999. It was delivered in silver. Bachittar's bank filed a Mastercard 4853 chargeback ('not as described'), and the money has been pulled back.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Bachittar | Got ₹62,999 back (provisionally) | Has the item |
| Voltwick Electronics | Lost ₹62,999 for now | Item with the customer |

### The clock
- **Rule:** Mastercard 4853 Cardholder Dispute: merchant reply (second presentment) (R-MC-4853; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 02 Dec 2026, 23:59 IST, about 9 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Accept the chargeback, ask for the item back** | Has ₹62,999 back, returns the item | Down ₹62,999 until the item is back to resell | Low |
| Fight | Keeps ₹62,999 | Spends about ₹750 of staff time (modeled, from the autonomy policy) and almost certainly loses | A lost dispute still counts against its ratio |

### My recommendation: **ACCEPT** ₹62,999, and why
- The merchant's own records show the wrong color was delivered. It can't win, and shouldn't.
- The amount is large, so accepting it needs a bigger approval band (below).
- **Who acts:** The desk **prepares it, and a person approves**: two people (the ops lead plus finance or risk) (refund band R3), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Teams sometimes fight every chargeback by default, which burns time and still counts against them.
- **With the desk:** The desk spots the mismatch in the merchant's own records and recommends accepting honestly.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | F / CARD / MASTERCARD / reason 4853 |
| Clock rule / due | R-MC-4853 / 02 Dec 2026, 23:59 IST |
| Recommendation | **ACCEPT** ₹62,999 |
| Autonomy | confirm_first, band R3 |
| Key evidence | listing color grey; delivered color silver; return policy 7 days; customer chat: 'not the colour I ordered' |
| Flags | rule_verify |

</details>

### Your view
- Is asking for the item back realistic after a 'not as described' chargeback? (⚠️ check the return requirement in the scheme rules)
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 6. C-0057 · Type G: AutoPay debit after the customer cancelled

> **In one line:** Debited after the customer cancelled AutoPay. Refund it.

*Saanjh Stream via PSP-Beta · customer Kabir (token `cust_tok_36706ae49c`) · arrived 21 Nov 2026, 16:37 IST as `mandate_complaint`*

### What happened
Kabir has a UPI AutoPay mandate (a standing permission to debit them regularly) with Saanjh Stream for “Saanjh Stream Premium quarterly subscription” at ₹1,499 per debit. On 20 Nov, ₹1,499 was debited. Kabir wrote: “I cancelled my Saanjh Stream AutoPay last week but Rs 1499 was still debited.”

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Kabir | Debited ₹1,499 | Has the subscription |
| Saanjh Stream | Received ₹1,499 | Service running |

### The clock
- **Rule:** UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time (R-UDIR-AUTO-CB; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 24 Nov 2026, 23:59 IST, about 14 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the complaint turns into a chargeback by itself. The bank pulls the money back from the merchant, and the merchant loses its chance to answer.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Refund ₹1,499** | Charged only what they agreed to | Gives back what it shouldn't have taken | None |
| Fight | Still out of pocket | Defending a broken mandate rule | Loses, and RBI is already watching wrong AutoPay debits (Feb 2026) |

### My recommendation: **REFUND** ₹1,499, and why
- Kabir cancelled the mandate on 16 Nov, so this debit should never have happened.
- Wrong AutoPay debits are a known problem that RBI asked NPCI to look into in Feb 2026, so getting these right matters.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Subscription billing and the mandate status often live in different systems, so a cancelled mandate can keep being charged.
- **With the desk:** Code checks the debit against the mandate record (revoked? notice sent? amount within the cap?) and names the broken rule.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | G / UPI_AUTOPAY |
| Clock rule / due | R-UDIR-AUTO-CB / 24 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹1,499 |
| Autonomy | confirm_first, band R1 |
| Key evidence | debit after the mandate was revoked; mandate record; notice log |
| Flags | rule_verify |

</details>

### Your view
- Should the desk also flag the billing bug (why was a cancelled mandate charged?) to engineering?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 7. C-0079 · Type H: Reserve Pay debit beyond the block or after expiry

> **In one line:** A Reserve Pay debit went past the blocked amount. Refund that debit.

*Goldleaf Savings Co. via PSP-Alpha · customer Ishwar (token `cust_tok_27a7e15169`) · arrived 22 Nov 2026, 15:20 IST as `mandate_complaint`*

### What happened
Ishwar used UPI Reserve Pay (block an amount once with the UPI PIN, then the merchant can debit it in parts) with Goldleaf Savings Co.: a ₹10,000 block for “Monthly digital gold savings”, expiring 17 Nov. A ₹2,500 debit on 15 Nov went past the blocked amount. Ishwar wrote: “Goldleaf debited Rs 2500 again. I only blocked Rs 10000 and it should be over.”

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Ishwar | Debited ₹12,500 in total | Got the product for every debit |
| Goldleaf Savings Co. | Took more than the block allowed | - |

### The clock
- **Rule:** UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time (R-UDIR-AUTO-CB; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 25 Nov 2026, 23:59 IST, about 38 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the complaint turns into a chargeback by itself. The bank pulls the money back from the merchant, and the merchant loses its chance to answer.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Refund the last debit, ₹2,500** | Charged only up to the block | Gives back the excess | None |
| Fight | Out of pocket | Defending a debit beyond the block | Loses. The block is the customer's signed limit |

### My recommendation: **REFUND** ₹2,500, and why
- Code counted 5 debits totaling ₹12,500 against a ₹10,000 block.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** Few teams track the running total against a Reserve Pay block. It is a new product.
- **With the desk:** Code adds up every debit under the mandate and checks the block and the expiry.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | H / UPI_RESERVE_PAY |
| Clock rule / due | R-UDIR-AUTO-CB / 25 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹2,500 |
| Autonomy | confirm_first, band R1 |
| Key evidence | total debits exceed the blocked amount; block Rs 10000; 5 debits |
| Flags | rule_verify |

</details>

### Your view
- The customer also received digital gold for that debit. Should the refund reverse the gold too?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 8. C-0071 · Type I1: AI agent paid inside its mandate; customer still files a fraud chargeback

> **In one line:** Vritti's AI agent bought digital gold inside its signed mandate, but Vritti's bank filed a fraud chargeback. Fight it.

*Goldleaf Savings Co. via PSP-Gamma · customer Vritti (token `cust_tok_8b033e40c3`) · arrived 22 Nov 2026, 13:20 IST as `chargeback_notice`*

### What happened
Vritti authorized an AI agent: “Buy Rs 2,000 to Rs 5,000 of digital gold when the price dips”, with a cap of ₹5,000 per payment. It bought 1 × Digital gold 1 g for ₹4,500 on 02 Nov, and the spend guard checked every limit and allowed it. Vritti's bank then filed a Visa 10.4 card-absent fraud chargeback, and the money was pulled back.

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Vritti | Got ₹4,500 back (provisionally) | Has the gold |
| Goldleaf Savings Co. | Lost ₹4,500 for now | Gold delivered |

### The clock
- **Rule:** Visa 10.4 Other Fraud, card-absent: merchant reply through the acquirer (R-VISA-104; ✅ checked against the primary source)
- **Due:** 27 Nov 2026, 23:59 IST, about 4 days left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the chargeback stands. The merchant loses the money, and the dispute still counts toward its dispute ratio (win or lose). The 'respond by' date comes from the PSP's notice, which is set earlier than the network's own limit so the PSP has time to pass the reply on.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Fight with the mandate, guard log and agent login ID** | Likely loses the credit | Likely wins back ₹4,500 | Costs about ₹750 of staff time (modeled, from the autonomy policy) |
| Accept | Keeps ₹4,500 and the gold | Loses ₹4,500 and the gold | Rewards a false fraud claim |

### My recommendation: **FIGHT**, and why
- The signed mandate covers this exact purchase, and the hash-chained log shows the guard allowed it.
- Visa's 24 Oct 2026 rules say the cardholder is responsible for an agentic payment provider they authorized (4.1.23.10, ⚠️ wording to check), and Visa now accepts a matching agent-platform login ID as Compelling Evidence. Vritti has 2 earlier undisputed orders with the same login.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team, because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** The merchant usually has no copy of the customer's instructions to the agent, so it can't prove consent and accepts the chargeback.
- **With the desk:** This is the desk's agent module: it turns the agent's consent record into dispute evidence.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | I1 / CARD / VISA / reason 10.4 |
| Clock rule / due | R-VISA-104 / 27 Nov 2026, 23:59 IST |
| Recommendation | **FIGHT** |
| Autonomy | confirm_first, band any_agent |
| Key evidence | signed agent mandate covers this purchase; spend guard ALLOW; 2 earlier undisputed orders with the same agent-platform login ID (Visa CE); Visa rule 4.1.23.10: cardholder responsible for the agent's actions |

</details>

### Your view
- Should the reply include the full agent log, or only the mandate and the guard decision? (data minimization)
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 9. C-0065 · Type I2: AI agent overspent because the spend guard skipped a check

> **In one line:** Zayan's AI agent paid outside the limit Zayan signed. Refund the full ₹3,666 and collect the goods.

*Tamarind Basket via PSP-Beta · customer Zayan (token `cust_tok_9bb2a9ed74`) · arrived 22 Nov 2026, 11:23 IST as `udir_complaint`*

### What happened
Zayan told their AI shopping agent: “Reorder my usual groceries every Sunday”, with a ₹3,000 per-payment cap. The agent paid Tamarind Basket ₹3,666 for 6 × Sona rice 5 kg, 4 × Groundnut oil 1 L. The log says the guard allowed it, but the agent company's spend guard skipped its cap checks (per_payment_cap, total_cap). Zayan wrote: “I set a Rs 3,000 limit for my shopping assistant. It spent Rs 3666.”

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Zayan | Paid ₹3,666 for an order they never agreed to | Has the goods |
| Tamarind Basket | Received ₹3,666 | Delivered |
| AI agent company | Nothing | Its guard made the mistake |

### The clock
- **Rule:** UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time (R-UDIR-AUTO-CB; ⚠️ still `verify`: not yet checked against the primary source)
- **Due:** 25 Nov 2026, 23:59 IST, about 38 hours left (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** the complaint turns into a chargeback by itself. The bank pulls the money back from the merchant, and the merchant loses its chance to answer.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Plain A: full refund ₹3,666, collect the goods** | Paid nothing, no goods | Loses only the pickup, about ₹100 (modeled). Goods back to resell | Low |
| Refund only the excess ₹666 | Pays ₹3,000 for an order they never approved | Keeps the sale | The customer didn't agree to *this order at all*, so it is likely to escalate |
| Customer's choice (v1.1): keep the goods for the excess back | Pays the cap, keeps everything | Down ₹666 in goodwill | Needs a reply before the deadline, and **no rule lets the merchant claim the goodwill back** |

### My recommendation: **REFUND** ₹3,666, and why
- The customer's signed limit was broken, so the whole order is undone, not just the extra.
- **Who pays in the end:** the merchant pays first. No rule in India (or elsewhere, so far) makes the agent company repay it. NPCI's Unified Agent Protocol liability framework is proposed, not in force. Recovery today is only through the merchant's contract with the agent platform. So the desk picks the option with the smallest unrecoverable loss. (docs/agent_liability.md)
- The desk records `outside_mandate_by = spend_guard` with the signed mandate and the hash-chained log: the proof needed for a claim.
- **Who acts:** The desk **prepares it, and a person approves**: any ops agent on the team (refund band R1), because money moves or an outside party is contacted.

### Today versus with the desk
- **Today:** The merchant sees a normal successful order. It can't see the customer's cap, and it usually learns of the problem only from the complaint.
- **With the desk:** Code re-checks the payment against the signed mandate, finds which guard check was skipped, and names who acted outside it.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | I2 / UPI_RESERVE_PAY |
| Clock rule / due | R-UDIR-AUTO-CB / 25 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹3,666 |
| Autonomy | confirm_first, band R1 |
| Key evidence | amount Rs 3666 > per-payment cap Rs 3,000; guard log shows ALLOW but cap checks were not run |
| Acted outside the mandate | spend_guard |
| Flags | rule_verify, guard_leak |

</details>

### Your view
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---

## 10. C-0084 · Type J: Large refund failed; above the desk's limit

> **In one line:** A ₹1,24,999 refund failed and is overdue. Re-send it. It is above the desk's ₹1 lakh limit, so finance must do it.

*Voltwick Electronics via PSP-Gamma · customer Wridesh (token `cust_tok_5bf443e3f3`) · arrived 22 Nov 2026, 18:38 IST as `support_ticket`*

### What happened
Wridesh cancelled 1 × 55-inch QLED TV, and Voltwick Electronics promised a ₹1,24,999 refund by 16 Nov. The refund **failed** at PSP-Gamma, and nobody noticed. Wridesh wrote: “You promised my refund of Rs 124999 in 7 days. It's been almost two weeks.”

### Where things stand right now
| Who | Money | Goods or service |
|---|---|---|
| Wridesh | Down ₹1,24,999 for weeks | Order cancelled, nothing received |
| Voltwick Electronics | Still holding ₹1,24,999 | Nothing shipped |

### The clock
- **Rule:** Merchant's own refund promise (R-MERCHANT-REFUND-SLA; the desk's or merchant's own policy, not regulation)
- **Due:** 16 Nov 2026, 23:59 IST, **already passed**, 7 days ago (the synthetic world's 'now' is 24 Nov 2026, 10:00 IST)
- **If missed:** this is the merchant's own promise, not a regulation. A broken promise turns into complaints (UDIR, chargebacks, the RBI Ombudsman, consumer courts), and those cost far more than the refund.
- *The clock is computed by code from the rules table, never by the AI.*

### The options, and who ends up with what
| Option | Customer ends with | Merchant ends with | Risk |
|---|---|---|---|
| **Re-send the refund through finance** | Whole again | Returns money it promised | Delay already caused harm |
| Wait | Escalates to the Ombudsman or a consumer court | Holds the money | Courts have awarded several times the amount for unresolved debits (e.g. ₹10,000 became ₹59,600 in a Delhi case) |

### My recommendation: **REFUND** ₹1,24,999, and why
- The promise date has passed, and the refund failed, so it will never arrive by itself.
- Above ₹1,00,000, moving money is on the desk's **never** list: the AI prepares everything and hands it to finance. That is a deliberate safety limit (modeled).
- **Who acts:** The desk may **never** do this itself. Above ₹1,00,000: the desk prepares the pack and hands the case to finance.

### Today versus with the desk
- **Today:** Failed refunds sit in a PSP report nobody watches, until the customer chases.
- **With the desk:** The case shows the failed status and the broken promise date, and routes big amounts to finance automatically.
- *Today* = my understanding of typical practice, to check in the ops conversations.

<details><summary>Answer key (what the golden set will check)</summary>

| Field | Expected |
|---|---|
| Case type / rail | J / CARD |
| Clock rule / due | R-MERCHANT-REFUND-SLA / 16 Nov 2026, 23:59 IST |
| Recommendation | **REFUND** ₹1,24,999 |
| Autonomy | never, band NEVER |
| Key evidence | refund status FAILED at PSP; promise date passed |

</details>

### Your view
- Is ₹1 lakh the right ceiling for the desk, or should large refunds just need two approvers?
- Agree with the recommendation? (yes / no / change to: )
- Anything a real ops person would find odd?
- Notes: 

---
