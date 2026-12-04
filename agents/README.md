# Agents

One agent and four agent briefs, each with one job. The helper agent is code you can run. The four agent briefs
have no code of their own: each is the exact instructions given to a model, with a short example of the output
on invented material.

| Name | Type | Job | Read |
|---|---|---|---|
| [helper-agent](helper-agent/) | Python package: RAG + MCP server + capped agent loop | Answer learners' questions from the course, with sources, mostly without AI | [README](helper-agent/README.md), [plain-English version](helper-agent/docs/how-it-works.md) |
| [teacher-reviewer](teacher-reviewer/) | Agent brief | Judge whether a course teaches well | [BRIEF.md](teacher-reviewer/BRIEF.md) |
| [design-reviewer](design-reviewer/) | Agent brief | Check every page on phone and desktop, compare two sites | [BRIEF.md](design-reviewer/BRIEF.md) |
| [originality-reviewer](originality-reviewer/) | Agent brief | Find anything too close to someone else's work | [BRIEF.md](originality-reviewer/BRIEF.md) |
| [fact-checker](fact-checker/) | Agent brief + method | Check every factual statement against a source | [BRIEF.md](fact-checker/BRIEF.md) |

## The shape every brief follows

1. **Role.** Who the agent is, in one paragraph, with real experience in the field.
2. **Reader.** Who the work is for.
3. **Input.** Exactly which files it gets.
4. **Standards.** What "good" means, as a numbered list.
5. **Output.** A fixed format, so code can check and compare it.
6. **Limits.** What it must not do.

How the briefs are used, and how their results are checked, is described in
[docs/04-agent-team.md](../docs/04-agent-team.md).

## How the agents are used

```mermaid
flowchart LR
    W[Work to check] --> B[Brief<br/>role, input, rules, output format]
    B --> A1[Agent 1] & A2[Agent 2] & A3[Agent ...]
    A1 & A2 & A3 --> C[Code joins the answers<br/>into one table]
    C --> J[Separate judge or<br/>blind second run]
    J --> O([Owner decides])
```
