# Retrieval decision: how the desk finds the rule behind an answer

*Decision D8, measured 10 Dec 2026. Prototype on synthetic data; no production users.*

## The one-line answer
The "Ask the rules" box uses **hybrid search** (0.7 × meaning match + 0.3 × keyword match). On 20 test questions it answered all 20 correctly and cited only rules that fit. It costs nothing to search, and about US$0.0003 per answer. Keyword search is the automatic fallback.

## The problem
An ops person asks things like "the customer cancelled their auto-debit but was still charged; who fixes it?". The desk must:
- find the right rule in its rules table;
- answer only from that rule;
- cite the rule, including its ⚠ verify flag;
- say "not found" rather than invent a deadline. A made-up deadline is the most dangerous failure in this product.

## The three methods compared
| | Keyword (baseline) | Hybrid (HelloPM method) | Tree-style ("vectorless") |
|---|---|---|---|
| How it finds rules | BM25: scores rules that share the question's words, rare words count more | 0.7 × meaning match from a small local embedding model + 0.3 × BM25 | The AI reads the rules library like a table of contents: picks a section, then picks rules |
| Index | 61 chunks of up to 500 characters, 100 overlapping, each tagged with its rule ID | The same chunks, plus 384 numbers per chunk from `BAAI/bge-small-en-v1.5` (runs on this computer, no account) | Six sections → source documents → 36 rules, each with a one-line title |
| Code | `desk/retrieval/keyword.py` | `desk/retrieval/hybrid.py` | `desk/retrieval/tree.py` |

All three hand what they found to the **same answer step** (`desk/retrieval/answer.py`), so the comparison is fair. That step uses Claude Haiku 5.5 at low effort, and must answer only from the rules it was given, cite them, and label its confidence: Explicit, Implied or Not found. Code then double-checks it: an answer with no valid citation is replaced by "not found".

## Results (measured, 20 questions)
Full table: [evals/results/retrieval_comparison.md](../evals/results/retrieval_comparison.md). Every answer is saved in `evals/results/retrieval_runs.jsonl`.

| Measure | Keyword | Hybrid | Tree-style |
|---|---|---|---|
| Answer correct, all 20 | 18 (90%) | **20 (100%)** | 19 (95%) |
| Reworded questions (10) | 8 | **10** | **10** |
| Exact-wording questions (8) | **8** | **8** | 7 |
| Not in the rules: said "not found" (2) | **2** | **2** | **2** |
| Right rule in the first 3 found | 16 of 18 | **17 of 18** | **17 of 18** |
| Citation precision | 94% | **100%** | **100%** |
| Search + answer time, median | **2.7 s** | 2.8 s | 5.5 s |
| Cost per question (modeled) | US$0.00029 | US$0.00030 | US$0.00042 |

**What the misses show:**
- **Keyword missed two reworded questions.**
  - "Looked nothing like the photos" never found Mastercard 4853.
  - "We told a customer they'd get their money back by Friday" never found the refund-promise rule.
  - Both were honest "not found" answers, not wrong ones. This is the known weakness of keyword search: different words, no match.
- **Tree-style missed one exact question.** It opened the right section (Mastercard), but rejected rule 4837 from its title alone and returned nothing. It decides from titles, so a thin title hides a good rule.
- **Nobody invented a rule.** All three said "not found" for the two questions outside the rules (GST rates, KYC documents). Code never had to block an uncited answer.

## Decision factors
| Factor | Keyword | Hybrid | Tree-style |
|---|---|---|---|
| Accuracy | Good on exact words, weak on rewording | Best measured | Good, but brittle on short titles |
| Citation correctness | 94% | 100% | 100% |
| Speed | Fastest | Same as keyword once loaded | Twice as slow: two extra AI calls |
| Cost | Free search | Free search | Pays for search too |
| Setup effort | None | One-time 65 MB model download; about 12 s to load when the server starts | None, but needs a good table of contents |
| Explainability | "These words matched" | Scores, harder to explain | Best: "section → rule" path is readable |
| Hosting | Trivial | Adds about 65 MB plus a 12 s cold start; must be tested on Vercel | Trivial |

## The choice
- **Hybrid for the "Ask the rules" box.** It was the only method with no misses, and it costs the same as keyword per question. The API loads its model in the background when it starts, so the first question isn't slow.
- **Keyword as the fallback, automatically.** If the embedding model isn't on the machine, the box uses keyword search. This also covers the hosted demo if Vercel's size or start-up limits rule hybrid out; that is tested in hosting prep (NEXT_STEPS step 2).
- **Keyword for the triage agent's own `get_rule` tool and the MCP server.** It is instant and needs no model loaded inside the agent. The agent usually searches with the rule's own words, where keyword scored 8 of 8.
- **Tree-style not used now.** It earns its place on long, structured rulebooks, where a table of contents carries real meaning. This corpus is a 36-row summary table, so that strength isn't tested here. If the desk later indexes full NPCI circulars or card-network guides, re-run this comparison.

## Limits of this test (say these in an interview)
- **20 questions is small.** A difference of one or two questions between methods could be chance. The questions were drafted by the builder, not by ops people, and their expected rules still need your review.
- **One run each.** The answer step is an AI call, so a repeat run can differ slightly.
- **The corpus is the desk's own summary of 36 rules,** in its own words, not the rulebooks themselves, which are copyrighted. Retrieval over full rulebooks is a harder problem.
- **Costs are modeled** from token counts at list prices. They are not read from a bill.

## Your hand check (5 citations)
Open each source and confirm the rule says what the answer says. Then tick the box here.

- [ ] **Q01** (hybrid): failed UPI payment to a merchant → **R-UPI-P2M-TAT**, T+5. Source: [RBI TAT circular](https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=11693), UPI row.
- [ ] **Q05** (hybrid): Visa 10.4 → **R-VISA-104**: the merchant replies by the PSP's date; Visa's limit is 30 days. Source: Visa Core Rules, 24 Oct 2026.
- [ ] **Q08** (hybrid): AutoPay ₹10,000 → **R-EMANDATE**: no PIN up to ₹15,000, 24-hour notice. ⚠ verify; secondary source.
- [ ] **Q14** (hybrid): auto-debit after cancelling → **R-NACH-REVOKED**: the customer's bank fixes it by T+1. Source: RBI TAT circular, NACH row.
- [ ] **Q16** (hybrid): pre-dispute alert → **R-PREDISPUTE-ALERT** and **R-DISPUTE-RATIO**. ⚠ vendor descriptions; a working window, not a network rule.

## How to re-run
```powershell
.venv\Scripts\python -m evals.run_retrieval
```
It takes about 4 minutes and makes 97 small Claude Haiku calls, about US$0.02 in total (measured 10 Dec 2026, modeled from token counts).
