from helper_agent.retrieval import BM25Index
from helper_agent.text import fold, stem, tokens


def test_stem_joins_word_forms():
    assert stem("verben") == stem("verbet") == stem("verb")
    assert stem("lessons") == "lesson"


def test_grammar_words_are_searchable():
    # 'en' and 'ett' are exactly what learners ask about, so they are not stopwords
    assert "en" in tokens("en or ett") and "ett" in tokens("en or ett")


def test_fold_for_learners_without_swedish_keyboard():
    assert fold("förståelse") == "forstaelse"
    assert set(tokens("forstaelse")) & set(tokens("förståelse"))  # typed without å/ö still matches


def test_bm25_ranks_title_matches_first():
    idx = BM25Index([
        {"id": "a", "kind": "rule", "title": "The passive", "text": "Skolan byggs."},
        {"id": "b", "kind": "lesson", "title": "Food", "text": "passive voice is mentioned once here among many other words"},
    ])
    assert [h.id for h in idx.search("passive")] == ["a", "b"]
    assert [h.id for h in idx.search("passive", kinds={"lesson"})] == ["b"]
    assert idx.search("the of and") == []  # only stopwords: nothing to search for


def test_index_built_from_demo(kb):
    assert kb.meta["counts"]["chunks"] > 60
    assert len(kb.by_id) == len(kb.chunks), "passage ids must be unique, the agent cites them"
    assert "rule:G01" in kb.by_id and "exam:writing" in kb.by_id
