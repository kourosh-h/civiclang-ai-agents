"""Learner-data guard: a teaching version.

Learner progress, notes and word lists point at stable ids: lesson ids, card
ids and browser storage keys. If a content update removes such an id or reuses
it for something else, saved progress is lost or, worse, attached to the
wrong lesson. This guard compares the ids in the new content with a saved
snapshot and stops the deploy on any loss or change of meaning.

It also checks database migrations: they may only add.

    python data_guard.py snapshot <content.json> <snapshot.json>   # after a reviewed release
    python data_guard.py check    <content.json> <snapshot.json>   # in every test and deploy

The data format here is invented for the example.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def ids_of(content: dict) -> dict[str, str]:
    """Every id learner data can point to, with a short fingerprint of what it means."""
    out: dict[str, str] = {}
    for lesson in content.get("lessons", []):
        out[f"lesson:{lesson['id']}"] = lesson.get("title", "")
        for card in lesson.get("cards", []):
            out[f"card:{card['id']}"] = card.get("front", "")
    for key in content.get("storage_keys", []):
        out[f"storage:{key}"] = key
    return out


def check(content: dict, snapshot: dict[str, str]) -> list[str]:
    now = ids_of(content)
    problems = [f"removed: {k}" for k in snapshot if k not in now]
    problems += [f"meaning changed: {k} ({snapshot[k]!r} -> {now[k]!r})"
                 for k in snapshot if k in now and _norm(now[k]) != _norm(snapshot[k])]
    return problems


_DESTRUCTIVE = re.compile(r"\b(drop\s+(table|column)|rename\s+(to|column)|delete\s+from|truncate|alter\s+table\s+\w+\s+drop)\b", re.I)


def check_migration(sql: str) -> list[str]:
    """Migrations may only add tables, columns or indexes."""
    return [f"not additive: {m.group(0)}" for m in _DESTRUCTIVE.finditer(sql)]


def _norm(s: str) -> str:
    return " ".join(s.lower().split())


def main(argv: list[str]) -> int:
    if len(argv) != 4 or argv[1] not in {"snapshot", "check"}:
        print(__doc__)
        return 2
    content = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
    snap = Path(argv[3])
    if argv[1] == "snapshot":
        snap.write_text(json.dumps(ids_of(content), ensure_ascii=False, indent=1), encoding="utf-8")
        print("snapshot saved")
        return 0
    problems = check(content, json.loads(snap.read_text(encoding="utf-8")))
    for p in problems:
        print("STOP", p)
    print("learner data safe" if not problems else "deploy stopped: fix the content, never the snapshot")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
