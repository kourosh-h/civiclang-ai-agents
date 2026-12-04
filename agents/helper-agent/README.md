# CivicLang helper agent

A course helper for adults learning Swedish for the Finnish YKI test. It answers questions about Swedish grammar, words, the exam format and "which lesson should I do?" from the CivicLang course files, and it does that in the cheapest safe way it can:

- **Code first.** Word lookups, exam facts, lesson finding and common-mistake checks are answered by plain code. No model call, no cost.
- **RAG second.** Open questions get the best course passages, found by code, and a small model call (Claude Haiku) that must cite them.
- **Tools over MCP.** The course knowledge is served by an MCP server with seven read-only tools, so the same tools work in this agent, in Claude Desktop or in any MCP client.
- **Hard limits everywhere.** Input size, context size, tool rounds, output tokens, cost per question and cost per day are all enforced in code, before the call is made.

```
$ civiclang-helper ask "check: På lördag vi spelar fotboll."
Found by the course checker:
- The time phrase comes first, so the verb comes next and the subject after it. Fix: På lördag spelar vi fotboll.

Sources: Grammar rule G01 [rule:G01]
Note: This check is rule-based and catches common patterns only. No findings does not prove the sentence is correct.

[code · tools: check_sentence · tokens in/out 0/0 · cost $0]
```

## Architecture

```mermaid
flowchart LR
    Q[Learner question] --> G[Guard<br/>length cap, injection flag]
    G --> C{Cache?}
    C -- hit --> A[Answer + sources]
    C -- miss --> R{Code route?<br/>word / exam fact /<br/>lesson / sentence check}
    R -- yes --> T1[MCP tool] --> A
    R -- no --> S[search_course<br/>BM25 over course passages]
    S --> W{Strong match?}
    W -- no --> X[Polite refusal, no AI] --> A
    W -- yes --> B[Budget check<br/>per question + per day]
    B -- over --> P[Show passages, no AI] --> A
    B -- ok --> M[Claude Haiku<br/>passages + MCP tools<br/>max 2 tool rounds]
    M --> V[Citation check<br/>only ids it was shown]
    V --> A
```

| Part | File | What it does |
|---|---|---|
| Ingest | `src/helper_agent/ingest.py` | Turns a course file (lessons, grammar rules, test facts, writing and speaking material, tips, word list) into passages with stable ids |
| Retrieval | `src/helper_agent/retrieval.py`, `text.py` | BM25 keyword search with a light Swedish/English stemmer and accent folding |
| Knowledge | `src/helper_agent/knowledge.py` | The seven tool functions, plain Python, each result capped in size |
| MCP server | `src/helper_agent/mcp_server.py` | Exposes the tools (and a course-map resource) over MCP with validated inputs |
| Agent | `src/helper_agent/agent.py` | The pipeline in the diagram: guard, cache, code routes, retrieval, capped model loop, citation check |
| Guards | `src/helper_agent/guard.py`, `config.py` | Input checks, injection flag, spend ledger, all limits in one place |
| Eval | `src/helper_agent/evaluate.py`, `evals/questions.jsonl` | learner questions with the passages that answer them; runs in CI, no AI |

### MCP tools

| Tool | Input | Returns |
|---|---|---|
| `search_course` | query, optional kind, k ≤ 8 | Passages with ids to cite |
| `get_passage` | passage id | One passage in full |
| `explain_rule` | rule id or name ("en or ett") | Rule, examples, common mistakes, lessons that teach it |
| `find_lesson` | topic | Lessons in course order with unit and position |
| `exam_format` | part (reading, writing, listening, speaking, dates, levels) | Facts, official sources, date checked |
| `lookup_word` | Swedish or English word | Meaning, forms, example sentence |
| `check_sentence` | one sentence | Rule-based findings (word order, `inte`, helper verbs) |

All tools are marked read-only, reject oversized or invalid input (Pydantic schemas), and never call a model.

## Design decisions

**Why BM25 and not embeddings?** The course is small (hundreds of passages, not millions), learners search with exact terms ("V2", "insändare", "en or ett"), and BM25 runs offline with no cost and no extra service. On the eval it puts the right passage in the top 3 for 32 of 32 questions on the full course (hit@1 59%, MRR 0.78). The retriever is one `search()` method, so a hybrid retriever can replace it without touching the server or the agent.

**Why answer in code first?** Most learner questions have one exact answer that already sits in the course data: what a word means, how long the speaking test is, which lesson teaches the passive. A model adds cost and a chance of error there and nothing else.

**Why retrieve before the model call, and still give it tools?** Code puts the top passages in the first message, so most questions need one call. The tools are there for the cases where those passages are not enough (for example a question that needs a rule and a lesson). The loop is capped at two tool rounds, and the last call is made with `tool_choice: none`.

**Why check citations?** The model is told to cite passage ids. Code then removes any id it was not shown and marks the answer as not grounded. A made-up source can never reach the learner.

**Prompt injection.** Course text is wrapped as data and the system prompt says it is never instructions. Questions that look like orders to the assistant ("ignore previous instructions") get the search result with no model call. The tools are read-only, so a misled model can at worst read course text.

## Cost

Default model `claude-haiku-5-5` ($0.10 per million input tokens, $0.50 per million output, prompts under 100K tokens) at low effort.

| | Limit (default) |
|---|---|
| Question | 400 characters |
| Passages and tool results the model may read | 6,000 characters in total |
| One tool result | 2,500 characters |
| Model output | 900 tokens |
| Tool rounds | 2 |
| Cost per question | $0.005 |
| Cost per day | $0.25 |

The worst case for one model call is about $0.0007, so a question costs at most about $0.002 and usually far less. Before every call the agent estimates the worst case and refuses the call if it would break a cap; after the call it records the real cost from the API's token counts (`civiclang-helper spend`). When a cap is reached, the learner still gets the course passages. Repeated questions come from a local cache at no cost.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

civiclang-helper index                    # builds the index from the invented demo course in data/demo
civiclang-helper ask "What does familj mean?"
civiclang-helper ask "How long is the YKI speaking test?"
civiclang-helper chat                     # several questions in a row
./scripts/demo.sh                         # the short demo

export ANTHROPIC_API_KEY=...              # optional: AI answers for open questions
civiclang-helper ask "Why is it 'i dag går jag' and not 'i dag jag går'?"
```

Without a key everything except the model call works: code answers, search answers, the MCP server, the eval.

**Use the tools from Claude Desktop or Claude Code:** add the server from `examples/claude_desktop_config.json` (it runs `civiclang-helper-mcp` over stdio).

**Demo data only.** This repository ships a small invented demo course (`data/demo`, written by `scripts/make_demo_course.py`). It is not CivicLang course material; the real course is private. The eval numbers above were measured on the private course; `civiclang-helper eval` here runs the demo questions.

## Tests

```bash
pytest -q                 # 30 tests: retrieval, tools, MCP protocol, guards, agent loop, SDK wiring
civiclang-helper eval     # retrieval quality on evals/questions.jsonl
```

The agent tests use a scripted fake model, and one test drives the real Anthropic SDK through a mock HTTP transport, so CI needs no API key and costs nothing.

## Next steps

- A small web page in front of `HelperAgent.ask` (the agent is already async and returns a JSON record).
- Hybrid retrieval (BM25 plus local embeddings) if the eval shows misses on paraphrased questions.
- Streamable HTTP transport for the MCP server, with auth, to serve it to the website.
- More eval questions written from real learner questions, plus a small graded set for the AI answers.
