"""Rules retrieval (RAG): find the rules that answer a question, then answer only from them, with citations.

Three ways to find rules are compared on the same 20 questions (decision D8):
- keyword.py: BM25 keyword ranking (the baseline: fast, free, good with exact words like "10.4" or "T+5");
- hybrid.py: 0.7 x meaning match (local embeddings) + 0.3 x keyword match (the HelloPM method);
- tree.py: the AI reads the rules library like a table of contents and picks a branch, then a rule.
All three hand their results to answer.py, which answers only from those rules and must cite them.
"""
