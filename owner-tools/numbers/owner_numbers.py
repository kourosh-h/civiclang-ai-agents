"""Owner numbers: dashboard, AI costs, bookkeeping reports and safe caps.

A teaching version of the owner pages of the platform. It works on a plain list of invented events, so the
ideas can be read and tested without the platform. Prices, rates, bounds and field names are examples.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


class NotAllowed(Exception):
    """Raised when someone who is not an owner asks for owner numbers."""


def require_owner(role: str) -> None:
    if role != "owner":
        raise NotAllowed("owner numbers need the owner role")


@dataclass(frozen=True)
class Event:
    day: date
    kind: str              # "visit", "lesson_done", "feedback", "ai_use" or "payment"
    person: str = ""       # an opaque id; reports never print it
    feature: str = ""      # for ai_use: which AI feature ran
    tokens_in: int = 0
    tokens_out: int = 0
    amount_cents: int = 0  # for payment: gross amount in cents


# --- Dashboard ------------------------------------------------------------------------------------------

def dashboard(events: list[Event], today: date, role: str) -> dict:
    """Counts for today, the last 7 days and the last 30 days. Counts only: no names, no ids."""
    require_owner(role)

    def window(days: int) -> list[Event]:
        start = today - timedelta(days=days - 1)
        return [e for e in events if start <= e.day <= today]

    out = {}
    for label, days in (("today", 1), ("7_days", 7), ("30_days", 30)):
        w = window(days)
        out[label] = {
            "visitors": len({e.person for e in w if e.kind == "visit"}),
            "active_learners": len({e.person for e in w if e.kind == "lesson_done"}),
            "lessons_done": sum(e.kind == "lesson_done" for e in w),
            "feedback": sum(e.kind == "feedback" for e in w),
        }
    return out


# --- AI costs -------------------------------------------------------------------------------------------

def ai_cost_cents(e: Event, prices: dict[str, tuple[float, float]], model: str) -> float:
    """Estimated cost of one AI use in cents, from the price per million input and output tokens (in euros)."""
    p_in, p_out = prices[model]
    return (e.tokens_in * p_in + e.tokens_out * p_out) / 1_000_000 * 100


def ai_costs(events: list[Event], prices: dict[str, tuple[float, float]], model: str, role: str) -> dict:
    """Estimated AI cost per day and per feature, in cents."""
    require_owner(role)
    per_day: dict[str, float] = {}
    per_feature: dict[str, dict] = {}
    for e in events:
        if e.kind != "ai_use":
            continue
        c = ai_cost_cents(e, prices, model)
        per_day[e.day.isoformat()] = per_day.get(e.day.isoformat(), 0.0) + c
        f = per_feature.setdefault(e.feature, {"uses": 0, "cents": 0.0})
        f["uses"] += 1
        f["cents"] += c
    return {"per_day": per_day, "per_feature": per_feature, "total_cents": sum(per_day.values())}


# --- Bookkeeping ----------------------------------------------------------------------------------------

def bookkeeping_rows(events: list[Event], vat_percent: float) -> list[dict]:
    """One row per payment: gross, VAT and net, in cents. The VAT part is gross * rate / (100 + rate)."""
    rows = []
    for n, e in enumerate(sorted((e for e in events if e.kind == "payment"), key=lambda e: e.day), start=1):
        vat = round(e.amount_cents * vat_percent / (100 + vat_percent))
        rows.append({"no": n, "day": e.day.isoformat(), "gross_cents": e.amount_cents,
                     "vat_cents": vat, "net_cents": e.amount_cents - vat})
    return rows


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    if rows:
        w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return buf.getvalue()


def to_markdown(rows: list[dict], title: str) -> str:
    def eur(c: int) -> str:
        return f"{c / 100:.2f}"
    lines = [f"# {title}", "", "| No | Day | Gross EUR | VAT EUR | Net EUR |", "|---|---|---|---|---|"]
    lines += [f"| {r['no']} | {r['day']} | {eur(r['gross_cents'])} | {eur(r['vat_cents'])} | {eur(r['net_cents'])} |"
              for r in rows]
    t = {k: sum(r[k] for r in rows) for k in ("gross_cents", "vat_cents", "net_cents")}
    lines.append(f"| | **Total** | {eur(t['gross_cents'])} | {eur(t['vat_cents'])} | {eur(t['net_cents'])} |")
    return "\n".join(lines) + "\n"


def save_daily_copy(folder: Path, day: date, events: list[Event], vat_percent: float, role: str) -> list[Path]:
    """Write the day's bookkeeping report as CSV and Markdown. Running it again for the same day gives the
    same files, so a scheduled job can safely repeat."""
    require_owner(role)
    rows = bookkeeping_rows([e for e in events if e.day == day], vat_percent)
    folder.mkdir(parents=True, exist_ok=True)
    csv_path = folder / f"bookkeeping-{day.isoformat()}.csv"
    md_path = folder / f"bookkeeping-{day.isoformat()}.md"
    csv_path.write_text(to_csv(rows), encoding="utf-8")
    md_path.write_text(to_markdown(rows, f"Bookkeeping {day.isoformat()}"), encoding="utf-8")
    return [csv_path, md_path]


# --- Caps the owner can change, inside bounds set in code ---------------------------------------------

CAP_BOUNDS = {                       # name: (lowest, highest); examples only
    "ai_uses_per_learner_per_day": (1, 50),
    "ai_spend_cents_per_day": (0, 500),
}


def set_cap(caps: dict, name: str, value: int, role: str) -> int:
    """Store an owner's cap, pulled back inside its bounds. A wrong value can lower a limit or raise it a
    little, but it can never remove it."""
    require_owner(role)
    if name not in CAP_BOUNDS:
        raise KeyError(f"no such cap: {name}")
    lo, hi = CAP_BOUNDS[name]
    caps[name] = max(lo, min(hi, int(value)))
    return caps[name]
