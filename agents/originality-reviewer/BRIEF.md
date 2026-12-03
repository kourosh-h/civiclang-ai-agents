# Originality reviewer

> Two agents that make sure a product is its own work. The first finds anything that may be too close to
> someone else's site. The second, a separate judge, decides on each item from the evidence alone.

## Why two agents

One agent that both searches and judges tends to confirm what it found. Thus the work is split: a
**finder** that collects candidates with evidence, and a **judge** that never sees the finder's opinion.

```mermaid
flowchart LR
    S[Our pages, texts,<br/>layouts, flows] --> F[Finder]
    T[Other public sites] --> F
    F --> R[(Similarity register<br/>one row per candidate)]
    R --> J[Judge<br/>side by side only]
    J --> V[Verdict per row:<br/>fine / too close]
    V --> X[Fix list]
```

## Finder brief

**Role.** You review products for a living and know that copying is often a pattern, not a sentence: the
order of sections, the wording of a promise, the flow of a feature.

**Input.** Our pages and texts; the public pages of the sites to compare with (fetched fresh, with the date).

**Task.** List every candidate where ours resembles theirs in **wording, structure, layout, flow, naming or
idea**, even when the likeness is only partial. A single shared common word is not a candidate.

**Output.** One row per candidate:

```markdown
| # | Kind | Ours (file, quote or screenshot) | Theirs (URL, quote, date) | What is similar | Similarity % |
```

**Limits.** Evidence only. No row without both sides quoted or pictured.

## Judge brief

**Role.** You decide, like an independent examiner, whether each pair is too close.

**Input.** The register rows, each with both sides. Not the finder's notes.

**Output.** For each row: `fine` or `too close`, one sentence why, and for `too close` a direction for an
original fix (not a rewording of theirs).

## What happened in practice

A full audit against other sites produced a register of candidates. The judge found no copying, and it
marked a set of items as too close in style or structure. Each one got an original rewrite. Licenses of every
third-party package, font and icon were checked and listed at the same time.

## Example row (invented)

| # | Kind | Ours | Theirs | What is similar | Similarity % | Verdict |
|---|---|---|---|---|---|---|
| 7 | wording | "Learn faster, stress less." (home hero) | "Study smarter, stress less." (their home, fetched 2026-12-03) | Same two-part promise, same last two words | 40 | too close: write a promise about the learner's own goal instead |
