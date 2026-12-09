# Retrieval comparison: keyword vs hybrid vs tree-style

**Measured** on 10 Dec 2026, on 20 rule questions (`evals/retrieval_questions.jsonl`): 10 reworded, 8 using the rules' own words, 2 with no answer in the rules. Prototype on synthetic data; the corpus is the desk's 36-rule table in its own words, not the rulebooks.

Every method hands what it found to the same answer step (Claude Haiku 5.5, low effort), which may only answer from those rules and must cite them.

| Measure | keyword | hybrid | tree |
|---|---|---|---|
| Right rule in first 3 found (hit@3) | 16/18 (89%) | 17/18 (94%) | 17/18 (94%) |
| Right rule in first 5 found (hit@5) | 16/18 (89%) | 18/18 (100%) | 17/18 (94%) |
| Answer correct, all 20 | 18/20 (90%) | 20/20 (100%) | 19/20 (95%) |
| ... exact-wording questions | 8/8 (100%) | 8/8 (100%) | 7/8 (88%) |
| ... reworded questions | 8/10 (80%) | 10/10 (100%) | 10/10 (100%) |
| ... not in the rules: said "not found" | 2/2 (100%) | 2/2 (100%) | 2/2 (100%) |
| Citation precision (cited rules that fit) | 94% | 100% | 100% |
| Uncited answers blocked by code | 0 | 0 | 0 |
| Search time, median | 2 ms | 42 ms | 2,972 ms |
| Search + answer time, median | 2,746 ms | 2,763 ms | 5,529 ms |
| Cost per question, average (modeled) | US$0.00029 | US$0.00030 | US$0.00042 |
| Search cost per question | US$0.00000 | US$0.00000 | US$0.00025 |

One-time setup for hybrid: loading the local embedding model and embedding the corpus took 6.9 s on this computer (the model is downloaded once, about 70 MB). Costs are modeled from token counts at list prices. Tree-style finds at most 3 rules, so its hit@5 equals its hit@3. Every answer is in `retrieval_runs.jsonl` for checking by hand.
