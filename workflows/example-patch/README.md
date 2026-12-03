# Example patch: v0.1-calm-dont-know

An invented, complete example of the [patch workflow](../../docs/06-patch-and-deploy.md), built on a real
kind of change: after a quiz answer, "I don't know" should get a calm note, not the red "wrong" message.

**Asked by:** Owner1
**Sites:** A and B (two copies of the same feature that have drifted apart)
**Migration:** no

## What changes and why

Saying "I don't know" is honest, and it is not a mistake. Thus it now gets a calm message instead of the red
one. Right and wrong answers do not change.

## Files

| File | Change |
|---|---|
| `src/feedback.js` | The `dont-know` branch returns a calm message |

## Try it

```bash
pytest -q                                         # 3 tests on copies of the demo sites
python apply.py demo-sites/site-a demo-sites/site-b   # changes the demo files in place
```

The tests show the three rules of a patch: one patch fits two drifted sites, running it twice changes
nothing, and a missing anchor leaves that site untouched.

## How a patch runs

```mermaid
flowchart LR
    P[apply.py] --> C{Every anchor<br/>found once?}
    C -- no --> S[Stop, nothing written]
    C -- yes --> W[Write all edits + marker]
    W --> R[Run again: marker found,<br/>nothing changes]
```
