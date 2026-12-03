"""BM25 keyword retrieval over course chunks.

Why BM25 and not embeddings: the course is small (hundreds of passages),
learners search with exact terms ("V2", "insändare", "en or ett"), and BM25
runs offline with zero cost and no extra service. The interface is a single
`search()` method, so an embedding or hybrid retriever can replace it later
without touching the MCP server or the agent.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from .text import tokens

TITLE_WEIGHT = 3  # title words count three times: titles are short and precise


@dataclass(frozen=True)
class Hit:
    id: str
    score: float


class BM25Index:
    def __init__(self, docs: list[dict], k1: float = 1.4, b: float = 0.75):
        self.k1, self.b = k1, b
        self.ids: list[str] = []
        self.kinds: list[str] = []
        self.tf: list[Counter] = []
        self.lengths: list[int] = []
        df: Counter = Counter()
        for d in docs:
            toks = tokens(d.get("title", "")) * TITLE_WEIGHT + tokens(d.get("text", ""))
            counts = Counter(toks)
            self.ids.append(d["id"])
            self.kinds.append(d.get("kind", ""))
            self.tf.append(counts)
            self.lengths.append(len(toks))
            df.update(counts.keys())
        n = max(len(docs), 1)
        self.avg_len = (sum(self.lengths) / n) or 1.0
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, k: int = 5, kinds: set[str] | None = None) -> list[Hit]:
        q = list(dict.fromkeys(tokens(query)))  # unique, order kept
        if not q:
            return []
        scored: list[Hit] = []
        for i, counts in enumerate(self.tf):
            if kinds and self.kinds[i] not in kinds:
                continue
            score = 0.0
            norm = self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg_len)
            for t in q:
                f = counts.get(t)
                if f:
                    score += self.idf[t] * f * (self.k1 + 1) / (f + norm)
            if score > 0:
                scored.append(Hit(self.ids[i], round(score, 3)))
        scored.sort(key=lambda h: (-h.score, h.id))
        return scored[:k]
