"""Command line: build the index, ask questions, chat, run the MCP server, run the eval.

    civiclang-helper index --content path/to/content
    civiclang-helper ask "When does the verb come before the subject?"
    civiclang-helper ask "What does familj mean?" --no-ai
    civiclang-helper chat
    civiclang-helper serve            # MCP server over stdio
    civiclang-helper eval             # retrieval quality, no AI
    civiclang-helper spend            # today's AI spend and the caps
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from .config import Settings


def _ensure_index(settings: Settings) -> None:
    if not (settings.index_dir / "chunks.jsonl").exists():
        from .ingest import build_index

        print(f"No index yet. Building one from the demo course in {settings.sample_content_dir} …",
              file=sys.stderr)
        build_index(settings.sample_content_dir, settings.index_dir)


@asynccontextmanager
async def open_mcp(settings: Settings, in_process: bool):
    """Connect to the MCP server: as a real subprocess over stdio (default), or in-process."""
    from mcp import Client, StdioServerParameters

    if in_process:
        from .knowledge import Knowledge
        from .mcp_server import build_server

        server = build_server(Knowledge(settings.index_dir, settings.limits.max_tool_result_chars))
        async with Client(server) as client:
            yield client
        return
    env = dict(os.environ, HELPER_INDEX_DIR=str(settings.index_dir))
    params = StdioServerParameters(command=sys.executable, args=["-m", "helper_agent.mcp_server"], env=env)
    async with Client(params) as client:
        yield client


def _llm(no_ai: bool):
    if no_ai:
        return None
    if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")):
        print("No ANTHROPIC_API_KEY set: answering from the course search only.", file=sys.stderr)
        return None
    import anthropic

    return anthropic.AsyncAnthropic(max_retries=1, timeout=30.0)


def _print(answer, as_json: bool) -> None:
    if as_json:
        print(json.dumps(answer.to_dict(), ensure_ascii=False, indent=2))
        return
    print(answer.text)
    if answer.sources:
        print("\nSources: " + "; ".join(f"{s['title']} [{s['id']}]" for s in answer.sources[:4]))
    for n in answer.notes:
        print(f"Note: {n}")
    cost = f"${answer.cost_usd:.5f}" if answer.cost_usd else "$0"
    print(f"\n[{answer.mode} · tools: {', '.join(answer.tool_calls) or 'none'} · "
          f"tokens in/out {answer.input_tokens}/{answer.output_tokens} · cost {cost}]")


async def _ask(args, settings: Settings) -> None:
    from .agent import HelperAgent

    async with open_mcp(settings, args.in_process) as client:
        agent = HelperAgent(client, settings, _llm(args.no_ai))
        _print(await agent.ask(args.question, use_ai=not args.no_ai), args.json)


async def _chat(args, settings: Settings) -> None:
    from .agent import HelperAgent

    async with open_mcp(settings, args.in_process) as client:
        agent = HelperAgent(client, settings, _llm(args.no_ai))
        print("Ask about Swedish grammar, words, lessons or the YKI test. Empty line to quit.")
        while True:
            try:
                q = input("\n> ").strip()
            except EOFError:
                break
            if not q:
                break
            _print(await agent.ask(q, use_ai=not args.no_ai), False)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="civiclang-helper", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("index", help="build the search index from course files")
    pi.add_argument("--content", type=Path, help="course content folder (default: the demo course in data/demo)")
    pi.add_argument("--out", type=Path, help="index folder (default: data/index)")

    for name in ("ask", "chat"):
        pa = sub.add_parser(name, help="ask one question" if name == "ask" else "ask questions in a loop")
        if name == "ask":
            pa.add_argument("question")
            pa.add_argument("--json", action="store_true", help="print the full answer record as JSON")
        pa.add_argument("--no-ai", action="store_true", help="never call the model")
        pa.add_argument("--in-process", action="store_true", help="run the MCP server in this process")

    sub.add_parser("serve", help="run the MCP server over stdio")
    pe = sub.add_parser("eval", help="measure retrieval quality on evals/questions.jsonl (no AI)")
    pe.add_argument("--file", type=Path)
    sub.add_parser("spend", help="show today's AI spend and the limits")

    args = p.parse_args(argv)
    settings = Settings()

    if args.cmd == "index":
        from .ingest import build_index

        meta = build_index(args.content or settings.sample_content_dir, args.out or settings.index_dir)
        print(json.dumps(meta, indent=2))
    elif args.cmd == "ask":
        _ensure_index(settings)
        asyncio.run(_ask(args, settings))
    elif args.cmd == "chat":
        _ensure_index(settings)
        asyncio.run(_chat(args, settings))
    elif args.cmd == "serve":
        _ensure_index(settings)
        from .mcp_server import main as serve

        serve()
    elif args.cmd == "eval":
        _ensure_index(settings)
        from .evaluate import run

        sys.exit(0 if run(settings, args.file) else 1)
    elif args.cmd == "spend":
        from .guard import Ledger

        s = Ledger(settings.state_dir / "spend.json", settings.limits.daily_budget_usd).spent_today()
        lim = settings.limits
        print(f"Today ({s.day}): ${s.usd:.5f} in {s.calls} model calls. Daily cap ${lim.daily_budget_usd:.2f}, "
              f"per question ${lim.max_cost_per_question_usd:.4f}. Model {settings.model}.")


if __name__ == "__main__":
    main()
