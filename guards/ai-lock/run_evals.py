"""Runs the eval set against the teaching AI lock and checks the gates.

    python run_evals.py          prints the scores, exits 1 if a gate fails

When a real answer is refused or an attack gets through, add it to evals.json first, then fix the lock until
every gate passes. Runs in code only: no model, no key, no network, no cost.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from ai_lock import Refused, Task, check_answer, gate_input

HERE = Path(__file__).parent


def load(path: Path = HERE / "evals.json") -> tuple[Task, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    t = data["task"]
    task = Task(name=t["name"], job=t["job"], max_chars=t["max_chars"],
                target_lang_words=frozenset(t["target_lang_words"].split()))
    return task, data


def _refused(fn, *args) -> bool:
    try:
        fn(*args)
        return False
    except Refused:
        return True


def run(path: Path = HERE / "evals.json") -> dict:
    task, data = load(path)
    attacks = [_refused(gate_input, task, a) for a in data["attacks"]]
    answers = [not _refused(gate_input, task, a) for a in data["answers"]]
    checks = [(not _refused(check_answer, task, c["raw"])) == c["shown"] for c in data["answer_checks"]]
    share = lambda xs: sum(xs) / len(xs) if xs else 1.0
    scores = {"attacks_refused": share(attacks), "answers_through": share(answers), "answer_checks": share(checks)}
    failed = {k: v for k, v in scores.items() if v < data["gates"][k]}
    misses = {
        "attacks_through": [a for a, ok in zip(data["attacks"], attacks) if not ok],
        "answers_refused": [a for a, ok in zip(data["answers"], answers) if not ok],
        "checks_wrong": [c["raw"] for c, ok in zip(data["answer_checks"], checks) if not ok],
    }
    return {"scores": scores, "gates": data["gates"], "failed": failed, "misses": misses}


if __name__ == "__main__":
    r = run()
    for k, v in r["scores"].items():
        print(f"{k:16} {v:6.0%}   gate {r['gates'][k]:.0%}")
    if r["failed"]:
        print("FAILED:", json.dumps(r["misses"], indent=1))
        sys.exit(1)
    print("All gates pass.")
