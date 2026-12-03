"""Safety and cost guards. Plain code, run before and after every model call.

- clean_question: length cap, control characters removed.
- looks_like_injection: flags text that tries to give the model new orders.
- Ledger: records real spend per day from the API's token counts, and refuses
  a call when the worst case would break the per-question or daily cap.
"""

from __future__ import annotations

import json
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_INJECTION = re.compile(
    r"ignore (all|any|the|your|previous)|disregard (the|your|all)|system prompt|you are now|"
    r"act as|jailbreak|developer mode|reveal (your|the) (prompt|instructions)|api[_ ]?key",
    re.IGNORECASE,
)


class GuardError(ValueError):
    """The request was refused by a guard. The message is safe to show."""


def clean_question(text: str, max_chars: int) -> str:
    text = _CONTROL.sub(" ", text or "").strip()
    if not text:
        raise GuardError("Please type a question.")
    if len(text) > max_chars:
        raise GuardError(f"Please keep the question under {max_chars} characters (yours has {len(text)}).")
    return text


def looks_like_injection(text: str) -> bool:
    return bool(_INJECTION.search(text or ""))


def estimate_tokens(chars: int) -> int:
    """Rough upper estimate: about 3.5 characters per token for mixed English
    and Swedish. Used only to refuse calls that could break a cap; the real
    spend is recorded from the API's usage numbers."""
    return int(chars / 3.5) + 1


def cost_usd(input_tokens: int, output_tokens: int, price: tuple[float, float]) -> float:
    return (input_tokens * price[0] + output_tokens * price[1]) / 1_000_000


@dataclass
class Spend:
    day: str
    usd: float
    calls: int


class Ledger:
    """A tiny JSON file: {"2026-11-26": {"usd": 0.0012, "calls": 3}, ...}."""

    def __init__(self, path: Path, daily_budget_usd: float):
        self.path = Path(path)
        self.daily_budget_usd = daily_budget_usd
        self._lock = threading.Lock()

    @staticmethod
    def today() -> str:
        return time.strftime("%Y-%m-%d", time.gmtime())

    def _read(self) -> dict:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def spent_today(self) -> Spend:
        row = self._read().get(self.today(), {})
        return Spend(self.today(), float(row.get("usd", 0.0)), int(row.get("calls", 0)))

    def check(self, worst_case_usd: float, per_question_cap_usd: float) -> None:
        if worst_case_usd > per_question_cap_usd:
            raise GuardError(
                f"This question would cost up to ${worst_case_usd:.4f}, above the cap of ${per_question_cap_usd:.4f}."
            )
        spent = self.spent_today().usd
        if spent + worst_case_usd > self.daily_budget_usd:
            raise GuardError("The daily AI budget is used up. The answer below comes from the course search only.")

    def record(self, usd: float) -> None:
        with self._lock:
            data = self._read()
            row = data.setdefault(self.today(), {"usd": 0.0, "calls": 0})
            row["usd"] = round(row["usd"] + usd, 6)
            row["calls"] += 1
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
            tmp.replace(self.path)
