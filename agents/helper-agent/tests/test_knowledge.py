import json


def test_search_finds_v2_rule(kb):
    ids = [r["id"] for r in kb.search_course("when does the verb come before the subject")["results"]]
    assert "rule:G01" in ids[:3]


def test_explain_rule_by_id_and_name(kb):
    assert kb.explain_rule("G1")["id"] == "rule:G01"
    r = kb.explain_rule("en or ett")
    assert r["found"] and r["id"] == "rule:G08"
    assert r["examples"] and r["common_mistakes"]


def test_find_lesson_returns_course_order(kb):
    lessons = kb.find_lesson("start and end a message")["lessons"]
    assert lessons
    orders = [int(l["position"].split()[1]) for l in lessons]
    assert orders == sorted(orders)


def test_exam_format_has_sources_and_date(kb):
    r = kb.exam_format("speaking")
    assert "minutes" in r["facts"] and r["checked"] and r["sources"]
    assert "error" in kb.exam_format("cooking")


def test_lookup_word_swedish_english_and_fuzzy(kb):
    assert kb.lookup_word("en familj")["entries"][0]["sv"] == "en familj"
    assert kb.lookup_word("family")["entries"][0]["sv"] == "en familj"
    assert kb.lookup_word("famil")["match"] in ("close match", "not found")


def test_check_sentence_catches_common_mistakes(kb):
    assert any(f["rule"] == "G01" for f in kb.check_sentence("Idag jag går till jobbet.")["findings"])
    assert any(f["rule"] == "G01" for f in kb.check_sentence("När jag kom hem, jag åt middag.")["findings"])
    assert any(f["rule"] == "G03" for f in kb.check_sentence("Jag tror att han kan inte komma.")["findings"])
    assert any(f["rule"] == "G06" for f in kb.check_sentence("Jag kan att simma.")["findings"])


def test_check_sentence_no_false_alarms_on_correct_sentences(kb):
    for s in ["I dag går jag till jobbet.", "Jag vill att du kommer.", "När jag kom hem åt jag middag.",
              "Jag tror att han inte kan komma.", "Nu bor jag i Esbo."]:
        assert kb.check_sentence(s)["ok"], s


def test_results_are_capped(kb):
    for r in (kb.search_course("verb", k=8), kb.explain_rule("verb second"), kb.get_passage("rule:G01")):
        assert len(json.dumps(r, ensure_ascii=False)) <= kb.max_result_chars + 50
