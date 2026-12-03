import json

from mcp import Client

from helper_agent.mcp_server import build_server

from .conftest import run

EXPECTED = {"search_course", "get_passage", "explain_rule", "find_lesson", "exam_format", "lookup_word",
            "check_sentence"}


def test_tools_listed_and_read_only(kb):
    async def go():
        async with Client(build_server(kb)) as c:
            tools = (await c.list_tools()).tools
            assert {t.name for t in tools} == EXPECTED
            for t in tools:
                assert t.description and t.input_schema["type"] == "object"
                assert t.annotations.read_only_hint is True
    run(go())


def test_tool_call_and_validation(kb):
    async def go():
        async with Client(build_server(kb)) as c:
            r = await c.call_tool("explain_rule", {"topic": "verb second"})
            assert not r.is_error and json.loads(r.content[0].text)["id"] == "rule:G01"
            bad = await c.call_tool("search_course", {"query": "x" * 500})  # over max_length
            assert bad.is_error
            bad = await c.call_tool("exam_format", {"part": "cooking"})  # not an allowed value
            assert bad.is_error
    run(go())


def test_course_map_resource(kb):
    async def go():
        async with Client(build_server(kb)) as c:
            res = await c.read_resource("civiclang://course-map")
            assert json.loads(res.contents[0].text)["total_lessons"] > 0
    run(go())
