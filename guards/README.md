# Guards (teaching versions)

> These are small, working models of the three guards that protect CivicLang. They use **invented** word
> lists, configs and data. The real guards, their rules and their limits stay private, so this folder
> cannot help anyone get around them.

| Guard | Question it answers | Files | Explained in |
|---|---|---|---|
| [ai-lock](ai-lock/) | Is the AI still doing its one job? | `ai_lock.py`, `test_ai_lock.py` | [docs/03-ai-locks.md](../docs/03-ai-locks.md) |
| [check-private](check-private/) | Would the build serve anything private? | `check_private.py`, `privacy.example.json`, test | [docs/07-guards-and-qa.md](../docs/07-guards-and-qa.md) |
| [data-guard](data-guard/) | Would this update lose or mix up learners' data? | `data_guard.py`, test | [docs/07-guards-and-qa.md](../docs/07-guards-and-qa.md) |

```bash
pip install pytest
pytest -q guards        # 27 tests
```

## How they fit together

```mermaid
flowchart LR
    subgraph Build and deploy
      T[Unit tests] --> DG[data-guard] --> B[Build] --> CP[check-private] --> D[Deploy]
    end
    subgraph Every AI request
      I[Input] --> L1[gate] --> M[Model] --> L3[answer check] --> O[Shown]
    end
```

A red guard stops the line. The fix is always in the change, never in the guard's snapshot or lists.
