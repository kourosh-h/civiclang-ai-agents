"""All limits in one place. Every limit is a hard limit enforced in code.

Override with environment variables (see .env.example), never by editing
the code at run time.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Prices in USD per million tokens (input, output), prompts up to 100K tokens.
# Check https://www.anthropic.com/pricing before relying on them.
PRICES_PER_MTOK = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


@dataclass(frozen=True)
class Limits:
    # Input from the learner
    max_question_chars: int = _env_int("HELPER_MAX_QUESTION_CHARS", 400)
    # What the model may read: retrieved passages plus tool results, in characters
    max_context_chars: int = _env_int("HELPER_MAX_CONTEXT_CHARS", 6000)
    max_tool_result_chars: int = _env_int("HELPER_MAX_TOOL_RESULT_CHARS", 2500)
    passages: int = _env_int("HELPER_PASSAGES", 4)
    # What the model may write (thinking counts toward this on current models)
    max_output_tokens: int = _env_int("HELPER_MAX_OUTPUT_TOKENS", 900)
    # Extra tool rounds the model may take after the code-retrieved passages
    max_tool_rounds: int = _env_int("HELPER_MAX_TOOL_ROUNDS", 2)
    # Money
    max_cost_per_question_usd: float = _env_float("HELPER_MAX_COST_PER_QUESTION_USD", 0.005)
    daily_budget_usd: float = _env_float("HELPER_DAILY_BUDGET_USD", 0.25)


@dataclass(frozen=True)
class Settings:
    model: str = os.environ.get("HELPER_MODEL", "claude-haiku-5-5")
    effort: str = os.environ.get("HELPER_EFFORT", "low")
    index_dir: Path = Path(os.environ.get("HELPER_INDEX_DIR", ROOT / "data" / "index"))
    sample_content_dir: Path = ROOT / "data" / "demo"
    state_dir: Path = Path(os.environ.get("HELPER_STATE_DIR", ROOT / ".helper-state"))
    limits: Limits = field(default_factory=Limits)

    def price(self) -> tuple[float, float]:
        if self.model not in PRICES_PER_MTOK:
            raise ValueError(
                f"No price known for model {self.model!r}. Add it to PRICES_PER_MTOK so the spend cap works."
            )
        return PRICES_PER_MTOK[self.model]
