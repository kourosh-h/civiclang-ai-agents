import pytest

from editions import NotAllowed, Studio


def studio():
    return Studio(live={"home.title": "Learn with calm steps"},
                  roles={"owner1": "owner", "ed": "editor", "guest": "viewer"})


def test_a_suggestion_does_not_change_the_live_text():
    s = studio()
    s.suggest("ed", "home.title", "Learn one step a day")
    assert s.live["home.title"] == "Learn with calm steps"


def test_only_an_owner_publishes():
    s = studio()
    sug = s.suggest("ed", "home.title", "Learn one step a day")
    with pytest.raises(NotAllowed):
        s.approve("ed", sug.id)
    s.approve("owner1", sug.id)
    assert s.live["home.title"] == "Learn one step a day"
    assert s.editions[-1].note.startswith("approved suggestion 1")


def test_a_viewer_cannot_suggest():
    with pytest.raises(NotAllowed):
        studio().suggest("guest", "home.title", "x")


def test_ai_suggestions_wait_like_any_other():
    s = studio()
    sug = s.suggest("ed", "home.title", "A text an AI helper drafted", source="ai")
    assert sug.status == "waiting" and s.live["home.title"] == "Learn with calm steps"


def test_undo_is_a_new_edition_and_nothing_is_lost():
    s = studio()
    s.approve("owner1", s.suggest("ed", "home.title", "Second").id)
    s.approve("owner1", s.suggest("ed", "home.title", "Third").id)
    e = s.undo("owner1", 2)
    assert s.live["home.title"] == "Second"
    assert e.number == 3 and [x.text for x in s.editions] == ["Second", "Third", "Second"]


def test_undo_of_the_first_edition_restores_the_shipped_text():
    s = studio()
    s.approve("owner1", s.suggest("ed", "home.title", "Changed").id)
    s.undo("owner1", 1)
    assert s.live["home.title"] == "Learn with calm steps"


def test_limits_on_suggestions():
    s = studio()
    with pytest.raises(KeyError):
        s.suggest("ed", "no.such.text", "x")
    with pytest.raises(ValueError):
        s.suggest("ed", "home.title", "x" * 5000)
