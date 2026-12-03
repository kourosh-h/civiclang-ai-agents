"""The real Anthropic SDK, with a fake HTTP transport: checks the request the
agent sends is valid for the SDK and that SDK response objects flow through
the tool loop. No network, no key, no cost."""

import json

import anthropic
import httpx2 as httpx  # the Anthropic SDK 2.x uses httpx2
from mcp import Client

from helper_agent.agent import HelperAgent
from helper_agent.mcp_server import build_server

from .conftest import run


def message(content, stop):
    return {"id": "msg_1", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
            "content": content, "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 1200, "output_tokens": 80}}


def test_agent_with_real_sdk(kb, settings):
    seen = []
    replies = [
        message([{"type": "thinking", "thinking": "", "signature": "sig"},
                 {"type": "tool_use", "id": "toolu_1", "name": "explain_rule", "input": {"topic": "G01"}}], "tool_use"),
        message([{"type": "text", "text": "In a main clause the verb is in place two [rule:G01]."}], "end_turn"),
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(200, json=replies.pop(0))

    llm = anthropic.AsyncAnthropic(api_key="test", http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))

    async def go():
        async with Client(build_server(kb)) as c:
            return await HelperAgent(c, settings, llm).ask("Explain verb second word order in main clauses")

    a = run(go())
    assert a.mode == "ai" and a.grounded and a.tool_calls == ["search_course", "explain_rule"]
    first, second = seen
    assert first["model"] == "claude-haiku-5-5" and first["output_config"] == {"effort": "low"}
    # the thinking block is passed back unchanged with the tool result
    assert second["messages"][1]["content"][0]["type"] == "thinking"
    assert second["messages"][2]["content"][0]["type"] == "tool_result"
    assert a.cost_usd > 0
