"""The course knowledge base and the tool functions on top of it.

This module has no MCP and no model code. Each public method is one tool:
it takes plain arguments and returns a plain dict, so it is easy to test and
the MCP server (mcp_server.py) is only a thin wrapper around it.
"""

from __future__ import annotations

import difflib
import json
import re
from functools import cached_property
from pathlib import Path

from .retrieval import BM25Index
from .text import fold, normalise, shorten, words

KINDS = ("lesson", "unit", "rule", "basics", "exam", "guide", "writing", "speaking",
         "tip", "phrases", "mistakes", "model")
EXAM_PARTS = ("overview", "reading", "writing", "listening", "speaking", "dates", "levels")

_SUBJECTS = {"jag", "du", "han", "hon", "hen", "vi", "ni", "de", "dom", "man", "det", "den"}
# Words and phrases that often start a Swedish main clause and push the verb
# before the subject (verb-second rule). Kept short on purpose: every entry must
# be safe, so the checker does not raise false alarms.
_FRONTS = (
    "i dag", "idag", "i går", "igår", "i morgon", "imorgon", "i kväll", "ikväll", "nu", "sedan", "sen",
    "då", "därför", "ofta", "alltid", "ibland", "aldrig", "tyvärr", "dessutom", "på helgerna", "på helgen",
    "i helgen", "på morgonen", "på kvällen", "på kvällarna", "efter jobbet", "förra veckan", "nästa vecka",
    "i finland", "i sverige", "hemma", "här", "där", "till slut", "först", "sist", "kanske",
)
_SUBORDINATORS = ("när", "om", "eftersom", "innan", "medan", "fast", "även om", "efter att", "trots att")
_HELPERS_NO_ATT = ("kan", "måste", "ska", "får", "bör", "kunde", "skulle", "måste")


