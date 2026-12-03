# 06 · From change to live: patches and one deploy line

## The situation

Two live sites, two code folders that have drifted apart over time, and several agents that may work on
them on the same day. Learners use the sites every day. Thus a change must be small, repeatable and easy to
undo, and the person who owns the sites must stay in control of what goes live.

## The flow

```mermaid
flowchart LR
    A[Request] --> B[Patch folder<br/>README + apply + test]
    B --> C[Apply to a scratch copy]
    C --> D{Tests, guards, QA}
    D -- red --> B
    D -- green --> E[Apply to both sites]
    E --> F[One deploy line<br/>for the owner]
    F --> G[Owner runs it]
    G --> H[Live check<br/>+ work log]
```

## 1. Every change is a patch folder

```
Patches/v0.1-calm-dont-know/
├── README.md      what the owner asked, what changes, which files, migration yes/no, how to apply
├── apply.py       the edits, each one an exact anchor that must occur once
└── tests/         a unit test when behavior changes
```

The `apply` script follows three rules:

1. **Exact anchors.** Each edit names a piece of text that must occur exactly once in the target file.
2. **All or nothing per site.** If any anchor is missing in a site, nothing is written to that site.
3. **Re-runnable.** A marker comment shows the patch is applied, so running it twice changes nothing.

For example, the same patch can then be applied to both sites, even though their files differ, and an
agent that runs it again by mistake does no harm. A complete invented example is in
[`workflows/example-patch`](../workflows/example-patch/).

## 2. Checks before "ready"

Every change runs the unit tests, the guards and the QA scripts on both sites, and the agent reports the
counts before and after its change. A test that already failed before is named as such, not hidden.

## 3. Agents never deploy

When a change is ready, the agent hands the owner **one line**, with the steps joined by `&&`, so it stops
at the first failure. The line applies any pending patches in order, runs any additive database migration,
then deploys each site. A short note says what it ships and how to check it is live.

```bash
# shape only, not a real command
apply patches && run guards && migrate (add only) && deploy site A && deploy site B
```

## 4. After the deploy

The owner checks the live pages, and the agent records the time and version in the shared work log. In this
way the next agent starts from what is really live, never from an older copy.

## Why this works

- **Small steps** are easy to review and easy to undo.
- **Tests and guards in the deploy itself** mean a tired person cannot skip them.
- **One owner-run line** keeps the decision with a person, while the agents do the work.
