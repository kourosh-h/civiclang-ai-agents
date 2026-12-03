# 05 · Skills: repeatable jobs for coding agents

## What a skill is

A skill is a folder with a `SKILL.md` file and, if needed, small scripts. The file starts with a name and a
one-line description. An agent sees only that line until a task matches it, and then it loads the full
steps.

```
skills/deploy-command/
└── SKILL.md        ← name + one-line "use when" description, then the exact steps
```

## Why skills

Many agent sessions work on the same project, often at the same time. Without skills, each session must be
told the rules again, and each one does the job slightly differently. With skills:

- **The same job is done the same way**, for example every deploy note has the same shape.
- **Prompts stay short**, since the steps load only when needed.
- **Rules live in one place**, so a change to a rule reaches every agent at once.

## The skills in this repository

| Skill | Use when | Guarantees |
|---|---|---|
| [`site-patch`](../skills/site-patch/) | Changing code on a live site | Each change is a re-runnable patch folder with exact anchors, a README and a test |
| [`data-safety-check`](../skills/data-safety-check/) | Before calling any change ready | Learner data, AI locks, privacy and QA are checked, and every result is reported |
| [`deploy-command`](../skills/deploy-command/) | A change is ready to go live | The agent never deploys; the owner gets one line that stops at the first failure |

These are public versions. The private ones hold real paths, real commands and real rules.

## How the skills work together

```mermaid
sequenceDiagram
    participant A as Agent
    participant P as site-patch
    participant S as data-safety-check
    participant D as deploy-command
    participant O as Owner
    A->>P: build the change as a patch folder
    A->>S: run guards, tests, QA
    S-->>A: all results (red stops here)
    A->>D: build the one deploy line
    D-->>O: line + what it ships + how to check
    O->>O: runs the line
```

## Writing a good skill

- **The description decides everything.** It must say *when* to use the skill, in the words a task would use.
- **Steps, not essays.** Numbered steps, exact commands, a checklist at the end.
- **Say what to report.** For example, "report pass and fail counts, and compare with the counts before".
- **Keep the forbidden things explicit.** For example, "never edit the guard's snapshot to make it pass".
