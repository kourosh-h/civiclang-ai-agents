# CivicLang AI agents

CivicLang is a web platform that prepares adults in Finland for the YKI language test and the citizenship
test. Two sites are live, one for Swedish and one for Finnish. This repository shows the AI engineering of the
platform: a retrieval agent with an MCP server, four reviewer agents, a connector with sign-in and roles, the skills that
coding agents follow, the locks on every AI path, the owner tools, and the checks that run before a change
goes live. The rule behind all of it is short:
code does all the work it can first, and a model gets only the part that needs language understanding, with a
fixed job, a fixed budget and a check on its answer. The site code, the course and all learner data are private;
the guards here are teaching versions with invented rules, and the helper agent runs on an invented demo course.

![The word order machine turns a statement into a question; local preview of the Swedish site](screenshots/clips/word-order-machine.gif)

## What the repository shows

| Part | What it does | Where |
|---|---|---|
| Helper agent | Answers learner questions from course files: guard, cache, code routes, BM25 retrieval, a capped tool loop with a small model, and a citation check. Seven read-only MCP tools. | `agents/helper-agent/` |
| Connector with sign-in | An MCP server that always acts as one signed-in person: token identity, role checks, plan checks, data scoped to that person, capped writes | `connectors/mcp-login-demo/` |
| Reviewer agents | Briefs for a teacher, a design, an originality and a fact-check reviewer, each with a fixed output format | `agents/` |
| Skills | Site patch, safety check and deploy line, as steps that coding agents load when a task matches | `skills/` |
| AI locks | Code gate, locked prompt and answer check; access scoped to one person; cost caps | `guards/ai-lock/`, `docs/03-ai-locks.md` |
| Build guards | A privacy scan of every build and a learner-data check of every update | `guards/check-private/`, `guards/data-guard/` |
| Release flow | Re-runnable patch folders and one deploy line that the owner runs | `workflows/example-patch/`, `docs/06-patch-and-deploy.md` |
| Owner studio | Suggest, approve, publish and undo; AI drafts wait for review like any other | `workflows/suggest-publish/` |
| Owner numbers | Dashboard counts, AI cost estimates, bookkeeping reports with a daily copy, caps inside safe bounds | `owner-tools/numbers/` |
| Evaluation | Retrieval eval in CI, agent tests with a scripted model, blind repeated scoring for judgment tasks | `docs/08-evals.md` |
| Product | The games, the visual tools, the course, My AI, Inkwell and the owner pages, in three looks and three screen sizes | `screenshots/` |

## How the parts fit

```mermaid
flowchart LR
    L([Learner]) --> S[Site<br/>code first]
    L --> A[Own AI app] -->|MCP| CN[Connector<br/>one person, one role]
    S --> G{AI lock<br/>gate, prompt, check}
    G --> M[Small model<br/>capped]
    S --> H[Helper agent<br/>RAG + MCP tools]
    O([Owner]) --> I[Inkwell<br/>suggest, approve, undo]
    O --> N[Owner numbers<br/>dashboard, costs, reports]
    D[Coding agents<br/>with skills] --> P[Patch folder] --> Q[Guards + QA] --> C[One deploy line] --> O
```

## Result

On the private course, the retrieval step puts a passage that answers the question in the top three for
32 of 32 eval questions (hit@1 59 %, MRR 0.78). On the demo course in this repository the same eval gives
hit@3 100 % for 26 questions. Word lookups, exam facts, lesson search and common mistakes are answered by code
at no cost. An open question costs at most about $0.002, and the agent stops at $0.005 per question and $0.25
per day.

## Screenshots

All pictures come from a local preview build of the Swedish site, with made-up learners and made-up numbers.
The connector address is blurred. More pictures and their sizes are listed in `screenshots/README.md`.

**Three looks** (Cypress, the default; Cypress and cream; Terminal window green):

| Cypress | Cypress and cream | Terminal window green |
|---|---|---|
| ![Visual tools in the Cypress look](screenshots/themes/visual-tools-cypress.webp) | ![Visual tools in the Cypress and cream look](screenshots/themes/visual-tools-cypress-cream.webp) | ![Visual tools in the Terminal window green look](screenshots/themes/visual-tools-terminal-green.webp) |

**Visual tools in motion:**

| Word order machine | Verb group machine | Grammar tuner |
|---|---|---|
| ![Word order machine](screenshots/clips/word-order-machine.gif) | ![Verb group machine](screenshots/clips/verb-machine.gif) | ![Grammar tuner](screenshots/clips/grammar-tuner.gif) |

