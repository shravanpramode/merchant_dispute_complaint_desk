# RBI rules: failed-payment deadlines (TAT), e-mandates and customer liability

_Generated from data/rules.csv by desk/retrieval/corpus.py. Do not edit by hand._

## RBI circular on turnaround time (TAT) for failed transactions

### R-UPI-P2M-TAT: UPI payment to a merchant: debited, but no confirmation at the merchant

[R-UPI-P2M-TAT] UPI payment to a merchant: debited, but no confirmation at the merchant. Rule: Auto-reversal within T+5 (T = transaction day, a calendar date); Rs 100 per day after that, owed by the bank In plain words: If a customer's UPI payment to a shop left their account but the shop never got confirmation, the banks must reverse it within five calendar days after the payment day. After that the bank pays the customer Rs 100 for each extra day. Payment types: UPI. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, DPSS.CO.PD No.629/02.01.014/2019-20, 20 Sep 2019, Annex, UPI row 'payment to merchant'

### R-UPI-P2P-TAT: UPI person-to-person: debited, but beneficiary not credited

[R-UPI-P2P-TAT] UPI person-to-person: debited, but beneficiary not credited. Rule: Auto-reversal by the beneficiary bank by T+1; Rs 100 per day after that In plain words: If money left the payer's account for a person-to-person UPI transfer but never reached the receiver, the receiver's bank must send it back by the next calendar day, or pay Rs 100 a day after that. Payment types: UPI. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, UPI row 'account debited but beneficiary not credited'

### R-IMPS-TAT: IMPS: debited, not credited

[R-IMPS-TAT] IMPS: debited, not credited. Rule: Reversal by T+1; Rs 100 per day after In plain words: An IMPS transfer that left the account but did not arrive must be reversed by the next calendar day. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, IMPS row

### R-C2C-TAT: Card-to-card transfer: not credited

[R-C2C-TAT] Card-to-card transfer: not credited. Rule: Reversal by T+1; Rs 100 per day after In plain words: A card-to-card transfer that did not reach the receiver must be reversed by the next calendar day. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, card-to-card row

### R-ATM-TAT: ATM: account debited, no cash

[R-ATM-TAT] ATM: account debited, no cash. Rule: Reversal within T+5; Rs 100 per day after In plain words: If an ATM debits the account but gives no cash, the bank must reverse it within five calendar days. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, ATM row

### R-PPI-ONUS-TAT: Wallet (prepaid instrument), same company: debited, but no confirmation at the merchant

[R-PPI-ONUS-TAT] Wallet (prepaid instrument), same company: debited, but no confirmation at the merchant. Rule: Reversal in the payer's wallet within T+1; Rs 100 per day after that In plain words: If a wallet payment left the customer's wallet but the merchant never confirmed it, and both sides use the same wallet company, the money must go back by the next calendar day, or Rs 100 a day is owed after that. Payment types: WALLET. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, PPI row 8(b) 'On-Us transaction' (read 3 Dec 2026)

### R-PPI-OFFUS: Wallet payment that rides on UPI, cards or IMPS

[R-PPI-OFFUS] Wallet payment that rides on UPI, cards or IMPS. Rule: The TAT and compensation rule of that underlying system applies In plain words: When a wallet payment travels over UPI or a card network, that network's deadline applies instead of the wallet rule. Payment types: WALLET. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, PPI row 8(a) 'Off-Us transaction' (read 3 Dec 2026)

### R-NACH-REVOKED: NACH: account debited despite the customer revoking the mandate

[R-NACH-REVOKED] NACH: account debited despite the customer revoking the mandate. Rule: The customer's bank is responsible for such a debit; resolution within T+1 In plain words: If a bank-account auto-debit happens after the customer cancelled the mandate with their bank, the customer's bank must fix it by the next calendar day. Payment types: ENACH. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, NACH row 7(b) (read 3 Dec 2026)

### R-CNP-TAT: Card-not-present (online card): debited, but no confirmation at the merchant

[R-CNP-TAT] Card-not-present (online card): debited, but no confirmation at the merchant. Rule: Auto-reversal within T+5; Rs 100 per day after In plain words: If an online card payment left the account but the merchant never confirmed it, the bank must reverse it within five calendar days. Payment types: CARD. Source: RBI circular on turnaround time (TAT) for failed transactions. Citation: RBI/2019-20/67, 20 Sep 2019, Annex, card row 2(c) (read 3 Dec 2026)

## RBI e-mandate framework 2026, as reported by Business Today

### R-EMANDATE: E-mandates (UPI AutoPay and saved-card subscriptions): limits and pre-debit notice ⚠ verify

[R-EMANDATE] E-mandates (UPI AutoPay and saved-card subscriptions): limits and pre-debit notice. Rule: No extra authentication up to Rs 15,000 per debit (Rs 1 lakh for insurance, mutual funds, card bills); notice at least 24 hours before each debit In plain words: For AutoPay, the customer must get a notice at least a day before each debit. Debits up to Rs 15,000 need no extra PIN. Payment types: UPI_AUTOPAY, CARD. Source: RBI e-mandate framework 2026, as reported by Business Today. Citation: RBI e-mandate framework (reported, Apr 2026) Notes: Verify the primary RBI text.

## RBI circular on limiting customer liability, 6 Jul 2017

### R-RBI-LIABILITY: RBI: limits on customer liability for unauthorized electronic transactions

[R-RBI-LIABILITY] RBI: limits on customer liability for unauthorized electronic transactions. Rule: Zero liability if reported within 3 working days; for 4 to 7 working days, the lower of the transaction value or Rs 5,000 / 10,000 / 25,000 by account type; bank shadow-credits within 10 working days and resolves within 90 days In plain words: If a customer reports an unauthorized payment quickly, their bank, not the customer, usually carries the loss. This is the bank's process; the desk only routes fraud claims. Source: RBI circular on limiting customer liability, 6 Jul 2017. Citation: RBI/2017-18/15, DBR.No.Leg.BC.78/09.07.005/2017-18, 6 Jul 2017, Tables 1 and 2, paras 9-10 Notes: Counts working days; shown for information, no desk clock.
