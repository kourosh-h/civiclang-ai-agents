# 02 · Architecture: code first, AI last

## The short version

CivicLang is one platform with two sites (Swedish and Finnish), deployed in a private beta. The platform is split into parts that
never mix, and AI sits at the edge of it, not in the middle. In other words, the product works fully with
AI switched off. AI adds feedback and convenience on top.

```mermaid
flowchart TB
    subgraph Platform
      E[Engines<br/>lesson player, quizzes, games,<br/>visual tools, text checker]
      S[Schema<br/>versioned description<br/>of all content]
      P[Content packs<br/>one per course]
      X[Plug-ins<br/>language helpers:<br/>checkers, splitters, voices]
    end
    O[Owner studio<br/>Inkwell] --> P
    P --> E
    S -.validates.-> P
    X --> E
    E --> L([Learner])
    AI[AI tasks<br/>locked, capped, optional] -. only where code cannot .-> E
```

## The four parts

| Part | What it is | Who changes it |
|---|---|---|
| **Engines** | Code that shows and scores one kind of card or tool | Developers only |
| **Schema** | A versioned description of every piece of content | Developers, always with a converter from the old version |
| **Content packs** | All teaching material, as data that follows the schema | Owners, in the Inkwell studio |
| **Plug-ins** | Optional helpers for one language or subject | Developers; owners switch them on or off |

The rule is simple: **engines never contain content, and content never contains code.** As a result a new
course is new content plus a template, not new code. The same idea lets the platform teach other subjects
later, or turn a long document into a course.

## Where AI is used, and where it is not

The choice follows one question: *does this job need language understanding, or does it have one exact
answer?*

| Job | Done by | Why |
|---|---|---|
| Word meaning, word forms | Code (word tables) | One exact answer already exists |
| Is this word order wrong? | Code (rule patterns, a spell checker plug-in) | Common mistakes follow patterns |
| Which lesson teaches this? | Code (search) | The course map is data |
| Exam facts | Code (curated facts with sources and a checked date) | Facts must not be invented |
| Feedback on a free text | The learner's own AI, locked task | Needs judgment about meaning |
| A spoken answer turned into text | Browser speech recognition | Stays on the learner's device |
| Reading a photo of a book page | Model, on the learner's own AI account | Needs vision; the learner pays their own usage |

For instance, more than half of the "AI features" a learner sees are, in fact, plain code. This keeps costs
near zero and the answers predictable.

## Whose AI runs

1. **Site AI: switched off.** The platform can run AI tasks on its own account, but on the live sites this
   path is locked in code. It runs only when two settings both allow it, and the live settings never do.
   In this way no learner request can spend the owner's AI account.
2. **My AI: the only AI in use.** A learner with a pass or a trial uses their own AI account in one of three
   ways: a ready prompt for their own AI chat, their own API key in their browser, or an MCP connector in
   their own AI app. The learner pays their own usage, CivicLang never sees the key, and every task keeps
   the same task lock, scope and caps.

```mermaid
flowchart LR
    T[Learner text] --> G[Gate] --> C[Code checks] --> K[Caps] --> P[Task package]
    P --> A[Own chat<br/>prompt, answer pasted back]
    P --> B[Own key<br/>cost warning, browser calls the AI]
    P --> M[Connector<br/>own AI app calls the tools]
    A & B & M --> X[Answer check<br/>untrusted text cleaned] --> S[Saved to the learner's own account]
```

The [AI locks](03-ai-locks.md) page explains how this is kept safe.

## Why this design

- **Reliability.** The core works with AI off, so an outage or a price change upstream cannot break learning.
- **Cost.** Code is free to run. AI is used only where it adds something.
- **Security.** Fewer AI paths mean fewer places to attack, and each path is small enough to review.
- **Reuse.** Clean parts make it possible to sell the platform to other course owners without giving them
  the core code.
