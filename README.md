# CivicLang AI agents

CivicLang is a web platform that prepares adults in Finland for the YKI language test and the citizenship
test. Two sites are live, one for Swedish and one for Finnish. This repository shows the AI engineering of the
platform: a retrieval agent with an MCP server, four reviewer agents, a connector with sign-in and roles, the skills that
coding agents follow, the locks on every AI path, the owner tools, and the checks that run before a change
goes live. The rule behind all of it is short:
code does all the work it can first, and a model gets only the part that needs language understanding, with a
fixed job, a fixed budget and a check on its answer. The site code, the course and all learner data are private;
the guards here are teaching versions with invented rules, and the helper agent runs on an invented demo course.

![The Today page of the Swedish site, in a local preview with made-up data](screenshots/clips/today.gif)

How the product was built, from idea to live sites, is in [`STORY.md`](STORY.md).

## What the repository shows

| Skill | How it is done here | Where |
|---|---|---|
| **MCP server** | Seven read-only tools over the course index, served over stdio to any MCP client | [`agents/helper-agent/`](agents/helper-agent/) |
| **MCP connector with sign-in** | Identity from a hashed token, read again on every call; role and plan checks, data scoped to one person, capped calls and writes; a new password signs out every app; the app's identity is checked from its own web address | [`connectors/mcp-login-demo/`](connectors/mcp-login-demo/) |
| **RAG** | BM25 retrieval over course passages, answers must cite them, a citation check after the model | [`agents/helper-agent/`](agents/helper-agent/), [`docs/01-concepts.md`](docs/01-concepts.md) |
| **Tool calling** | A small model may call the MCP tools, at most two rounds, inside a cost cap | [`agents/helper-agent/`](agents/helper-agent/) |
| **Multi-agent reviews** | Teacher, design, originality (finder and separate judge) and fact-check pipelines with fixed output formats | [`agents/`](agents/), [`docs/04-agent-team.md`](docs/04-agent-team.md) |
| **Bring your own AI** | The learner's own AI account is the only AI path (own chat with the answer pasted back, own key, or connector): open only for a pass or trial, capped per minute to month, its text treated as untrusted and checked field by field | [`guards/own-ai/`](guards/own-ai/), [`docs/03-ai-locks.md`](docs/03-ai-locks.md) |
| **AI filter (extra lock)** | One independent layer every AI path must pass, in and out: requests that try to pull data out are refused, prompts are role-locked and capped, answers keep only the asked fields, tool calls see only the caller's rows, secrets are masked | [`guards/ai-filter/`](guards/ai-filter/), [`docs/03-ai-locks.md`](docs/03-ai-locks.md) |
| **Site safety** | Offensive texts blocked with warnings, a lock after three and an owner review; a monthly cost cap on the learner's own key; outside AI crawlers refused; random person checks that never interrupt a task; owner reports sealed with AES-GCM | [`guards/site-safety/`](guards/site-safety/), [`docs/07-guards-and-qa.md`](docs/07-guards-and-qa.md) |
| **Identity and role locks** | Owner, editor, learner and viewer rights; every AI path has one job, one person and one budget | [`guards/ai-lock/`](guards/ai-lock/), [`docs/03-ai-locks.md`](docs/03-ai-locks.md) |
| **Guards** | A privacy scan of every build and a learner-data check of every update | [`guards/`](guards/), [`docs/07-guards-and-qa.md`](docs/07-guards-and-qa.md) |
| **Evals** | Retrieval eval and AI lock evals with gates in CI, agent tests with a scripted model, blind repeated scoring for judgment tasks | [`agents/helper-agent/evals/`](agents/helper-agent/evals/), [`guards/ai-lock/`](guards/ai-lock/), [`docs/08-evals.md`](docs/08-evals.md) |
| **Cost control** | Code answers first; per-question and per-day caps; owner caps only inside bounds set in code | [`docs/09-cost-control.md`](docs/09-cost-control.md), [`owner-tools/numbers/`](owner-tools/numbers/) |
| **Prototype to production** | Re-runnable patch folders, checks on two live sites, one deploy line run by the owner | [`workflows/example-patch/`](workflows/example-patch/), [`docs/06-patch-and-deploy.md`](docs/06-patch-and-deploy.md) |
| **Skills for coding agents** | Site patch, safety check and deploy line, loaded when a task matches | [`skills/`](skills/), [`docs/05-skills.md`](docs/05-skills.md) |
| **Owner tools** | Inkwell suggest, approve, publish and undo; dashboard, AI costs and bookkeeping reports | [`workflows/suggest-publish/`](workflows/suggest-publish/), [`owner-tools/`](owner-tools/) |
| **Inkwell, online and on the Mac** | One editor in two forms: inside the live sites, and a Mac app with review before save, a locked backup before every save and the owner's own AI | [`docs/11-inkwell.md`](docs/11-inkwell.md) |

