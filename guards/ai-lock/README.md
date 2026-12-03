# AI task lock (teaching version)

**What it is.** Three checks around every AI call, so a feature can only do its one job.

**Why it matters.** Without it, a feedback box becomes a free chatbot, and a model can be talked into saying
things the product should never say.

```mermaid
flowchart LR
    A[Learner text] --> G{1 · gate_input}
    G -- refused --> R[Message to learner<br/>no call, no cost]
    G -- ok --> P[2 · locked_prompt<br/>fixed job + off_task field]
    P --> M[Model]
    M --> C{3 · check_answer}
    C -- off task, links, code,<br/>talk about itself --> R
    C -- ok --> S[Shown, cut to size]
```

| Layer | When | Refuses, for example |
|---|---|---|
| `gate_input` | Before any call | empty or too long text, orders to the AI, code, tags, links, text in the wrong language |
| `locked_prompt` | The call | gives the model one job, marks learner text as data, asks for `{"off_task", "feedback"}` |
| `check_answer` | After the call | bad JSON, `off_task: true`, talk about being an AI, links, code |

The word lists and patterns here are short and invented. The example task uses a made-up language, so it is
not tied to a real course.

## Evals

`evals.json` holds attacks that must be refused, real answers that must get through, and model answers the
check must show or block. `run_evals.py` scores the lock against three gates: attacks refused 100 %, real
answers through at least 95 %, answer check right 100 %. When a case fails, add it to the set first, then
fix the lock. No model, key or network is needed. See [docs/08-evals.md](../../docs/08-evals.md).

```bash
python run_evals.py   # scores and gates
pytest -q             # from this folder, 17 tests (the evals run as a test too)
```
