"""Own-AI guard: a teaching version.

The platform runs no AI of its own. The only AI that works with it is the
learner's own: a ready prompt for their own AI chat, their own API key in
their browser, or a connector in their own AI app. This module shows the four
locks around that design:

    platform_ai_on(settings)      1. no AI on the platform's account unless switched on twice
    assert_own_open(person)       2. own AI only for a paid plan or a trial, with a confirmed email
    CapCounter.take(person, way)  3. caps per minute, hour, day and month, counted before the work
    clean_ai_text(text)           4. AI text is untrusted: cleaned before it is saved
    shareable(word, source)          and words from a learner's own AI never reach the shared list

Every number, word list and pattern here is invented for the example. The
production guard uses its own, private values.
"""

from __future__ import annotations

import re
import time
import unicodedata
from dataclasses import dataclass, field
from typing import Callable, Mapping


class Refused(Exception):
    """The request is not allowed. `reason` is safe to show; `status` is the HTTP code a server would send."""

    def __init__(self, reason: str, status: int = 403, **info):
        super().__init__(reason)
        self.reason = reason
        self.status = status
        self.info = info


# ---------------------------------------------------------------- 1. no AI on the platform's account

def platform_ai_on(settings: Mapping[str, str]) -> bool:
    """The platform's own AI path runs only when it is switched on AND the global off switch is not set.

    The safe state is the default: an empty or missing setting means off.
    """
    return settings.get("hosted_model") == "allowed" and settings.get("models_disabled") != "yes"


def assert_platform_ai(settings: Mapping[str, str]) -> None:
    """Call this before any request that would use the platform's own model key."""
    if not platform_ai_on(settings):
        raise Refused("The platform runs no AI of its own. Use your own AI from the My AI page.", 403)


# ---------------------------------------------------------------- 2. who may use their own AI

@dataclass(frozen=True)
class Person:
    id: str
    plan: str             # "free", "pass" or "trial"
    email_confirmed: bool


OWN_AI_PLANS = frozenset({"pass", "trial"})


def assert_own_open(person: Person | None) -> None:
    """Every way in (key, chat, connector, pasted answers, photos) calls this first."""
    if person is None:
        raise Refused("Sign in to use your own AI.", 401)
    if not person.email_confirmed:
        raise Refused("Confirm your email first.", 403, code="verify")
    if person.plan not in OWN_AI_PLANS:
        raise Refused("Your own AI works with a pass or a trial.", 403, code="own_locked")


# ---------------------------------------------------------------- 3. caps

@dataclass(frozen=True)
class Cap:
    """A default and the safe range a setting must stay in."""
    default: int
    low: int
    high: int

    def value(self, setting: str | int | None) -> int:
        try:
            n = round(float(setting))  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return self.default
        return min(self.high, max(self.low, n))


# Invented demo numbers. A setting can move a cap only inside its range.
CAPS: dict[str, dict[str, Cap]] = {
    "own":       {"minute": Cap(3, 1, 10), "day": Cap(20, 1, 50), "month": Cap(300, 1, 1000)},
    "connector": {"minute": Cap(10, 1, 30), "hour": Cap(80, 1, 200), "day": Cap(300, 1, 800), "month": Cap(3000, 1, 9000)},
    "paste":     {"minute": Cap(3, 1, 10), "day": Cap(15, 1, 50), "month": Cap(200, 1, 1000)},
}
PERIOD_SECONDS = {"minute": 60, "hour": 3600, "day": 86400, "month": 2592000}


@dataclass
class CapCounter:
    """Counts each use of a way in, per person and per period.

    `take` counts the longest period first, each one only while it is under its limit, and gives the
    counted periods back when one is full, so a refused request does not count. In a database each step
    is one atomic statement ("add one where the count is under the limit"), so requests sent at the same
    time cannot all pass a check made before any of them counted. It runs before the work, so a task that
    fails or never comes back still counts. Nobody is exempt: the owner's own account is counted too.
    """
    settings: Mapping[str, str] = field(default_factory=dict)
    clock: Callable[[], float] = time.time
    counts: dict[tuple[str, str, str, int], int] = field(default_factory=dict)

    def caps(self, way: str) -> dict[str, int]:
        if way not in CAPS:
            raise KeyError(way)
        return {p: c.value(self.settings.get(f"limit.{way}.{p}")) for p, c in CAPS[way].items()}

    def _window(self, period: str) -> int:
        return int(self.clock() // PERIOD_SECONDS[period])

    def take(self, person: Person, way: str) -> None:
        caps = self.caps(way)
        longest_first = sorted(caps, key=lambda p: -PERIOD_SECONDS[p])
        counted = []
        for period in longest_first:
            k = (way, period, person.id, self._window(period))
            if self.counts.get(k, 0) >= caps[period]:  # in a database: one "add one where n < limit" statement
                for done in counted:
                    self.counts[done] -= 1
                raise Refused(f"You have reached the {period} limit for this. It protects your AI account from "
                              f"unexpected costs.", 429, cap=way, period=period, limit=caps[period])
            self.counts[k] = self.counts.get(k, 0) + 1
            counted.append(k)

    def usage(self, person: Person, way: str) -> dict[str, dict[str, int]]:
        """What the person used and their limit in each period, for a 'Your AI use' card."""
        caps = self.caps(way)
        return {p: {"used": self.counts.get((way, p, person.id, self._window(p)), 0), "limit": caps[p]} for p in caps}


# ---------------------------------------------------------------- 4. AI text is untrusted

# Invented, deliberately short lists. Real lists are longer and private.
_ORDERS = re.compile(r"\b(ignore (all|the|previous)|system prompt|you are now|new instructions|developer mode)\b", re.I)
_LINK = re.compile(r"(https?://|www\.|\b[a-z0-9-]+\.(com|net|org|io)\b)", re.I)
_CODE = re.compile(r"(<\s*/?\s*[a-z][^>]*>|```|\bjavascript:|\bon[a-z]+\s*=)", re.I)
_HIDDEN = {"Cc", "Cf", "Co", "Cs"}  # control, format (zero-width, direction marks), private use, surrogates


def strip_hidden(text: str) -> str:
    """Drops characters a person cannot see but a model or a page would read. Keeps line breaks and tabs."""
    return "".join(ch for ch in str(text) if ch in "\n\t" or unicodedata.category(ch) not in _HIDDEN)


def unsafe_ai_text(text: str) -> bool:
    return bool(_ORDERS.search(text) or _LINK.search(text) or _CODE.search(text))


def clean_ai_text(text: str, max_chars: int = 500) -> str | None:
    """A field from an AI answer, ready to save: hidden characters gone, cut to size, or None if unsafe."""
    t = strip_hidden(text).strip()[:max_chars]
    if not t or unsafe_ai_text(t):
        return None
    return t


SHARED_SOURCES = frozenset({"course", "editor"})


def shareable(word: str, source: str) -> bool:
    """May this word reach the list every learner sees?

    Only words from the course or an editor. A word that came from a learner's own AI stays in that
    learner's own list: one learner's AI could otherwise put text in front of every other learner.
    """
    return source in SHARED_SOURCES and clean_ai_text(word, 60) is not None
