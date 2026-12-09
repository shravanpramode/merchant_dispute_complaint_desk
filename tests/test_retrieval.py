"""Rules retrieval checks that need no AI call: the corpus, keyword search, and the answer step's guardrails
(no citation -> no answer; nothing found -> "not found"). The AI itself is replaced by a stand-in here."""
from desk.retrieval import answer, corpus, keyword, llm


def test_corpus_covers_every_rule_with_short_chunks():
    rules = corpus.load_rules()
    assert len(rules) == 36
    chunked = {c.rule_id for c in corpus.load_chunks()}
    assert chunked == {r.id for r in rules}
    assert max(len(c.text) for c in corpus.load_chunks()) <= corpus.CHUNK_SIZE + 120  # + the repeated rule header
    in_tree = [r.id for f in corpus.tree() for d in f["documents"] for r in d["rules"]]
    assert sorted(in_tree) == sorted(r.id for r in rules)  # every rule sits in exactly one branch


def test_keyword_search_finds_exact_rule_words():
    assert keyword.search("Mastercard 4837 no cardholder authorization")["rule_ids"][0] == "R-MC-4837"
    assert keyword.search("UPI Circle delegation")["rule_ids"][0] == "R-UPI-CIRCLE"
    assert keyword.search("zzzz qqqq")["rule_ids"] == []


def _fake_llm(reply):
    return lambda *a, **k: (reply, {"ms": 1, "cost_usd": 0.0, "model": "fake"})


def test_uncited_answer_is_blocked(monkeypatch):
    monkeypatch.setattr(llm, "call", _fake_llm({"answer": "Within 99 days.", "cited_rule_ids": [], "confidence": "Explicit"}))
    out = answer.ask("How long to reverse a failed UPI payment to a merchant?", method="keyword")
    assert out["confidence"] == "Not found" and out["blocked"] and out["citations"] == []
    assert "99" not in out["answer"]


def test_cited_answer_keeps_source_and_verify_flag(monkeypatch):
    monkeypatch.setattr(llm, "call", _fake_llm({"answer": "It becomes a chargeback.", "cited_rule_ids": ["R-UDIR-AUTO-CB"], "confidence": "Explicit"}))
    out = answer.ask("What happens if a UDIR complaint is not answered?", method="keyword")
    assert [c["id"] for c in out["citations"]] == ["R-UDIR-AUTO-CB"]
    assert out["citations"][0]["status"] == "verify" and out["citations"][0]["source_url"]


def test_nothing_found_means_not_found_without_an_ai_call(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("no AI call expected")
    monkeypatch.setattr(llm, "call", boom)
    out = answer.ask("zzzz qqqq", method="keyword")
    assert out["confidence"] == "Not found" and out["cost_usd"] == 0
