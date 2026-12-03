import asyncio
import hashlib
import json

import pytest
from mcp import Client

from connector import AccessDenied, Person, Store, build_server


def h(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def make_store() -> Store:
    return Store(
        people={"p1": Person("p1", "learner", frozenset({"U01"})),
                "p2": Person("p2", "learner", frozenset({"U01", "U02"})),
                "e1": Person("e1", "editor", frozenset())},
        token_hashes={h("token-anna"): "p1", h("token-ben"): "p2", h("token-editor"): "e1"},
        lessons={"U01-1": {"unit": "U01", "title": "Greetings", "text": "Hello and goodbye."},
                 "U02-1": {"unit": "U02", "title": "Family", "text": "Words for family."}},
        words={"p2": ["secret-word-of-ben"]},
    )


def call(store, token, tool, args=None):
    async def go():
        async with Client(build_server(store, token)) as c:
            r = await c.call_tool(tool, args or {})
            return r.is_error, (json.loads(r.content[0].text) if r.content and not r.is_error else r.content[0].text)
    return asyncio.run(go())


def test_unknown_token_cannot_connect():
    with pytest.raises(AccessDenied):
        build_server(make_store(), "token-guess")


def test_identity_comes_from_the_token():
    _, out = call(make_store(), "token-anna", "whoami")
    assert out == {"role": "learner", "units": ["U01"]}


def test_plan_decides_which_lessons_open():
    store = make_store()
    assert call(store, "token-anna", "read_lesson", {"lesson_id": "U01-1"})[1]["title"] == "Greetings"
    assert call(store, "token-anna", "read_lesson", {"lesson_id": "U02-1"})[1] == {"error": "Not in your plan."}


def test_each_person_sees_only_their_own_words():
    store = make_store()
    call(store, "token-anna", "save_word", {"word": "hej"})
    assert call(store, "token-anna", "my_words")[1] == {"words": ["hej"]}
    assert call(store, "token-ben", "my_words")[1] == {"words": ["secret-word-of-ben"]}


def test_a_tool_cannot_be_used_to_act_as_someone_else():
    store = make_store()
    is_error, _ = call(store, "token-anna", "my_words", {"person_id": "p2"})
    assert is_error or call(store, "token-anna", "my_words")[1] == {"words": []}


def test_role_lock_on_totals():
    store = make_store()
    is_error, text = call(store, "token-anna", "course_totals")
    assert is_error and "editor" in text
    _, totals = call(store, "token-editor", "course_totals")
    assert totals["lessons"] == 2 and "words" not in totals


def test_input_limits_are_enforced():
    is_error, _ = call(make_store(), "token-anna", "save_word", {"word": "x" * 200})
    assert is_error


def test_write_cap_per_person():
    store = make_store()
    store.max_saved_words = 2
    for w in ("a", "b"):
        call(store, "token-anna", "save_word", {"word": w})
    assert call(store, "token-anna", "save_word", {"word": "c"})[1] == {"error": "Your word list is full."}