Each folder has its own README with a short diagram.

## How the parts fit

```mermaid
flowchart LR
    L([Learner]) --> S[Site<br/>code first]
    L --> A[Own AI app] -->|MCP| CN[Connector<br/>one person, one role]
    S --> G{AI lock<br/>gate, prompt, check,<br/>plan, caps}
    G --> M[Learner's own AI<br/>key or connector]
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

All pictures come from local builds of the Swedish site, with made-up learners and made-up numbers.
The connector address is blurred. More pictures and their sizes are listed in `screenshots/README.md`.

**Three looks** (Cypress and cream, the default; Cypress; Terminal window green). The Automatic look switches between the first two for day and night.

| Cypress and cream | Cypress | Terminal window green |
|---|---|---|
| ![Visual tools in the Cypress and cream look](screenshots/themes/visual-tools-cypress-cream.webp) | ![Visual tools in the Cypress look](screenshots/themes/visual-tools-cypress.webp) | ![Visual tools in the Terminal window green look](screenshots/themes/visual-tools-terminal-green.webp) |
| ![The root page in the Cypress and cream look](screenshots/clips/root-page-cypress-cream.gif) The root page, in motion | | |

**The course in motion:**

| Course | One lesson: see and try, play, use it |
|---|---|
| ![Course](screenshots/clips/course.gif) | ![Lesson](screenshots/clips/lesson.gif) |

**Visual tools in motion:**

| Word order machine | Verb group machine | Grammar tuner |
|---|---|---|
| ![Word order machine](screenshots/clips/word-order-machine.gif) | ![Verb group machine](screenshots/clips/verb-machine.gif) | ![Grammar tuner](screenshots/clips/grammar-tuner.gif) |

**My AI: the learner's own AI, the only AI path.** CivicLang runs no AI of its own. A learner with a pass or the
trial picks one of three ways: a prompt for their own AI chat with the answer pasted back, their own key kept in the
browser, or the connector inside their own Claude. The site does the code checks first, sends a locked prompt with
hard limits, and checks every field of the answer before it shows anything. These pictures come from a local copy of
the site code with a demo learner; the AI answers are written for the demo.

![My sentences with My AI, in motion](screenshots/clips/my-sentences-with-my-ai.gif)

| | |
|---|---|
| ![Ask in my chat](screenshots/my-ai/ways-ask-in-my-chat.webp) Way 1: ask in my own AI chat | ![My own AI key](screenshots/my-ai/ways-own-key.webp) Way 2: my own AI key, with the cost warning |
| ![CivicLang in your Claude](screenshots/my-ai/ways-connector.webp) Way 3: CivicLang inside my own Claude (connector) | ![Choose your AI for this task](screenshots/my-ai/popup-choose-your-ai.webp) The pop-up when an AI task starts |
| ![Connector steps in the pop-up](screenshots/my-ai/popup-connector.webp) Connector steps, right in the pop-up | ![Two steps](screenshots/my-ai/popup-two-steps.webp) Two steps: send the prompt, paste the answer back |
| ![Paste the answer back](screenshots/my-ai/popup-paste-answer-back.webp) The answer box pasted back from the chat | ![Built-in checker](screenshots/my-ai/sentences-built-in-checker.webp) My sentences: the built-in checker first, step by step |
| ![Result from your AI](screenshots/my-ai/sentences-your-ai-result.webp) The checked answer, labelled "Analysed by your AI" | ![How it is built](screenshots/my-ai/sentences-how-it-is-built.webp) The sentence taken apart, with the grammar rules to practise |
| ![Words and other ways to say it](screenshots/my-ai/sentences-words-and-other-ways.webp) New words go to Memorize; other ways to say it | ![Ask the teacher](screenshots/my-ai/teacher-answer.webp) Ask the teacher, answered by the learner's own AI |

**Desktop:**

| | |
|---|---|
| ![Games](screenshots/desktop/games.webp) Games | ![A statement turned into a question](screenshots/desktop/word-order-question.webp) Grammar practice: a statement turned into a question |
| ![Today](screenshots/desktop/today.webp) Today | ![Course](screenshots/desktop/course.webp) Course |
| ![Course units](screenshots/desktop/course-unit-list.webp) Course units and lessons | ![One lesson](screenshots/desktop/lesson.webp) One lesson: see and try |
| ![Lesson game step](screenshots/desktop/lesson-step-2.webp) Lesson step 2: play | ![Lesson use step](screenshots/desktop/lesson-step-3.webp) Lesson step 3: use it |
| ![Word families](screenshots/desktop/word-families.webp) Word families | ![Grammar](screenshots/desktop/grammar.webp) Grammar topics |
| ![My AI](screenshots/desktop/my-ai.webp) My AI | ![Inkwell studio](screenshots/desktop/inkwell-studio.webp) Inkwell owner studio |

**Tablet and phone:**

| | | | |
|---|---|---|---|
| ![Word order on a tablet](screenshots/tablet/word-order.webp) | ![Lesson on a tablet](screenshots/tablet/lesson.webp) | ![Games on a phone](screenshots/phone/games.webp) | ![My AI on a phone](screenshots/phone/my-ai.webp) |
| ![Today on a phone](screenshots/phone/today.webp) | ![Course on a phone](screenshots/phone/course.webp) | ![Lesson on a phone](screenshots/phone/lesson.webp) | ![Word order question on a phone](screenshots/phone/word-order-question.webp) |

**Owner pages:**

| | |
|---|---|
| ![Owner dashboard](screenshots/owner/owner-dashboard.webp) Dashboard | ![Reports and bookkeeping](screenshots/owner/reports-and-bookkeeping.webp) Reports and bookkeeping |

**Inkwell owner studio** (the change history shows invented demo entries):

| | |
|---|---|
| ![Editing the words on a page](screenshots/inkwell/edit-words-on-the-page.webp) Edit any text right on the page | ![Editing words in motion](screenshots/clips/inkwell-edit-words.gif) The same, in motion |
| ![LaTeX pasted into the editor](screenshots/inkwell/latex-paste.webp) Paste LaTeX | ![LaTeX converted, with the live preview](screenshots/inkwell/latex-converted.webp) Converted, with the live preview |
| ![Lesson editor](screenshots/inkwell/lesson-editor.webp) Lesson editor | ![Citizenship unit editor](screenshots/inkwell/citizenship-editor.webp) Citizenship unit editor |
| ![Site pages and e-mails](screenshots/inkwell/site-pages.webp) Every site page, legal page and e-mail | ![Root page texts](screenshots/inkwell/root-page-texts.webp) Root page texts |
| ![Changes, suggestions and undo](screenshots/inkwell/changes-and-undo.webp) Change tracking: suggestions, editions, undo | ![Studio team and roles](screenshots/inkwell/team-and-roles.webp) Team, roles and the activity log |
| ![Import](screenshots/inkwell/import.webp) Import Word, LaTeX, Markdown or text | ![Course plan](screenshots/inkwell/course-plan.webp) Course plan |
| ![Site designer](screenshots/desktop/inkwell-designer.webp) Site designer: menu, pages, sections | ![Studio home](screenshots/desktop/inkwell-studio.webp) Studio home and search |

**Inkwell for Mac** (version 1.0.0; a test copy of the sites, invented edits and a demo AI answer). The same
editor as a desktop app: it edits the course and page files on the Mac, keeps a locked backup before every
save, and never puts anything online. Features and rules are in [`docs/11-inkwell.md`](docs/11-inkwell.md).

| | |
|---|---|
| ![Choose a site](screenshots/inkwell-mac/choose-a-site.webp) Choose a site: only course files and site pages open | ![Edit texts with My AI](screenshots/inkwell-mac/edit-texts-with-my-ai.webp) A page as a list of its texts, with the My AI panel |
| ![Review before save](screenshots/inkwell-mac/review-before-save.webp) Review before save: every change, old and new | ![Saved with a locked backup](screenshots/inkwell-mac/saved-with-locked-backup.webp) Saved, with a locked backup first |
| ![History and backups](screenshots/inkwell-mac/history-and-backups.webp) History: open, compare or use an earlier version | ![Search everything](screenshots/inkwell-mac/search-everything.webp) One search over every lesson, word and page |
| ![Settings](screenshots/inkwell-mac/settings.webp) Settings: folders, and My AI by Mac login, own key or off | |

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
│   ├── teacher-reviewer/         BRIEF.md
│   ├── design-reviewer/          BRIEF.md
│   ├── originality-reviewer/     BRIEF.md (finder and judge)
│   └── fact-checker/             BRIEF.md (checkers and blind scorer)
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
| Inkwell for Mac | Swift with AppKit and WebKit; macOS 13 or newer | Swift 5, app 1.0.0 |
| AI filter and site safety tests | Node.js test runner (`node --test`), no packages | 22.23.5 (CI 22) |
| Screenshots | Node.js, Playwright with Chromium, Pillow, FFmpeg | 22.23.5, 1.63.0, 13.0.0, 6.1.1 |
| Documentation | Claude Opus 5.5 | 5.5 |

The runtime, framework, database and hosting versions of the live sites are left out on purpose, since a
version list of a live system tells an attacker which known issues to try.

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

## Author

Kourosh Hasheminejad

## Documentation

The documentation in this repository was written with Claude Opus 5.5 (Anthropic) and reviewed by the author.
