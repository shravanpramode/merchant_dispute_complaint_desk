# NPCI and UPI: UDIR complaints, UPI chargebacks, Reserve Pay, UPI Circle and eNACH

_Generated from data/rules.csv by desk/retrieval/corpus.py. Do not edit by hand._

## Razorpay explainer on NPCI's UDIR (2024)

### R-UDIR-AUTO-CB: UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time ⚠ verify

[R-UDIR-AUTO-CB] UDIR complaint against a merchant: becomes a chargeback automatically if not answered in time. Rule: Unanswered complaint converts to a chargeback; T+1 for person-to-person, about 3 days cited for payments to merchants In plain words: UDIR is NPCI's system for raising UPI complaints inside UPI apps. If the merchant's side does not answer a complaint in time, it turns into a chargeback automatically. The exact number of days still needs checking against NPCI's own documents. Payment types: UPI, UPI_AUTOPAY, UPI_RESERVE_PAY. Source: Razorpay explainer on NPCI's UDIR (2024). Citation: Razorpay blog, 'All you need to know about NPCI-led UDIR' (secondary source) Notes: Verify against an NPCI primary circular before clearing the flag.

## Angel One news report

### R-UPI-CB-TCC: NPCI auto-accepts or rejects UPI chargebacks using TCC and RET ⚠ verify

[R-UPI-CB-TCC] NPCI auto-accepts or rejects UPI chargebacks using TCC and RET. Rule: From 15 Feb 2025 In plain words: TCC and RET are UPI messages confirming whether money was credited or returned. NPCI reportedly uses them to accept or reject chargebacks automatically. Source: Angel One news report. Citation: Angel One market update (secondary source) Notes: Verify against the NPCI circular.

### R-UPI-RGNB: Remitter bank good-faith negative chargeback ⚠ verify

[R-UPI-RGNB] Remitter bank good-faith negative chargeback. Rule: From 15 Jul 2025 In plain words: The payer's bank can reportedly raise a chargeback in good faith to speed up genuine refunds. Source: Angel One news report. Citation: Angel One news (secondary source) Notes: Verify against the NPCI circular.

## Pine Labs Reserve Pay documentation

### R-RESERVE-PAY: UPI Reserve Pay (Single Block Multiple Debit) ⚠ verify

[R-RESERVE-PAY] UPI Reserve Pay (Single Block Multiple Debit). Rule: Block once with a PIN; the merchant debits several times within the blocked amount and before expiry; up to Rs 10,000 (reported) In plain words: With Reserve Pay, a customer blocks an amount once; the merchant can take several debits from it, but never more than the block and never after it expires. Payment types: UPI_RESERVE_PAY. Source: Pine Labs Reserve Pay documentation. Citation: Pine Labs docs (PSP documentation) Notes: Verify the NPCI limit.

## NPCI press release, Global Fintech Fest 2024

### R-UPI-CIRCLE: UPI Circle full delegation

[R-UPI-CIRCLE] UPI Circle full delegation. Rule: Rs 5,000 per payment, Rs 15,000 a month In plain words: A UPI user can let a trusted person pay on their behalf up to Rs 5,000 per payment and Rs 15,000 a month. Source: NPCI press release, Global Fintech Fest 2024. Citation: NPCI press release, GFF 2024

## NPCI NACH FAQs (debit)

### R-NACH-DISPUTE: eNACH debit complaint: the customer's bank raises a dispute; the merchant answers ⚠ verify

[R-NACH-DISPUTE] eNACH debit complaint: the customer's bank raises a dispute; the merchant answers. Rule: The customer goes to the merchant, then to their bank, which raises a dispute in NPCI's NACH Dispute Management System. Merchant answer window modeled at 3 days from receipt until NPCI's DMS timelines are checked In plain words: eNACH has no card-style chargeback. The customer's bank raises a dispute in NPCI's system and the merchant has to answer. The desk uses a three-day working window until NPCI's own timelines are checked. Payment types: ENACH. Source: NPCI NACH FAQs (debit). Citation: NPCI NACH debit FAQs: disputes raised by the customer's bank through the Dispute Management System; no merchant timeline published there Notes: Check NPCI NACH Procedural Guidelines for DMS timelines.