class Knowledge:
    def __init__(self, index_dir: Path, max_result_chars: int = 2500):
        self.index_dir = Path(index_dir)
        self.max_result_chars = max_result_chars
        if not (self.index_dir / "chunks.jsonl").exists():
            raise FileNotFoundError(
                f"No index in {self.index_dir}. Build it first: civiclang-helper index --content <folder>"
            )
        self.chunks = self._read("chunks")
        self.by_id = {c["id"]: c for c in self.chunks}
        self.lessons = self._read("lessons")
        self.words_list = self._read("words")
        self.mistakes = self._read("mistakes")
        self.meta = json.loads((self.index_dir / "meta.json").read_text(encoding="utf-8"))

    def _read(self, name: str) -> list[dict]:
        path = self.index_dir / f"{name}.jsonl"
        if not path.exists():
            return []
        with open(path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    @cached_property
    def index(self) -> BM25Index:
        return BM25Index(self.chunks)

    @cached_property
    def lesson_index(self) -> BM25Index:
        return BM25Index([{"id": l["id"], "title": l["title"] + " " + l.get("title_sv", ""),
                           "text": l.get("intro", "") + " " + l.get("unit_title", "")} for l in self.lessons])

    # ----------------------------------------------------------- helpers

    def _passage(self, c: dict, score: float | None = None, chars: int = 600) -> dict:
        out = {"id": c["id"], "kind": c["kind"], "title": c["title"], "text": shorten(c["text"], chars)}
        if score is not None:
            out["score"] = score
        return out

    def _cap(self, result: dict) -> dict:
        """Keep every tool result under the size limit by trimming long text fields."""
        while len(json.dumps(result, ensure_ascii=False)) > self.max_result_chars:
            longest = max(_text_fields(result), key=lambda ref: len(ref[0][ref[1]]), default=None)
            if not longest or len(longest[0][longest[1]]) < 80:
                break
            obj, key = longest
            obj[key] = shorten(obj[key], int(len(obj[key]) * 0.7))
        return result

    # -------------------------------------------------------------- tools

    def search_course(self, query: str, kind: str | None = None, k: int = 5) -> dict:
        """Keyword search over all course passages."""
        kinds = {kind} if kind else None
        hits = self.index.search(query, k=max(1, min(k, 8)), kinds=kinds)
        return self._cap({"query": query, "results": [self._passage(self.by_id[h.id], h.score) for h in hits]})

    def get_passage(self, passage_id: str) -> dict:
        c = self.by_id.get(passage_id)
        if not c:
            return {"error": f"No passage with id {passage_id!r}."}
        return self._cap(self._passage(c, chars=self.max_result_chars - 200) | {"meta": c.get("meta", {})})

    def explain_rule(self, topic: str) -> dict:
        """A grammar rule by id (G01) or by name ('verb second', 'en or ett')."""
        rule = None
        m = re.fullmatch(r"\s*g(\d{1,2})\s*", topic or "", re.IGNORECASE)
        if m:
            rule = self.by_id.get(f"rule:G{int(m.group(1)):02d}")
        if not rule:
            hits = self.index.search(topic, k=1, kinds={"rule"})
            rule = self.by_id[hits[0].id] if hits else None
        if not rule:
            hits = self.index.search(topic, k=2, kinds={"basics", "lesson"})
            return self._cap({"found": False, "topic": topic,
                              "related": [self._passage(self.by_id[h.id], h.score, 400) for h in hits]})
        rid = rule["meta"].get("rule_id", "")
        lines = rule["text"].split("\n")
        examples = [l.removeprefix("Example: ") for l in lines if l.startswith("Example: ")][:3]
        mistakes = [l.removeprefix("Mistake: ") for l in lines if l.startswith("Mistake: ")][:2]
        body = [l for l in lines if not l.startswith(("Example: ", "Mistake: "))]
        taught = [l for l in self.lessons if rid and rid in l.get("rules", [])]
        if not taught:
            taught = [next(l for l in self.lessons if l["id"] == h.id)
                      for h in self.lesson_index.search(rule["title"], k=2)]
        return self._cap({
            "found": True, "id": rule["id"], "title": rule["title"], "title_sv": rule["meta"].get("title_sv", ""),
            "explanation": "\n".join(body), "examples": examples, "common_mistakes": mistakes,
            "taught_in": [_lesson_ref(l) for l in taught[:3]],
        })

    def find_lesson(self, topic: str, k: int = 3) -> dict:
        """Which course lessons teach a topic, in course order."""
        hits = self.lesson_index.search(topic, k=max(1, min(k, 6)))
        by_id = {l["id"]: l for l in self.lessons}
        found = sorted((by_id[h.id] for h in hits), key=lambda l: l["order"])
        return self._cap({"topic": topic, "lessons": [_lesson_ref(l) | {"intro": shorten(l["intro"], 220)}
                                                       for l in found]})

    def exam_format(self, part: str = "overview") -> dict:
        """Facts about the YKI intermediate Swedish test, with sources and the date they were checked."""
        part = (part or "overview").strip().lower()
        if part not in EXAM_PARTS:
            return {"error": f"part must be one of: {', '.join(EXAM_PARTS)}"}
        c = self.by_id.get(f"exam:{part}")
        if not c:
            return {"error": f"No exam facts for {part!r} in this index."}
        meta = c.get("meta", {})
        return self._cap({"part": part, "title": c["title"], "facts": c["text"],
                          "checked": meta.get("checked", ""), "sources": meta.get("sources", [])[:3],
                          "note": "Facts change. Check the official OPH pages before registering."})

    def lookup_word(self, word: str) -> dict:
        """A Swedish or English word: meaning, forms and an example sentence."""
        q = normalise(word)
        q_bare = re.sub(r"^(en|ett|att|a|an|to|the)\s+", "", q)

        def keys(w: dict) -> tuple[str, str]:
            sv = re.sub(r"^(en|ett|att)\s+", "", normalise(w["sv"]))
            en = re.sub(r"^(a|an|to|the)\s+", "", normalise(w["en"].split("(")[0].split(",")[0]))
            return sv, en

        exact = [w for w in self.words_list if q_bare in keys(w)]
        if not exact:
            exact = [w for w in self.words_list if fold(q_bare) == fold(keys(w)[0])]
        how = "exact"
        if not exact:
            vocab = {keys(w)[0]: w for w in self.words_list}
            close = difflib.get_close_matches(q_bare, list(vocab), n=3, cutoff=0.8)
            exact = [vocab[c] for c in close]
            how = "close match" if exact else "not found"
        return self._cap({"word": word, "match": how,
                          "entries": [{k: w[k] for k in ("sv", "en", "pos", "forms", "ex_sv", "ex_en", "deck") if w.get(k)}
                                      for w in exact[:3]]})

    def check_sentence(self, sentence: str) -> dict:
        """Rule-based check for the most common learner mistakes. No AI: it
        matches the course's mistake bank and a few word-order patterns."""
        text = normalise(sentence)
        findings: list[dict] = []
        # 1. Known mistakes from the course, matched by similarity
        best, best_ratio = None, 0.0
        for m in self.mistakes:
            r = difflib.SequenceMatcher(None, text, normalise(m["wrong"])).ratio()
            if r > best_ratio:
                best, best_ratio = m, r
        if best and best_ratio >= 0.9:
            findings.append({"type": "known mistake", "similar_to": best["wrong"], "fix": best["right"], "why": best["why"],
                             "rule": best.get("rule") or best.get("category", ""), "source": best["source"]})
        # 2. Verb second: front phrase + subject, e.g. "Idag jag går"
        w = words(text)
        joined = " ".join(w)
        for front in sorted(_FRONTS, key=len, reverse=True):
            if joined.startswith(front + " "):
                rest = joined[len(front) + 1:].split()
                if rest and rest[0] in _SUBJECTS and len(rest) > 1 and rest[1] not in _SUBJECTS:
                    findings.append({"type": "word order (V2)", "rule": "G01",
                                     "why": f"After '{front}' at the start, the verb comes before the subject: "
                                            f"'{front.capitalize()} {rest[1]} {rest[0]} …'."})
                break
        # 3. Verb second after a starting clause: "När jag kom hem, jag åt"
        m = re.match(rf"^({'|'.join(_SUBORDINATORS)}) [^,]+, ({'|'.join(_SUBJECTS)}) (\w+)", text)
        if m:
            findings.append({"type": "word order (V2)", "rule": "G01",
                             "why": f"A clause at the start counts as place 1, so the verb comes next: "
                                    f"'…, {m.group(3)} {m.group(2)} …'."})
        # 4. 'inte' after the verb inside an att/som/eftersom clause
        m = re.search(r"\b(att|som|eftersom|för att|om|när) (jag|du|han|hon|vi|ni|de|man|det) (\w+) inte\b", text)
        if m and m.group(3) not in _SUBJECTS:
            findings.append({"type": "word order (bisats)", "rule": "G03",
                             "why": f"In a clause after '{m.group(1)}', inte comes before the verb: "
                                    f"'{m.group(1)} {m.group(2)} inte {m.group(3)}'."})
        # 5. Helper verb + att + infinitive: "jag kan att simma"
        m = re.search(rf"\b({'|'.join(_HELPERS_NO_ATT)}|vill) att (\w+a)\b", text)
        if m and m.group(2) not in _SUBJECTS and m.group(2) not in {"alla", "andra", "många"}:
            findings.append({"type": "helper verb", "rule": "G06",
                             "why": f"No att after '{m.group(1)}': '{m.group(1)} {m.group(2)}'."})
        return {"sentence": sentence, "findings": findings,
                "ok": not findings,
                "note": "This check is rule-based and catches common patterns only. No findings does not "
                        "prove the sentence is correct."}

    def course_map(self) -> dict:
        units: dict[str, dict] = {}
        for l in self.lessons:
            u = units.setdefault(l["unit"], {"unit": l["unit"], "title": l["unit_title"],
                                             "phase": l.get("phase_title", ""), "lessons": 0})
            u["lessons"] += 1
        return {"units": list(units.values()), "total_lessons": len(self.lessons), "index": self.meta}


def _lesson_ref(l: dict) -> dict:
    return {"id": l["id"], "title": l["title"], "unit": f"{l['unit']} {l['unit_title']}",
            "phase": l.get("phase_title", ""), "position": f"lesson {l['order']} of {l.get('total', '?')}"}


def _text_fields(obj, parent=None, key=None):
    """(container, key) pairs for every string inside a nested dict/list."""
    if isinstance(obj, str) and parent is not None:
        yield (parent, key)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _text_fields(v, obj, k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _text_fields(v, obj, i)
