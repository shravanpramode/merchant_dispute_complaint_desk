# Other card rules: RuPay, PSP respond-by dates, card-not-present failed payments, pre-dispute alerts, dispute-ratio programs, Amex

_Generated from data/rules.csv by desk/retrieval/corpus.py. Do not edit by hand._

## Chargeflow blog (vendor)

### R-VISA-VAMP: Visa dispute monitoring (VAMP) ratio ⚠ verify

[R-VISA-VAMP] Visa dispute monitoring (VAMP) ratio. Rule: 1.5% from 1 Apr 2026 (Asia Pacific, Canada, EU, US) In plain words: Visa watches merchants whose dispute ratio is too high; the reported threshold is 1.5%. Source: Chargeflow blog (vendor). Citation: Chargeflow, AI agent chargeback liability (secondary source) Notes: Check Visa's own program documents.

### R-MC-ECM: Mastercard Excessive Chargeback Merchant ⚠ verify

[R-MC-ECM] Mastercard Excessive Chargeback Merchant. Rule: 1.5% to 2.99% In plain words: Mastercard flags merchants whose chargeback ratio is in this band. Source: Chargeflow blog (vendor). Citation: Chargeflow (secondary source) Notes: Check Mastercard's program documents.

### R-AMEX-APP: Amex Agent Purchase Protection ⚠ verify

[R-AMEX-APP] Amex Agent Purchase Protection. Rule: Launched 14 Apr 2026 (cardholders) In plain words: Amex reportedly protects cardholders for some purchases made by AI agents. Source: Chargeflow blog (vendor). Citation: Chargeflow (secondary source)

## Adyen dispute timeframes (PSP documentation)

### R-PSP-NOTICE: The PSP's respond-by date is earlier than the network limit

[R-PSP-NOTICE] The PSP's respond-by date is earlier than the network limit. Rule: Example: one large PSP gives merchants 9 or 18 days for Visa disputes and 40 for Mastercard In plain words: The merchant's bank needs time to review evidence, so the payment provider gives the merchant a shorter deadline than the card network gives the bank. Payment types: CARD. Source: Adyen dispute timeframes (PSP documentation). Citation: Adyen docs, Dispute timeframes Notes: Reported by a PSP; the fictional PSPs here use their own modeled SLAs.

## NPCI RuPay Settlement Process

### R-RUPAY-CB: RuPay chargeback: merchant reply through the acquirer ⚠ verify

[R-RUPAY-CB] RuPay chargeback: merchant reply through the acquirer. Rule: Merchant deadline = respond-by date on the PSP notice. NPCI's own dispute timelines are set by operating circulars and are not yet checked, so there is no network outer-limit check In plain words: RuPay is India's own card network, run by NPCI. Its chargebacks go through NPCI's clearing system with their own reason codes. The merchant replies by its provider's date. Payment types: CARD. Source: NPCI RuPay Settlement Process. Citation: NPCI RuPay Settlement Process: dispute TATs are subject to change through operating circulars (current circular not yet checked) Notes: Get the current RuPay dispute TATs and reason-code list from NPCI.

## Card-network pre-dispute programs (Visa Rapid Dispute Resolution; Ethoca-style alerts), vendor descriptions

### R-PREDISPUTE-ALERT: Pre-dispute alert from the card issuer: refund or reply before it becomes a chargeback ⚠ verify

[R-PREDISPUTE-ALERT] Pre-dispute alert from the card issuer: refund or reply before it becomes a chargeback. Rule: Desk working window: answer within 1 day of the alert. Alert programs give merchants a short window (vendor pages describe roughly 24 to 72 hours); the exact window depends on the program and is not yet checked In plain words: Before filing a chargeback, some card banks warn the merchant first. A refund in that window stops the chargeback, so it never counts toward the merchant's dispute ratio. The desk gives itself one day until the real program windows are checked. Payment types: CARD. Source: Card-network pre-dispute programs (Visa Rapid Dispute Resolution; Ethoca-style alerts), vendor descriptions. Citation: Program windows not checked against network documents; 1-day window is a desk working assumption Notes: Check Visa RDR and Mastercard/Ethoca program terms for the response window.

## Card-network dispute monitoring programs (vendor descriptions)

### R-DISPUTE-RATIO: Card dispute ratio: every chargeback counts, win or lose; pre-dispute refunds do not ⚠ verify

[R-DISPUTE-RATIO] Card dispute ratio: every chargeback counts, win or lose; pre-dispute refunds do not. Rule: Network monitoring programs watch the ratio of disputes to transactions; a refund made in response to a pre-dispute alert is not a chargeback In plain words: Card networks watch how many of a merchant's payments turn into chargebacks. Too many, and the merchant pays fines or loses card acceptance. Refunding at the alert stage keeps the case out of that count. Payment types: CARD. Source: Card-network dispute monitoring programs (vendor descriptions). Citation: Thresholds in the rules seed are from vendor pages and still to verify
