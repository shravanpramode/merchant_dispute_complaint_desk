# Visa rules: reason codes 10.4, 13.2, 13.3, day counting, AI-agent payments and Compelling Evidence

_Generated from data/rules.csv by desk/retrieval/corpus.py. Do not edit by hand._

## Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026

### R-VISA-104: Visa 10.4 Other Fraud, card-absent: merchant reply through the acquirer

[R-VISA-104] Visa 10.4 Other Fraud, card-absent: merchant reply through the acquirer. Rule: Merchant deadline = respond-by date on the PSP notice. Network outer limit: acquirer's pre-arbitration attempt within 30 calendar days of the dispute processing date (no separate dispute-response step for fraud). Issuer had 120 days from processing to file. In plain words: For a Visa card-not-present fraud chargeback, the merchant must reply by the date its payment provider gives. Visa itself allows the merchant's bank 30 days, so the provider's date is always earlier. Reason codes: 10.4. Payment types: CARD. Source: Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026. Citation: Visa Rules 24 Oct 2026: section 11.3.2, Table 11-2 (ID# 0030212); section 11.8.5.4, Table 11-30 (ID# 0030255)

### R-VISA-133: Visa 13.3 Not as Described or Defective: merchant reply through the acquirer

[R-VISA-133] Visa 13.3 Not as Described or Defective: merchant reply through the acquirer. Rule: Merchant deadline = respond-by date on the PSP notice. Network outer limit: acquirer's dispute response within 30 calendar days of the dispute processing date. Issuer filing: 120 days from processing or receipt (max 540), after a 15-day wait following the return. In plain words: For a Visa 'not as described' chargeback, the merchant replies with evidence by the provider's date. Visa gives the merchant's bank 30 days. Reason codes: 13.3. Payment types: CARD. Source: Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026. Citation: Visa Rules 24 Oct 2026: section 11.3.3, Table 11-3 (ID# 0030213); section 11.11.4.4, Table 11-107 (ID# 0030328)

### R-VISA-AGENT: Visa: cardholder responsible for an agentic payment provider's actions; Visa may disqualify a provider

[R-VISA-AGENT] Visa: cardholder responsible for an agentic payment provider's actions; Visa may disqualify a provider. Rule: 4.1.23.10: cardholder is responsible for an agentic payment provider's actions as if the cardholder initiated the transaction. 4.1.23.11: Visa may disqualify a provider. No separate dispute condition for agent payments in chapter 11. In plain words: Under Visa's rules, what a customer's AI agent does counts as if the customer did it. Disputes about agent payments use the normal dispute conditions. Payment types: CARD. Source: Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026. Citation: Visa Rules 24 Oct 2026, 4.1.23.10 (ID# 0031176), 4.1.23.11 (ID# 0031177)

### R-VISA-CE-AGENT: Visa Compelling Evidence for 10.4 can include the login ID used at an agentic payment provider

[R-VISA-CE-AGENT] Visa Compelling Evidence for 10.4 can include the login ID used at an agentic payment provider. Rule: Matching data from past undisputed transactions may include the customer's account or login ID, including login IDs for an agentic payment provider (clear text, recognizable to the cardholder) In plain words: To beat a card-not-present fraud claim, a merchant can show earlier undisputed orders from the same customer that match on device or IP plus another detail, which can now be the login ID used at an AI-agent platform. Reason codes: 10.4. Payment types: CARD. Source: Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026. Citation: Visa Rules 24 Oct 2026, section 11.8.5, Dispute Condition 10.4 invalid-dispute and pre-arbitration requirements (Compelling Evidence)

### R-VISA-DAYCOUNT: How Visa counts dispute days

[R-VISA-DAYCOUNT] How Visa counts dispute days. Rule: The processing date of the earlier event is not counted as one day In plain words: When Visa says '30 days from the dispute', day one is the day after the dispute was processed. Source: Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026. Citation: Visa Rules 24 Oct 2026, section 11.3.1 (ID# 0030211)

### R-VISA-132: Visa 13.2 Cancelled Recurring Transaction: merchant reply through the acquirer ⚠ verify

[R-VISA-132] Visa 13.2 Cancelled Recurring Transaction: merchant reply through the acquirer. Rule: Merchant deadline = respond-by date on the PSP notice. Network outer limit assumed 30 calendar days from processing, as for other consumer disputes (not yet checked for 13.2) In plain words: When a customer says a saved-card subscription charged them after they cancelled, their bank files Visa 13.2. The merchant replies by its provider's date. Reason codes: 13.2. Payment types: CARD. Source: Visa Core Rules and Visa Product and Service Rules, 24 Oct 2026. Citation: Visa Rules 24 Oct 2026, Dispute Condition 13.2 (section and table not yet checked) Notes: Confirm the 13.2 dispute-response limit in chapter 11.
