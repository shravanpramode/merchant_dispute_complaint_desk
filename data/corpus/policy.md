# Desk and merchant policy: fraud routing, refund promises, card EMI cancellation, net banking working deadline

_Generated from data/rules.csv by desk/retrieval/corpus.py. Do not edit by hand._

## Desk policy (this project)

### R-FRAUD-LANE: Unauthorized or fraud claim: route to the risk team, do not judge it

[R-FRAUD-LANE] Unauthorized or fraud claim: route to the risk team, do not judge it. Rule: Route to the merchant's risk team within 1 calendar day of receipt; the desk never decides a fraud claim In plain words: When a customer says 'I never made this payment', the desk hands the case to the risk team within a day and refuses to decide it. Fraud decisions need people and the bank's own process. Payment types: UPI, CARD, UPI_AUTOPAY, UPI_RESERVE_PAY. Source: Desk policy (this project). Citation: policy/autonomy.yaml, never-list item adjudicate_fraud_claim Notes: Internal policy, not regulation. Card fraud chargebacks with a notice follow the notice date instead.

### R-CARD-EMI: Card EMI: refunds and accepted chargebacks must also cancel the EMI plan

[R-CARD-EMI] Card EMI: refunds and accepted chargebacks must also cancel the EMI plan. Rule: When money goes back on a purchase paid by card EMI, the merchant asks the issuer (through the PSP) to cancel the EMI plan; interest and fees follow the issuer's terms In plain words: If the customer paid in monthly instalments on their card, giving the money back is not enough: the instalment plan must be cancelled too, or the customer keeps paying. Payment types: CARD. Source: Desk policy (this project). Citation: Desk policy; issuer EMI-cancellation terms vary (verify per issuer)

## Merchant policy (fictional merchants in this project)

### R-MERCHANT-REFUND-SLA: Merchant's own refund promise

[R-MERCHANT-REFUND-SLA] Merchant's own refund promise. Rule: Refund must land within the merchant's promised days (per merchant setting); escalate if missed In plain words: When the merchant has promised a refund by a date, the desk tracks that promise like a deadline. It is the merchant's own commitment, not a regulation. Payment types: UPI, CARD, UPI_AUTOPAY, UPI_RESERVE_PAY. Source: Merchant policy (fictional merchants in this project). Citation: merchants.refund_sla_days (modeled merchant setting)

## Desk working assumption (RBI's TAT annex has no net banking row)

### R-NETBANKING-FAILED: Net banking: debited, but no confirmation at the merchant ⚠ verify

[R-NETBANKING-FAILED] Net banking: debited, but no confirmation at the merchant. Rule: No RBI TAT row covers net banking. Working deadline: T+5, the same as RBI's card-not-present and UPI-to-merchant rows, until the bank's or PSP's written policy is checked In plain words: If a net banking payment left the customer's account but the merchant never confirmed it, no RBI rule sets a reversal deadline. The desk uses five days after the payment day as a working deadline until the bank's or payment provider's own policy is checked. Payment types: NETBANKING. Source: Desk working assumption (RBI's TAT annex has no net banking row). Citation: RBI/2019-20/67 Annex, read 3 Dec 2026: rows cover ATM, cards, IMPS, UPI, AePS, APBS, NACH and PPIs; none for internet banking Notes: Replace with the PSP's or bank's written reversal policy once checked.
