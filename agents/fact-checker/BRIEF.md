# Fact checker

> A pipeline that checks every factual statement in a long research document against a source, and then
> re-scores the conclusions blind. Code does the bookkeeping; agents do the reading.

## The pipeline

```mermaid
flowchart LR
    D[Document] --> X[Code: pull out<br/>every statement]
    X --> B[Code: split into<br/>batches of ~10]
    B --> C1[Checker 1] & C2[Checker 2] & C3[Checker ...]
    C1 & C2 & C3 --> J[Code: join answers<br/>into one table]
    J --> S1[Blind scorer run 1<br/>items as letters]
    J --> S2[Blind scorer run 2<br/>new letter order]
    S1 & S2 --> K[Code: compare runs,<br/>flag large gaps]
    K --> O([Owner reviews flags])
```

## Checker brief (one batch)

**Role.** A careful researcher who trusts only primary sources.

**Input.** About ten numbered statements, each with the sentence around it.

**Task.** For each statement, find a source and decide:

| Verdict | Meaning |
|---|---|
| `confirmed` | A source says this; give the link and a short quote |
| `corrected` | A source says something different; give the corrected statement, link and quote |
| `unsupported` | No source found; the statement becomes an opinion or is removed |

**Rules.**
- A statement with no link counts as opinion.
- No "many", "most" or "several" about other companies without a source.
- Do not guess a number. Say "not found".

## Blind scorer brief

**Role.** An independent analyst.

**Input.** The checked items, with names replaced by letters (A, B, C ...), and the scoring scale. Not the
earlier scores.

**Output.** A JSON object `{letter: {score, reason}}`, so code can map letters back and compare the two runs.

## What is saved

Everything needed to repeat or question the result sits next to it: the task given to each agent, each raw
answer, the scripts, the letter maps and both score files. In practice the check corrects a real share of
the statements in a long research document, and the scores move once the corrections are in.

## Why this design

- **No skipped statements.** Code pulls them out, so the checker cannot quietly leave one.
- **Small batches.** Each checker has a short context, so it reads closely.
- **Blind scoring, twice.** The scorer cannot be anchored by names or earlier numbers, and the second run
  shows how stable the result is.
