"""Retrieval eval: does search_course put the right passage near the top?

No AI, no cost: it runs in CI on every push. Each line of the eval file is a
question and the passage ids that answer it (any one counts). Questions whose
expected passages are not in the current index (for example when running on
the small demo course) are skipped and reported.
"""

from __future__ import annotations

import json
from pathlib import Path

from .config import ROOT, Settings
from .knowledge import Knowledge

PASS_HIT_AT_3 = 0.85


def run(settings: Settings, file: Path | None = None, verbose: bool = True) -> bool:
    kb = Knowledge(settings.index_dir)
    rows = [json.loads(l) for l in open(file or ROOT / "evals" / "questions.jsonl", encoding="utf-8") if l.strip()]
    n = hit1 = hit3 = 0
    rr = 0.0
    skipped = 0
    for row in rows:
        expect = [e for e in row["expect"] if e in kb.by_id]
        if not expect:
            skipped += 1
            continue
        ids = [r["id"] for r in kb.search_course(row["q"], k=5)["results"]]
        rank = next((i + 1 for i, x in enumerate(ids) if x in expect), None)
        n += 1
        hit1 += rank == 1
        hit3 += bool(rank and rank <= 3)
        rr += 1 / rank if rank else 0
        if verbose and (not rank or rank > 3):
            print(f"MISS  {row['q']!r}: expected {expect}, got {ids[:3]}")
    if not n:
        print("No eval questions match this index.")
        return False
    h3 = hit3 / n
    print(f"{n} questions ({skipped} skipped): hit@1 {hit1 / n:.0%}, hit@3 {h3:.0%}, MRR {rr / n:.2f} "
          f"(pass mark hit@3 {PASS_HIT_AT_3:.0%})")
    return h3 >= PASS_HIT_AT_3
