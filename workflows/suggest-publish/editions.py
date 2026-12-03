"""Suggest, approve, publish and undo: a teaching version of the owner studio's edit flow.

Content changes never go live on their own. An editor (or an AI helper acting
for an editor) can only suggest. An owner approves, and approval publishes a
new edition. Undo never deletes: it publishes the earlier text again as one
more edition, so the full history stays.

The roles, names and data here are invented for the example.
"""

from __future__ import annotations

from dataclasses import dataclass, field

ROLES = ("viewer", "editor", "owner")


class NotAllowed(Exception):
    pass


@dataclass(frozen=True)
class Edition:
    number: int
    key: str
    text: str
    by: str
    note: str


@dataclass
class Suggestion:
    id: int
    key: str
    text: str
    by: str
    source: str  # "person" or "ai"
    status: str = "waiting"  # waiting, published, declined


@dataclass
class Studio:
    live: dict[str, str]
    roles: dict[str, str]
    editions: list[Edition] = field(default_factory=list)
    suggestions: list[Suggestion] = field(default_factory=list)
    max_text_chars: int = 2000

    def _need(self, who: str, role: str) -> None:
        if ROLES.index(self.roles.get(who, "viewer")) < ROLES.index(role):
            raise NotAllowed(f"{who} needs the {role} role")

    def suggest(self, who: str, key: str, text: str, source: str = "person") -> Suggestion:
        self._need(who, "editor")
        if key not in self.live:
            raise KeyError(f"no text called {key!r}")
        if not text.strip() or len(text) > self.max_text_chars:
            raise ValueError("empty or too long")
        s = Suggestion(len(self.suggestions) + 1, key, text, who, source)
        self.suggestions.append(s)
        return s

    def approve(self, who: str, suggestion_id: int) -> Edition:
        self._need(who, "owner")
        s = self.suggestions[suggestion_id - 1]
        if s.status != "waiting":
            raise ValueError("already handled")
        s.status = "published"
        return self._publish(s.key, s.text, who, f"approved suggestion {s.id} ({s.source})")

    def decline(self, who: str, suggestion_id: int) -> None:
        self._need(who, "owner")
        self.suggestions[suggestion_id - 1].status = "declined"

    def undo(self, who: str, edition_number: int) -> Edition:
        """Put back the text that was live before this edition, as a new edition."""
        self._need(who, "owner")
        target = self.editions[edition_number - 1]
        earlier = [e for e in self.editions[: edition_number - 1] if e.key == target.key]
        text = earlier[-1].text if earlier else self._first_text[target.key]
        return self._publish(target.key, text, who, f"undo of edition {edition_number}")

    def _publish(self, key: str, text: str, who: str, note: str) -> Edition:
        if not hasattr(self, "_first_text"):
            self._first_text = dict(self.live)
        self._first_text.setdefault(key, self.live[key])
        e = Edition(len(self.editions) + 1, key, text, who, note)
        self.editions.append(e)
        self.live[key] = text
        return e
