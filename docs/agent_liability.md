# Who pays when an AI agent makes a payment mistake? (as of 30 Nov 2026)

> Research note for the desk's playbook. Not legal advice. Prototype on synthetic data; no production users.
> Labels: **in force** (a rule that applies today), **proposed** (announced or drafted, not in force), **reported** (from secondary sources; not yet checked against the primary text, so it keeps a ⚠️).

## The short answer

**Yes, for the question the merchant cares about, there is still no rule.** Rules do exist for parts of the problem, mainly the customer-versus-bank side. But no regulator or card network has written a rule that makes the AI agent's company repay the merchant when its agent goes outside the customer's limits. Today the merchant pays first. Whether it gets the money back depends only on **its contract** with the agent platform or the payment provider (PSP).

## What already exists (and why it doesn't help the merchant recover)

| Rule or programme | Status | What it says, in plain words | Does it make the agent company repay the merchant? |
|---|---|---|---|
| **India, IT Act 2000, section 11** (attribution of electronic records) | In force | A message sent by a system programmed by or for a person counts as that person's message. Lawyers use it, by analogy, to say a customer is bound by what their agent sends | No. It points at the *customer*, not the agent company. No Indian court has yet applied it to an AI agent (reported) |
| **India, Indian Contract Act section 237** (agent acting beyond authority) | In force | A principal can be bound by an agent's unauthorized act when the principal's conduct made it look authorized. Applied to software only by analogy | No. An AI is not a legal person, so it can't be the "agent" who pays |
| **RBI FREE-AI framework** (2025) | In force as guidance | Regulated entities stay accountable for the AI they use. Nothing specific on agent-initiated payments (reported) | No. It covers banks and PSPs, not third-party agent apps |
| **RBI customer-liability circular** (2017, checked earlier in this project) | In force | Limits a customer's loss for *unauthorized* electronic payments | No. It is customer versus bank. And an agent payment the customer set up may not count as "unauthorized" at all |
| **Visa Core Rules 4.1.23.10 and 4.1.23.11** (24 Oct 2026 edition) | In force ⚠️ (wording reported via Chargeflow; we checked Visa's own book earlier for the CE rule, not for this exact text) | The cardholder is responsible for the actions of an agentic payment provider they use. Visa can disqualify a provider. No special dispute procedure for agents | No. It shifts responsibility to the *cardholder*, which helps a merchant **fight** (type I1) but gives no recovery route from the agent company |
| **Mastercard Agent Pay / agentic tokens** | In force | Only registered agents can use agent tokens. Normal chargeback rules still apply | No. "Standard chargeback protections apply" means the normal merchant-pays-unless-it-wins logic |
| **Amex Agent Purchase Protection** (Apr 2026) | In force, cardholders only ⚠️ | Protects *cardholders* from a registered agent's mistakes, under conditions (registered agent, signed purchase intent) | No. It is silent on merchants |
| **Agent checkout protocols** (OpenAI/Stripe ACP and others) | Contract terms | The merchant stays the **merchant of record** (the business legally selling). Refunds and chargebacks stay with the merchant and its PSP. One platform's wallet terms say it does not fund chargebacks unless the law requires it (reported) | No. The opposite: the contracts keep liability with the merchant |
| **Chargebacks911 agent-purchase indemnity** (3 Nov 2026) | Commercial product | A vendor offers to cover agent-purchase chargebacks for its clients. Terms not public | Only if the merchant buys it. Insurance, not a rule. Cards only |
| **EU Product Liability Directive 2024/2853** | Countries must adopt it by 9 Dec 2026 | Treats software and AI as "products" with strict liability | No. It covers injury, property damage and data loss for *people*, not a merchant's pure money loss. Not India |
| **EU AI Liability Directive** | Withdrawn by the Commission in 2025 | Would have eased claims against AI providers | Gone |

## What governing bodies are planning (none of it is in force)

| Who | What | Status |
|---|---|---|
| **NPCI, Unified Agent Protocol (UAP)** for UPI | An agent registry, limits, and a liability framework for disputed agent payments. Presented around Global Fintech Fest (Sept–Oct 2026) | **Proposed.** The liability details are "pending". RBI approval is needed before it goes live at scale. No confirmed live date (reported) |
| **RBI** | No circular on agent payments. A Deputy Governor said at GFF 2025 that AI can inform decisions "but it cannot own them" | Principle only |
| **Industry view in India** (Oct 2026 panel: Amazon Pay, Juspay, Visa) | Liability stays with the human or the regulated entity, never the agent. Traceability standards are expected in 12–18 months | Opinion, not a rule |
| **EMVCo** (the card industry's technical standards body) | Draft agentic framework (Sept 2026) | Draft. Reportedly leaves liability for non-fraud disputes (like "wrong item" or "over the limit") unresolved |
| **US**: Federal Reserve, CFPB | Fed Governor Waller (Sibos, 29 Sept 2026) listed liability as an open question. No CFPB guidance found as of Nov 2026 | Open question |
| **UK**: HM Treasury payment-services consultation | Closed 6 Oct 2026 | No response yet |

**Where things look to be heading:** "liability follows control". The party that controlled the failing step pays. For an agent that went past the customer's signed limit, that points at the agent platform. One secondary source describes UAP this way. Another says nothing has been published. So we treat it as a **likely direction, not a rule**. A PYMNTS survey (Sept 2026, reported) found **93% of merchants** think the agent provider should bear the loss when an agent buys wrongly. That is what merchants *want*. It is not what the rules *say*.

## What this means for case type I2 (agent paid outside its mandate)

1. **The merchant pays first, every time.** The customer complains through UDIR (NPCI's complaint system inside UPI apps) to the merchant's bank. If nobody answers in time, it turns into a chargeback (the bank pulls the money back) in about 3 days (⚠️ verify).
2. **Recovery from the agent company is possible only through a contract.** No rule forces it. So any amount the merchant gives away in goodwill is money it should **assume it will not get back**.
3. **That is why the desk uses plain Option A, a full refund with the goods collected, and not "keep the goods for a ₹666 discount".** Plain A keeps the merchant's own loss small: about the pickup cost, roughly ₹100 (modeled), and the goods come back to resell. The customer-choice version risks a ₹666 loss that no rule lets the merchant claim back. We revisit it in v1.1, once NPCI's UAP liability framework or the merchant's own agent-platform contract makes recovery dependable.
4. **The desk still records who acted outside the mandate** (`outside_mandate_by`: `spend_guard` or `agent_platform`), with the signed mandate, the hash-chained agent log and the skipped guard checks. That evidence is what a merchant would need to claim under a contract today, or under UAP later. This is the desk's job on gap G4: liability is unwritten, so keep the proof ready for when it is written.
5. **Could the merchant fight instead?** In theory, yes. Section 11 and the Reserve Pay block the customer approved with their UPI PIN could make the payment look "authorized" at the bank. But the signed mandate shows the customer said ₹3,000, and the fault is the agent platform's. Fighting a grocery customer over another company's bug costs trust, and the merchant could still lose if the complaint goes to the RBI Ombudsman. So the playbook refunds.

## What a merchant should do now (outside the desk)

- Put a **recovery (indemnity) clause** in contracts with agent platforms and PSP agent programmes: "if your agent or spend guard pays outside the customer's signed mandate, you repay the merchant's refund and costs".
- Prefer agent integrations that hand over a **signed mandate and a tamper-evident log**. Without them the merchant cannot prove whose step failed.

## Sources (secondary unless marked primary)
- Chargeflow, AI agent chargeback liability (updated 24 Nov 2026): https://www.chargeflow.io/blog/ai-agent-chargeback-liability
- Rotavision, "The Agent Can Pay Now. Nobody Has Decided Who's Liable." (10 Jul 2026): https://www.rotavision.com/blog/agentic-payments-upi-ap2-accountability/
- Sharewire, NPCI Unified Agent Protocol (9 Sep 2026): https://www.sharewire.net/blog/npci-unified-agent-protocol-upi-agentic-payments-gff-2026/
- Security Boulevard, "Your AI Agent Bought the Wrong Thing. Who Pays?" (17 Nov 2026): https://securityboulevard.com/2026/11/your-ai-agent-bought-the-wrong-thing-who-pays/
- Forkast, "The Agentic Commerce Liability Gap" (6 Oct 2026; cites PYMNTS Intelligence, Sept 2026): https://forkast.news/the-agentic-commerce-liability-gap-who-pays-when-the-agent-buys-wrong/
- Worldpay, "Agentic commerce liability is still being written": https://worldpay.com/insights/articles/agentic-commerce-liability-is-still-being-written
- Mastercard, agentic commerce standards (2026): https://www.mastercard.com/za/en/news-and-trends/stories/2026/agentic-commerce-standards.html
- IT Act 2000 text (primary): https://www.cca.gov.in/sites/files/pdf/ACT/ACT2000.pdf
- "Agents without persons: attributing AI-made contracts under Indian law" (IJIRL, Oct 2026): https://ijirl.com/wp-content/uploads/2026/10/6.-AGENTS-WITHOUT-PERSONS-ATTRIBUTING-AI-MADE-CONTRACTS-UNDER-INDIAN-LAW.pdf
- EU Product Liability Directive commentary (Gibson Dunn, Mar 2026): https://www.gibsondunn.com/wp-content/uploads/2026/03/eu-product-liability-directive-responding-to-software-ai-and-complex-supply-chains.pdf
- Business Standard panel (Oct 2026): https://www.business-standard.com/s/2gA8mGM

**Update, 3 Dec 2026:** the desk's spend guard now issues a signed receipt for every agent payment it checks, and its log rows are hash-chained. If a merchant pursues a contract claim against an agent platform, the receipt and the "who acted outside the mandate" field are the evidence it would attach. No rule makes the platform pay yet; this only makes the claim ready.

To do before the case study quotes any of this as fact: check Visa 4.1.23.10/11 wording in Visa's own rulebook, and check NPCI's UAP liability text once it is published.
