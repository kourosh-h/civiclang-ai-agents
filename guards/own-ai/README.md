# Own-AI guard (teaching version)

**What it is.** Four locks for a platform that runs no AI of its own, where the only AI is the learner's own:
a ready prompt for their own AI chat, their own API key, or a connector in their own AI app.

**Why it matters.** The learner pays for every call. A loop, a fault or an attack must never run up their
bill, never spend the platform owner's AI account, and never put one learner's AI text in front of others.

```mermaid
flowchart LR
    R[Request] --> P{1 · platform_ai_on}
    P -- platform key --> X[Refused: no AI of our own]
    P -- learner's own AI --> O{2 · assert_own_open}
    O -- free, unconfirmed,<br/>signed out --> X2[Refused]
    O -- pass or trial --> K{3 · CapCounter.take}
    K -- a period is full --> X3[429, nothing counted]
    K -- ok, counted --> W[Task runs on the learner's AI]
    W --> T{4 · clean_ai_text}
    T -- orders, links, code --> D[Dropped]
    T -- clean --> S[Saved to the learner's own list<br/>never to the shared list]
```

| Lock | Function | Refuses, for example |
|---|---|---|
| No AI on the platform's account | `platform_ai_on`, `assert_platform_ai` | any call unless two settings both allow it |
| Who may use it | `assert_own_open` | signed out (401), email not confirmed, free plan (403) |
| Caps | `CapCounter.take`, `CapCounter.usage` | the next call once a minute, hour, day or month is full (429) |
| Untrusted AI text | `clean_ai_text`, `strip_hidden`, `shareable` | orders to an AI, links, tags, hidden characters; own-AI words in the shared list |

Caps read every period first and refuse without counting, then count every period. A setting can move a cap
only inside its safe range, so a typo cannot remove a limit. All numbers, words and patterns here are
invented; the production guard uses its own, private values.

The parts that live in the learner's browser (the cost warning before a key is saved, the pop-up before every
task on a key, the second count on the device) are described in [docs/03-ai-locks.md](../../docs/03-ai-locks.md).

```bash
pytest -q        # from this folder, 24 tests
```
