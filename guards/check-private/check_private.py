"""Privacy guard: a teaching version.

Runs at the end of a build and stops it if anything private would be served.
Everything it looks for comes from a config file, so the same code works for
any project. The config in this folder is invented for the example; the
production guard uses its own, private config.

    python check_private.py <built folder> [--config privacy.example.json]

Exit code 0 = clean, 1 = something must not ship.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

TEXT_EXT = {".html", ".js", ".mjs", ".css", ".json", ".txt", ".md", ".xml", ".svg"}


def load_config(path: Path) -> dict:
    cfg = json.loads(path.read_text(encoding="utf-8"))
    cfg["_marks"] = [re.compile(p, re.I) for p in cfg.get("blocked_patterns", [])]
    names = [re.escape(n) for n in cfg.get("private_names", [])]
    cfg["_names"] = re.compile(r"\b(" + "|".join(names) + r")\b", re.I) if names else None
    words = [re.escape(w) for w in cfg.get("allowed_only_on", {}).get("words", [])]
    cfg["_limited"] = re.compile(r"\b(" + "|".join(words) + r")\b", re.I) if words else None
    return cfg


def scan(root: Path, cfg: dict) -> list[str]:
    problems: list[str] = []
    credit = cfg.get("creator_credit", "")
    limited_pages = cfg.get("allowed_only_on", {}).get("files", [])
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        if any(fnmatch.fnmatch(path.name.lower(), pat) for pat in cfg.get("blocked_files", [])):
            problems.append(f"{rel}: this file must never be served")
            continue
        if path.suffix.lower() not in TEXT_EXT:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for rx in cfg["_marks"]:
            if rx.search(text):
                problems.append(f"{rel}: blocked text matches /{rx.pattern}/")
        if cfg["_names"] and cfg["_names"].search(text.replace(credit, "") if credit else text):
            problems.append(f"{rel}: a private name outside the creator credit")
        if cfg["_limited"] and cfg["_limited"].search(text) and not any(fnmatch.fnmatch(rel, f) for f in limited_pages):
            problems.append(f"{rel}: a word that is allowed only on {', '.join(limited_pages)}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--config", type=Path, default=Path(__file__).with_name("privacy.example.json"))
    args = ap.parse_args()
    problems = scan(args.folder, load_config(args.config))
    for p in problems:
        print("BLOCKED", p)
    print("clean" if not problems else f"{len(problems)} problem(s): the build stops here")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