**Desktop:**

| | |
|---|---|
| ![Games](screenshots/desktop/games.webp) Games | ![A statement turned into a question](screenshots/desktop/word-order-question.webp) Grammar practice: a statement turned into a question |
| ![Course](screenshots/desktop/course.webp) Course | ![One lesson](screenshots/desktop/lesson.webp) One lesson |
| ![Word families](screenshots/desktop/word-families.webp) Word families | ![Grammar](screenshots/desktop/grammar.webp) Grammar topics |
| ![My AI](screenshots/desktop/my-ai.webp) My AI | ![Inkwell studio](screenshots/desktop/inkwell-studio.webp) Inkwell owner studio |

**Tablet and phone:**

| | | | |
|---|---|---|---|
| ![Word order on a tablet](screenshots/tablet/word-order.webp) | ![Lesson on a tablet](screenshots/tablet/lesson.webp) | ![Games on a phone](screenshots/phone/games.webp) | ![My AI on a phone](screenshots/phone/my-ai.webp) |

**Owner pages:**

| | |
|---|---|
| ![Owner dashboard](screenshots/owner/owner-dashboard.webp) Dashboard | ![Reports and bookkeeping](screenshots/owner/reports-and-bookkeeping.webp) Reports and bookkeeping |

## Files

```
.
├── README.md                     this page
├── LICENSE                       view only, all rights reserved
├── SECURITY.md                   what is left out and how it was checked
├── THIRD-PARTY-LICENSES.md       packages and tools, with their licenses
├── .github/workflows/ci.yml      tests and the retrieval eval on every push
├── docs/                         ten short pages, one idea each
│   ├── 01-concepts.md            LLM, agent, tool, MCP, RAG, guardrail, skill, eval
│   ├── 02-architecture.md        code first, AI last
│   ├── 03-ai-locks.md            one job, one person, one budget
│   ├── 04-agent-team.md          how agents are briefed and checked
│   ├── 05-skills.md              repeatable jobs for coding agents
│   ├── 06-patch-and-deploy.md    from change to live
│   ├── 07-guards-and-qa.md       checks on every build
│   ├── 08-evals.md               measuring agents
│   ├── 09-cost-control.md        small, capped and mostly free
│   └── 10-owner-tools.md         Inkwell, numbers, My AI
├── agents/
│   ├── helper-agent/             RAG + MCP server + capped agent, Python package with tests and eval
│   ├── teacher-reviewer/         BRIEF.md
│   ├── design-reviewer/          BRIEF.md
│   ├── originality-reviewer/     BRIEF.md (finder and judge)
│   └── fact-checker/             BRIEF.md (checkers and blind scorer)
├── connectors/
│   └── mcp-login-demo/           MCP server with sign-in, roles, plans and per-person data
├── skills/
│   ├── site-patch/               SKILL.md + templates
│   ├── data-safety-check/        SKILL.md
│   └── deploy-command/           SKILL.md
├── guards/
│   ├── ai-lock/                  code gate, locked prompt, answer check
│   ├── check-private/            privacy scan of a build
│   └── data-guard/               learner-data check of an update
├── workflows/
│   ├── example-patch/            a patch that applies to two drifted demo sites
│   └── suggest-publish/          suggest, approve, publish, undo
├── owner-tools/
│   └── numbers/                  dashboard, AI costs, bookkeeping, safe caps
└── screenshots/                  themes/, desktop/, tablet/, phone/, owner/, clips/
```

Every folder has its own `README.md`.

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
cd agents/helper-agent && pip install -e ".[dev]" && pytest -q && civiclang-helper index && civiclang-helper eval
```

The first line runs 52 tests (guards 27, workflows 10, connector 8, owner numbers 7), and the helper agent
has 30 more. The same steps run in CI on every push.

## References

- Model Context Protocol: https://modelcontextprotocol.io
- Claude API and the Python SDK: https://docs.claude.com
- BM25: S. Robertson and H. Zaragoza, *Foundations and Trends in Information Retrieval* **3**, 333 (2009).
- YKI test facts in the demo course: Finnish National Agency for Education, https://www.oph.fi

The third-party packages and their licenses are in `THIRD-PARTY-LICENSES.md`.

## License

View only, all rights reserved. See `LICENSE`.

## Author

Kourosh Hasheminejad
