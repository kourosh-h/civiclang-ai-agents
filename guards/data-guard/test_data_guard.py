import copy

from data_guard import check, check_migration, ids_of

CONTENT = {
    "lessons": [
        {"id": "U01-1", "title": "Greetings", "cards": [{"id": "c1", "front": "hello"}, {"id": "c2", "front": "goodbye"}]},
        {"id": "U01-2", "title": "Numbers", "cards": [{"id": "c3", "front": "one"}]},
    ],
    "storage_keys": ["demo:progress", "demo:notes"],
}
SNAP = ids_of(CONTENT)


def test_same_content_is_safe():
    assert check(CONTENT, SNAP) == []


def test_adding_is_safe():
    new = copy.deepcopy(CONTENT)
    new["lessons"].append({"id": "U01-3", "title": "Days", "cards": [{"id": "c4", "front": "monday"}]})
    assert check(new, SNAP) == []


def test_small_wording_fix_is_safe():
    new = copy.deepcopy(CONTENT)
    new["lessons"][0]["title"] = "  greetings "
    assert check(new, SNAP) == []


def test_removing_a_lesson_stops_the_deploy():
    new = copy.deepcopy(CONTENT)
    del new["lessons"][1]
    assert "removed: lesson:U01-2" in check(new, SNAP)


def test_reusing_a_card_id_stops_the_deploy():
    new = copy.deepcopy(CONTENT)
    new["lessons"][0]["cards"][0]["front"] = "thank you"
    assert any(p.startswith("meaning changed: card:c1") for p in check(new, SNAP))


def test_renaming_a_storage_key_stops_the_deploy():
    new = copy.deepcopy(CONTENT)
    new["storage_keys"][0] = "demo:progress-v2"
    assert "removed: storage:demo:progress" in check(new, SNAP)


def test_migrations_may_only_add():
    assert check_migration("CREATE TABLE notes2 (id TEXT); ALTER TABLE users ADD COLUMN goal TEXT;") == []
    assert check_migration("DROP TABLE notes;")
    assert check_migration("ALTER TABLE users DROP COLUMN goal;")
    assert check_migration("ALTER TABLE users RENAME TO people;")
