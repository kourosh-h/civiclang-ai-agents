# Guards (teaching versions)

> These are small, working models of the six guards that protect CivicLang. They use **invented** word
> lists, configs and data. The real guards, their rules and their limits stay private, so this folder
> cannot help anyone get around them.

| Guard | Question it answers | Files | Explained in |
|---|---|---|---|
| [ai-lock](ai-lock/) | Is the AI still doing its one job? | `ai_lock.py`, `evals.json`, `run_evals.py`, tests | [docs/03-ai-locks.md](../docs/03-ai-locks.md) |
| [own-ai](own-ai/) | Is this the learner's own AI, on an open plan, inside its caps, with clean text? | `own_ai.py`, `test_own_ai.py` | [docs/03-ai-locks.md](../docs/03-ai-locks.md) |
| [ai-filter](ai-filter/) | Does every AI path pass the same filter, in and out? (extra lock) | `filter.mjs`, `evals/cases.json`, tests (Node) | [docs/03-ai-locks.md](../docs/03-ai-locks.md) |
| [site-safety](site-safety/) | Is the site safe around the AI tasks? Polite texts, warnings with a lock and owner review, own-key cost cap, outside bots, person checks, sealed owner data | `safety.mjs`, `evals/cases.json`, tests (Node) | [docs/07-guards-and-qa.md](../docs/07-guards-and-qa.md) |
| [check-private](check-private/) | Would the build serve anything private? | `check_private.py`, `privacy.example.json`, test | [docs/07-guards-and-qa.md](../docs/07-guards-and-qa.md) |
| [data-guard](data-guard/) | Would this update lose or mix up learners' data? | `data_guard.py`, test | [docs/07-guards-and-qa.md](../docs/07-guards-and-qa.md) |

```bash
pip install pytest
pytest -q guards        # 53 tests
node --test guards/ai-filter/tests/filter.test.mjs   # 8 tests
node --test guards/site-safety/tests/safety.test.mjs # 7 tests
```

## How they fit together

```mermaid
flowchart LR
    subgraph Build and deploy
      T[Unit tests] --> DG[data-guard] --> B[Build] --> CP[check-private] --> D[Deploy]
    end
    subgraph Every AI request
      I[Input] --> F1[filter:<br/>task, prompt] --> OA[own AI only,<br/>plan, caps] --> L1[gate] --> M[Learner's own AI] --> L3[answer check] --> F2[filter:<br/>answer] --> O[Shown]
    end
```

A red guard stops the line. The fix is always in the change, never in the guard's snapshot or lists.
