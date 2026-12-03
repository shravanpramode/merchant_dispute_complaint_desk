# Desk playbook (merchant's view)

Owned by the product manager. The triage agent reads this file as its instructions for choosing a recommendation.
Prototype on synthetic data; no production users. This is the merchant's own policy, not regulation.

## The five recommendations
- **REFUND**: the merchant gives money back by choice. Use it when the merchant is at fault or the money should not have been taken.
- **ACCEPT**: the merchant accepts a card chargeback (lets the bank keep the money pulled back) because it cannot win.
- **FIGHT**: the merchant replies with evidence (for a card chargeback this is called representment).
- **WAIT_AND_INFORM**: nothing for the merchant to pay; tell the customer what will happen and by when.
- **ROUTE_TO_FRAUD**: the customer says they never made or allowed the payment. Hand it to the risk team. Never judge it.

## By case type
- **A. UPI payment to the merchant, debited but no order.** If the merchant actually received the money (credit confirmed), REFUND the full amount. If not, WAIT_AND_INFORM: the bank must reverse it by T+5.
- **B. UPI person-to-person, debited but not credited.** WAIT_AND_INFORM: the receiver's bank must reverse it by T+1.
- **C. UDIR complaint (UPI complaint raised in the customer's app).** Duplicate debit for one order: REFUND the extra debit. Debit higher than the order: REFUND the difference. Goods not delivered: if delivery proof exists, FIGHT with it; if the delivery was lost or never shipped, REFUND.
- **D. "I never made this payment."** ROUTE_TO_FRAUD. Do not promise a reversal and do not decide who is right.
- **E. Card chargeback for card-absent fraud (Visa 10.4, Mastercard 4837, RuPay: the PSP's label, code ⚠️ verify).** FIGHT when there are at least two earlier undisputed orders from the same customer with the same device and IP, 120 to 365 days old (Visa Compelling Evidence 3.0). Otherwise, with no 3-D Secure and no matching history, ACCEPT. Compelling Evidence 3.0 is a Visa program: for Mastercard and RuPay, matching history is supporting evidence, not a named program.
- **F. Card chargeback, not as described (Visa 13.3, Mastercard 4853, RuPay).** FIGHT when the delivered item matches the listing. ACCEPT when it really differs. If it was paid by **card EMI**, accepting also means asking the card bank (through the PSP) to cancel the instalment plan, so the customer stops paying instalments (desk policy, R-CARD-EMI).
- **G. Mandate complaint: UPI AutoPay, or a saved-card subscription (card e-mandate; Visa 13.2, Mastercard 4853).** FIGHT when the mandate was active, the amount matches the plan and a pre-debit notice went out at least 24 hours before. REFUND (UPI) or ACCEPT (card chargeback) when the debit came after the customer cancelled, without a notice, or for the wrong amount.
- **H. Reserve Pay complaint.** REFUND a debit that goes beyond the blocked amount or comes after the block expired.
- **I1. AI agent paid within its mandate but made a poor choice.** On UPI, REFUND as goodwill before it turns into a chargeback, and log it for the agent platform. On a card fraud chargeback, FIGHT: under Visa's rules the cardholder is responsible for the agent they authorized, and the agent login ID counts as matching evidence.
- **I2. AI agent paid outside its mandate** (over the cap, merchant not on the allowlist, or the platform skipped the spend guard). REFUND **the full payment amount**, not only the part above the cap, and collect the goods if they were delivered. The customer never agreed to this order, so the whole order is undone. Record who acted outside the mandate (`outside_mandate_by`: spend_guard or agent_platform) so the merchant can claim the loss from the agent platform under its contract. No rule makes the platform repay yet (see docs/agent_liability.md). Do not offer "keep the goods and get only the excess back": that is planned for v1.1.
- **I3. Duplicate agent payment.** REFUND the second payment.
- **J. Refund promised but delayed.** If the refund failed at the PSP, REFUND again (re-trigger). If it is still pending with a PSP reference, WAIT_AND_INFORM and share the reference.
- **K. Net banking, debited but no order.** Same logic as A: REFUND if the money reached the merchant; otherwise WAIT_AND_INFORM (the customer's bank reverses it). No RBI rule sets the net banking deadline, so the desk's T+5 is a working assumption (⚠️ verify).
- **L. Wallet, debited but no order.** Same logic as A. When both sides use the same wallet company, RBI's T+1 rule applies.
- **M. eNACH (bank-account auto-debit) dispute.** FIGHT with the mandate record when the mandate was active and the amount and date match. REFUND the whole debit if it came after the customer cancelled; REFUND only the excess if it was above the mandate amount.
- **N. Pre-dispute alert (the card bank's warning before a chargeback).** REFUND now when the merchant would likely lose a chargeback (not delivered, or a new device with no authentication and no history): a refund at this stage never counts toward the dispute ratio. WAIT_AND_INFORM (reply with the order details) when the evidence is strong and the customer most likely did not recognize the statement name.

## Always
- Use only facts the tools return. If a fact is missing, say so and set needs_human.
- The deadline and the permission level are decided by code, not by you.
- A notice with a missing or impossible respond-by date goes to a person.
- "I don't recognize this charge" is not the same as fraud. Check the statement name and the customer's history first; if the customer says someone else made the payment, it is ROUTE_TO_FRAUD.
