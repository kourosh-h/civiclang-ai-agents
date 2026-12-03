"""Turn a course file into a search index.

Input: one JSON file in the demo format of this repository (see
scripts/make_demo_course.py, which writes data/demo/demo-course.json).
Output: an index folder with four JSON Lines files:

  chunks.jsonl    searchable passages (lessons, rules, test facts, tips, ...)
  lessons.jsonl   the course map in teaching order (for find_lesson)
  words.jsonl     the word list with forms and examples (for lookup_word)
  mistakes.jsonl  known learner mistakes with the fix (for check_sentence)
  meta.json       counts, build time and a hash of the source file

Each section of the file has its own small builder, and a missing section is
skipped. A course in another format needs only its own reader that returns the
same passages.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any, Iterable

MAX_CHUNK_CHARS = 2400  # hard cap per stored passage; queries trim further
COURSE_FILE = "demo-course.json"


def clean(text: str) -> str:
    return re.sub(r"[ \t]+", " ", str(text or "")).strip()


def chunk(cid: str, kind: str, title: str, parts: Iterable[str], **meta: Any) -> dict:
    text = "\n".join(clean(p) for p in parts if p)
    return {"id": cid, "kind": kind, "title": clean(title), "text": text[:MAX_CHUNK_CHARS], "meta": meta}


# ---------------------------------------------------------------- builders

def build_course(data: dict) -> tuple[list[dict], list[dict]]:
    chunks, lessons = [], []
    unit_phase = {u: p["id"] for p in data.get("phases", []) for u in p.get("units", [])}
    phase_title = {p["id"]: p.get("title", p["id"]) for p in data.get("phases", [])}
    order = 0
    for unit in data.get("units", []):
        uid, utitle = unit["id"], unit.get("title", unit["id"])
        phase = unit_phase.get(uid, "")
        chunks.append(chunk(f"unit:{uid}", "unit", f"Unit {uid}: {utitle}",
                            ["In this unit you learn to:"] + [f"- {g}" for g in unit.get("goals", [])],
                            unit=uid, phase=phase))
        for les in unit.get("lessons", []):
            order += 1
            lid = les["id"]
            meta = {"unit": uid, "unit_title": utitle, "phase": phase, "phase_title": phase_title.get(phase, ""),
                    "order": order, "rules": les.get("rules", [])}
            chunks.append(chunk(f"lesson:{lid}", "lesson", les.get("title", lid),
                                [les.get("title_target", ""), les.get("summary", ""), les.get("task", "")], **meta))
            lessons.append({"id": lid, "title": les.get("title", lid), "title_sv": les.get("title_target", ""),
                            "intro": les.get("summary", ""), **meta})
    for les in lessons:
        les["total"] = order
    return chunks, lessons


def build_rules(rules: list[dict]) -> tuple[list[dict], list[dict]]:
    chunks, mistakes = [], []
    for r in rules:
        parts = [r.get("title_target", ""), r.get("why", ""), r.get("rule", "")]
        if r.get("pattern"):
            parts.append(f"Pattern: {r['pattern']}")
        parts += [f"Example: {t} = {e}" for t, e in r.get("examples", [])[:6]]
        for wrong, right, why in r.get("mistakes", [])[:4]:
            parts.append(f"Mistake: {wrong} → {right} ({why})")
            mistakes.append({"wrong": wrong, "right": right, "why": why, "rule": r["id"], "source": f"rule:{r['id']}"})
        chunks.append(chunk(f"rule:{r['id']}", "rule", r.get("title", r["id"]), parts,
                            rule_id=r["id"], title_sv=r.get("title_target", "")))
    return chunks, mistakes


def build_test_facts(facts: dict) -> list[dict]:
    meta = {"checked": facts.get("checked", ""), "sources": [s[1] for s in facts.get("sources", [])]}
    chunks = [chunk("exam:overview", "exam", "The test: overview", facts.get("overview", []), part="overview", **meta)]
    for key, p in facts.get("parts", {}).items():
        chunks.append(chunk(f"exam:{key}", "exam", f"{p.get('name', key)} test ({p.get('name_target', '')}): tasks and time",
                            [f"How long it takes: about {p.get('minutes')} minutes.", p.get("tasks", "")],
                            part=key, minutes=p.get("minutes"), **meta))
    for key in ("dates", "levels"):
        if facts.get(key):
            chunks.append(chunk(f"exam:{key}", "exam", f"The test: {key}", facts[key], part=key, **meta))
    return chunks


def build_texts(items: list[dict], kind: str, prefix: str) -> list[dict]:
    """Guides, writing templates, speaking plans and tips: an id, a title and lines of text."""
    return [chunk(f"{prefix}:{t['id']}", kind, t.get("title", t["id"]), t.get("lines", [])) for t in items]


def build_mistake_groups(items: list[list[str]]) -> tuple[list[dict], list[dict]]:
    groups: dict[str, list[str]] = {}
    mistakes = []
    for group, wrong, right, why in items:
        groups.setdefault(group, []).append(f"{wrong} → {right} ({why})")
        mistakes.append({"wrong": wrong, "right": right, "why": why, "rule": group, "source": f"writing:errors-{group}"})
    chunks = [chunk(f"writing:errors-{g}", "mistakes", f"Common mistakes: {g}", lines) for g, lines in groups.items()]
    return chunks, mistakes


def build_phrases(items: list[dict]) -> list[dict]:
    return [chunk(f"writing:{p['id']}", "phrases", f"Phrases: {p.get('title')}",
                  [f"{t} = {e}" for t, e in p.get("items", [])]) for p in items]


def build_models(items: list[dict]) -> list[dict]:
    return [chunk(f"model:{m['id']}", "model", f"Model text: {m.get('title')}", [m.get("target", ""), m.get("en", "")])
            for m in items]


def build_words(items: list[dict]) -> list[dict]:
    return [{"sv": w.get("target", ""), "en": w.get("en", ""), "pos": w.get("pos", ""), "forms": w.get("forms", {}),
             "ex_sv": w.get("example", ""), "ex_en": w.get("example_en", ""), "deck": w.get("deck", ""), "related": ""}
            for w in items]


# ------------------------------------------------------------------ build

def build_index(content_dir: Path, out_dir: Path) -> dict:
    content_dir, out_dir = Path(content_dir), Path(out_dir)
    source = content_dir / COURSE_FILE
    if not source.is_file():
        raise FileNotFoundError(f"course file not found: {source}")
    data = json.loads(source.read_text(encoding="utf-8"))

    chunks, lessons = build_course(data)
    c, mistakes = build_rules(data.get("rules", []))
    chunks += c
    chunks += build_test_facts(data.get("test_facts", {}))
    chunks += build_texts(data.get("guides", []), "guide", "guide")
    chunks += build_texts(data.get("writing", []), "writing", "writing")
    chunks += build_texts(data.get("speaking", []), "speaking", "speaking")
    for group in data.get("tips", []):
        chunks += build_texts(group.get("items", []), group.get("kind", "tip"), group["prefix"])
    c, m = build_mistake_groups(data.get("mistakes", []))
    chunks += c
    mistakes += m
    chunks += build_phrases(data.get("phrases", []))
    chunks += build_models(data.get("models", []))
    words = build_words(data.get("words", []))

    chunks = [c for c in chunks if c["text"].strip()]
    seen: set[str] = set()
    for c in chunks:  # ids must be unique: the agent cites them
        base, i = c["id"], 2
        while c["id"] in seen:
            c["id"] = f"{base}~{i}"
            i += 1
        seen.add(c["id"])

    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in (("chunks", chunks), ("lessons", lessons), ("words", words), ("mistakes", mistakes)):
        with open(out_dir / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    meta = {
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest()[:16],
        "counts": {"chunks": len(chunks), "lessons": len(lessons), "words": len(words), "mistakes": len(mistakes)},
        "kinds": sorted({c["kind"] for c in chunks}),
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta
