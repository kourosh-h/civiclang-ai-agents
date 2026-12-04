# CivicLang AI agents

**Start here**
- Agent code: [`agent.py`](agents/helper-agent/src/helper_agent/agent.py), [`retrieval.py`](agents/helper-agent/src/helper_agent/retrieval.py), [`guard.py`](agents/helper-agent/src/helper_agent/guard.py) and the [MCP server](agents/helper-agent/src/helper_agent/mcp_server.py) in [`agents/helper-agent/`](agents/helper-agent/).
- Evals: the [retrieval eval](agents/helper-agent/evals/) and the [AI lock eval set](guards/ai-lock/), both gated in CI; run them as shown in [Running the tests](#running-the-tests).
- Screenshots and videos of the product: [**all pictures and clips**](screenshots/README.md), with a preview [below](#screenshots).

CivicLang is a web platform that prepares adults in Finland for the YKI language test and the citizenship
test. Two sites are deployed in a private beta, one for Swedish and one for Finnish. This repository shows the AI engineering of the
platform: a retrieval agent with an MCP server, four reviewer agent briefs, a connector with sign-in and roles, the skills that
coding agents follow, the locks on every AI path, the owner tools, and the checks that run before a change
goes live. The rule behind all of it is short:
code does all the work it can first, and a model gets only the part that needs language understanding, with a
fixed job, a fixed budget and a check on its answer. The site code, the course and all learner data are private;
the guards here are teaching versions with example rules, and the helper agent runs on an invented demo course.

![The Today page of the Swedish site, in a local preview with made-up data](screenshots/clips/today.gif)

How the product was built, from idea to the private beta, is in [`STORY.md`](STORY.md).

## What the repository shows

| Skill | How it is done here | Where |
|---|---|---|
| **MCP server** | Seven read-only tools over the course index, served over stdio to any MCP client | [`agents/helper-agent/`](agents/helper-agent/) |
| **MCP connector with sign-in** | Identity from a hashed token, read again on every call; role and plan checks, data scoped to one person, capped calls and writes; a new password signs out every app; the app's identity is checked from its own web address | [`connectors/mcp-login-demo/`](connectors/mcp-login-demo/) |
| **RAG** | BM25 retrieval over course passages, answers must cite them, a citation check after the model | [`agents/helper-agent/`](agents/helper-agent/), [`docs/01-concepts.md`](docs/01-concepts.md) |
| **Tool calling** | A small model may call the MCP tools, at most two rounds, inside a cost cap | [`agents/helper-agent/`](agents/helper-agent/) |
| **Agent briefs for reviews** | Teacher, design, originality (finder and separate judge) and fact-check briefs: written instructions with fixed output formats, run by coding agents; no code of their own | [`agents/`](agents/), [`docs/04-agent-team.md`](docs/04-agent-team.md) |
| **Bring your own AI** | The learner's own AI account is the only AI path (own chat with the answer pasted back, own key, or connector): open only for a pass or trial, capped per minute to month, its text treated as untrusted and checked field by field | [`guards/own-ai/`](guards/own-ai/), [`docs/03-ai-locks.md`](docs/03-ai-locks.md) |
| **AI filter (extra lock)** | One independent layer every AI path must pass, in and out: requests that try to pull data out are refused, prompts are role-locked and capped, answers keep only the asked fields, tool calls see only the caller's rows, secrets are masked | [`guards/ai-filter/`](guards/ai-filter/), [`docs/03-ai-locks.md`](docs/03-ai-locks.md) |
| **Site safety** | Offensive texts blocked with warnings, a lock after three and an owner review; a monthly cost cap on the learner's own key; outside AI crawlers refused; random person checks that never interrupt a task; owner reports sealed with AES-GCM | [`guards/site-safety/`](guards/site-safety/), [`docs/07-guards-and-qa.md`](docs/07-guards-and-qa.md) |
| **Identity and role locks** | Owner, editor, learner and viewer rights; every AI path has one job, one person and one budget | [`guards/ai-lock/`](guards/ai-lock/), [`docs/03-ai-locks.md`](docs/03-ai-locks.md) |
| **Guards** | A privacy scan of every build and a learner-data check of every update | [`guards/`](guards/), [`docs/07-guards-and-qa.md`](docs/07-guards-and-qa.md) |
| **Evals** | Retrieval eval and AI lock evals with gates in CI, agent tests with a scripted model, blind repeated scoring for judgment tasks | [`agents/helper-agent/evals/`](agents/helper-agent/evals/), [`guards/ai-lock/`](guards/ai-lock/), [`docs/08-evals.md`](docs/08-evals.md) |
| **Cost control** | Code answers first; per-question and per-day caps; owner caps only inside bounds set in code | [`docs/09-cost-control.md`](docs/09-cost-control.md), [`owner-tools/numbers/`](owner-tools/numbers/) |
| **Prototype to production** | Re-runnable patch folders, checks on two deployed sites, one deploy line run by the owner | [`workflows/example-patch/`](workflows/example-patch/), [`docs/06-patch-and-deploy.md`](docs/06-patch-and-deploy.md) |
| **Skills for coding agents** | Site patch, safety check and deploy line, loaded when a task matches | [`skills/`](skills/), [`docs/05-skills.md`](docs/05-skills.md) |
| **Owner tools** | Inkwell suggest, approve, publish and undo; dashboard, AI costs and bookkeeping reports | [`workflows/suggest-publish/`](workflows/suggest-publish/), [`owner-tools/`](owner-tools/) |
| **Inkwell, online and on the Mac** | One editor in two forms: inside the sites, and a Mac app with review before save, a locked backup before every save and the owner's own AI | [`docs/11-inkwell.md`](docs/11-inkwell.md) |

Each folder has its own README with a short diagram.

## How the parts fit

```mermaid
flowchart LR
    L([Learner]) --> S[Site<br/>code first]
    L --> A[Own AI app] -->|MCP| CN[Connector<br/>one person, one role]
    S --> G{AI lock<br/>gate, prompt, check,<br/>plan, caps}
    G --> M[Learner's own AI<br/>key or connector]
    X([Any MCP client]) -->|MCP| H[Helper agent<br/>RAG + MCP tools,<br/>demo course]
    O([Owner]) --> I[Inkwell<br/>suggest, approve, undo]
    O --> N[Owner numbers<br/>dashboard, costs, reports]
    D[Coding agents<br/>with skills] --> P[Patch folder] --> Q[Guards + QA] --> C[One deploy line] --> O
```

## Result

On the private course, the retrieval step puts a passage that answers the question in the top three for
32 of 32 eval questions (hit@1 59 %, MRR 0.78). On the demo course in this repository the same eval gives
hit@3 100 % for 26 questions. Word lookups, exam facts, lesson search and common mistakes are answered by code
at no cost. An open question costs at most about $0.002, and the agent stops at $0.005 per question and $0.25
per day. These costs belong to the helper agent alone: it runs on its own, from the command line or as an MCP
server on the user's machine with the user's own API key, and the CivicLang sites neither call it nor run any AI
of their own.

## Screenshots

A few pictures and clips from the current version of the site, with made-up learners. **All of them (about 85),
by page and device, are on [the screenshots page](screenshots/README.md).**

| | |
|---|---|
| ![My sentences with My AI, in motion](screenshots/clips/my-sentences-with-my-ai.gif) My sentences with the learner's own AI | ![The root page, in motion](screenshots/clips/root-page-cypress-cream.gif) The root page |
| ![A text learned by heart in five steps](screenshots/root-page/sv-memorize.gif) A text learned by heart in five steps | ![Editing words in Inkwell, in motion](screenshots/clips/inkwell-edit-words.gif) Inkwell: edit any text right on the page |
| ![Course](screenshots/desktop/course.webp) The course | ![Inkwell studio](screenshots/desktop/inkwell-studio.webp) Inkwell owner studio |
| ![Visual tools](screenshots/themes/visual-tools-cypress-cream.webp) Visual tools | ![Owner dashboard](screenshots/owner/owner-dashboard.webp) Owner dashboard |

## Files

```
.
├── README.md                     this page
├── LICENSE                       view only, all rights reserved
├── STORY.md                      how the product was built, step by step
├── SECURITY.md                   what is left out and how it was checked
├── THIRD-PARTY-LICENSES.md       packages and tools, with their licenses
├── .github/workflows/ci.yml      tests and the retrieval eval on every push
├── docs/                         eleven short pages, one idea each
│   ├── 01-concepts.md            LLM, agent, tool, MCP, RAG, guardrail, skill, eval
│   ├── 02-architecture.md        code first, AI last
│   ├── 03-ai-locks.md            one job, one person, one budget
│   ├── 04-agent-team.md          how agents are briefed and checked
│   ├── 05-skills.md              repeatable jobs for coding agents
│   ├── 06-patch-and-deploy.md    from change to live
│   ├── 07-guards-and-qa.md       checks on every build
│   ├── 08-evals.md               measuring agents
│   ├── 09-cost-control.md        small, capped and mostly free
│   ├── 10-owner-tools.md         Inkwell, numbers, My AI
│   └── 11-inkwell.md             Inkwell online and the Inkwell Mac app
├── agents/
│   ├── helper-agent/             RAG + MCP server + capped agent, Python package with tests and eval
│   ├── teacher-reviewer/         agent brief: BRIEF.md
│   ├── design-reviewer/          agent brief: BRIEF.md
│   ├── originality-reviewer/     agent brief: BRIEF.md (finder and judge)
│   └── fact-checker/             agent brief: BRIEF.md (checkers and blind scorer)
├── connectors/
│   └── mcp-login-demo/           MCP server with sign-in, roles, plans, per-person data and app identity checks
├── skills/
│   ├── site-patch/               SKILL.md + templates
│   ├── data-safety-check/        SKILL.md
│   └── deploy-command/           SKILL.md
├── guards/
│   ├── ai-lock/                  code gate, locked prompt, answer check, eval set
│   ├── own-ai/                   own AI only, plan lock, caps, untrusted AI text
│   ├── ai-filter/                extra lock: one filter in and out of every AI path (Node)
│   ├── site-safety/              polite texts, warnings and lock, cost cap, bots, person checks, sealed data (Node)
│   ├── check-private/            privacy scan of a build
│   └── data-guard/               learner-data check of an update
├── workflows/
│   ├── example-patch/            a patch that applies to two drifted demo sites
│   └── suggest-publish/          suggest, approve, publish, undo
├── owner-tools/
│   └── numbers/                  dashboard, AI costs, bookkeeping, safe caps
└── screenshots/                  themes/, desktop/, tablet/, phone/, my-ai/, inkwell/, inkwell-mac/, owner/, clips/
```

Every folder has its own `README.md`.

## Tech stack and versions

The versions below are the ones the tests and the pictures were made with on 3 December 2026.

| Part | Name | Version |
|---|---|---|
| Language | Python | 3.13.18 (CI runs 3.12; the package needs 3.11 or newer) |
| Model API | anthropic (Python SDK) | 2.16.0 |
| Model | Claude Haiku 5.5 (`claude-haiku-5-5`), the helper agent's default | 5.5 |
| Tool protocol | mcp (Python SDK for the Model Context Protocol) | 2.3.0 |
| Validation | pydantic | 2.14.4 |
| Tests | pytest | 9.2.0 |
| Retrieval | BM25, written in this repository | no library |
| CI | GitHub Actions: `actions/checkout`, `actions/setup-python`, `actions/setup-node` | v4, v5, v4 |
| Diagrams | Mermaid, as rendered by GitHub | - |
| Inkwell for Mac | Swift with AppKit and WebKit; macOS 13 or newer | Swift 5, app 1.1.0 |
| AI filter and site safety tests | Node.js test runner (`node --test`), no packages | 22.23.5 (CI 22) |
| Screenshots | Node.js, Playwright with Chromium, Pillow, FFmpeg | 22.23.5, 1.63.0, 13.0.0, 6.1.1 |

The runtime, framework, database and hosting versions of the deployed sites are left out on purpose, since a
version list of a running system tells an attacker which known issues to try.

## The helper agent

```bash
cd agents/helper-agent
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
civiclang-helper index
civiclang-helper ask "check: På lördag vi spelar fotboll."
civiclang-helper ask "How long is the speaking test?"
civiclang-helper serve
```

`index` builds the search index from the demo course, `ask` answers one question, and `serve` starts the MCP
server over stdio for Claude Desktop, Claude Code or any MCP client. Without an API key every step except the
model call works. The agent tests use a scripted model and a mock HTTP transport, so they need no key and cost
nothing.

## Running the tests

```bash
pip install pytest "mcp>=2.3,<3"
pytest -q guards workflows connectors owner-tools
node --test guards/ai-filter/tests/filter.test.mjs guards/site-safety/tests/safety.test.mjs
cd agents/helper-agent && pip install -e ".[dev]" && pytest -q && civiclang-helper index && civiclang-helper eval
```

The first line runs 107 tests (guards 53, workflows 10, connector 37, owner numbers 7), the AI filter and site safety have 15
more in Node, and the helper agent has 30 more. `python guards/ai-lock/run_evals.py` runs the AI lock eval set and fails when a gate is missed. The same steps run in CI on every push.

## References

- Model Context Protocol: https://modelcontextprotocol.io
- Claude API and the Python SDK: https://docs.claude.com
- BM25: S. Robertson and H. Zaragoza, *Foundations and Trends in Information Retrieval* **3**, 333 (2009).
- YKI test facts in the demo course: Finnish National Agency for Education, https://www.oph.fi

The third-party packages and their licenses are in `THIRD-PARTY-LICENSES.md`.

## License

View only, all rights reserved. See `LICENSE`.

## Documentation

The documentation in this repository was written with Claude (Anthropic).
