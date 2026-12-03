#!/usr/bin/env python3
"""Apply this patch to one or more site folders.

    python apply.py <site folder> [<site folder> ...]

Rules:
1. Every edit names an exact anchor that must occur once in its file.
2. If any anchor is missing or not unique in a site, NOTHING is written to that site.
3. A marker in each changed file makes the patch safe to run again.
"""
import sys
from pathlib import Path

MARKER = "v0.1-calm-dont-know"  # the patch name; written into each changed file

# (file, anchor, replacement). The replacement must contain MARKER.
EDITS: list[tuple[str, str, str]] = [
    ("src/feedback.js",
     "if (result === 'dont-know') return { text: 'Wrong.', tone: 'red' };",
     "if (result === 'dont-know') return { text: 'It is totally fine.', tone: 'calm' }; "
     "// v0.1-calm-dont-know (Owner1): not knowing is not a mistake"),
]


def plan(site: Path) -> dict[Path, str] | str:
    """Return the new text of every file, or a reason why this site is left unchanged."""
    out: dict[Path, str] = {}
    for rel, anchor, new in EDITS:
        path = site / rel
        if not path.exists():
            return f"missing file {rel}"
        text = out.get(path, path.read_text(encoding="utf-8"))
        if MARKER in text and new in text:
            continue  # already applied
        n = text.count(anchor)
        if n != 1:
            return f"anchor found {n} times in {rel}"
        out[path] = text.replace(anchor, new, 1)
    return out


def main(sites: list[str]) -> int:
    if not sites:
        print(__doc__)
        return 2
    failed = 0
    for s in sites:
        result = plan(Path(s))
        if isinstance(result, str):
            print(f"{s}: NOT changed ({result})")
            failed += 1
            continue
        for path, text in result.items():
            path.write_text(text, encoding="utf-8")
        print(f"{s}: {len(result)} file(s) changed" if result else f"{s}: already applied")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
