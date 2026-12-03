from datetime import date

import pytest

from owner_numbers import (CAP_BOUNDS, Event, NotAllowed, ai_costs, bookkeeping_rows, dashboard,
                          save_daily_copy, set_cap, to_markdown)

TODAY = date(2026, 3, 10)
PRICES = {"small-model": (0.10, 0.50)}   # invented euros per million tokens


def events():
    return [
        Event(TODAY, "visit", "a"), Event(TODAY, "visit", "a"), Event(TODAY, "visit", "b"),
        Event(TODAY, "lesson_done", "a"), Event(TODAY, "lesson_done", "a"),
        Event(date(2026, 3, 5), "lesson_done", "c"), Event(date(2026, 2, 1), "lesson_done", "d"),
        Event(TODAY, "feedback", "b"),
        Event(TODAY, "ai_use", "a", "writing_check", 2000, 400),
        Event(date(2026, 3, 9), "ai_use", "b", "explain_mistake", 1000, 200),
        Event(TODAY, "payment", "a", amount_cents=2900), Event(TODAY, "payment", "b", amount_cents=4900),
    ]


def test_dashboard_counts_people_once_and_shows_no_ids():
    d = dashboard(events(), TODAY, "owner")
    assert d["today"] == {"visitors": 2, "active_learners": 1, "lessons_done": 2, "feedback": 1}
    assert d["7_days"]["active_learners"] == 2 and d["30_days"]["lessons_done"] == 3
    assert all(isinstance(v, int) for w in d.values() for v in w.values())


def test_only_an_owner_sees_numbers():
    for f in (lambda: dashboard(events(), TODAY, "editor"),
              lambda: ai_costs(events(), PRICES, "small-model", "learner")):
        with pytest.raises(NotAllowed):
            f()


def test_ai_costs_per_day_and_feature():
    c = ai_costs(events(), PRICES, "small-model", "owner")
    assert c["per_feature"]["writing_check"]["uses"] == 1
    assert c["per_feature"]["writing_check"]["cents"] == pytest.approx((2000 * 0.10 + 400 * 0.50) / 1e6 * 100)
    assert set(c["per_day"]) == {"2026-03-10", "2026-03-09"}


def test_vat_is_taken_out_of_the_gross_amount():
    rows = bookkeeping_rows(events(), vat_percent=25.5)
    assert [r["gross_cents"] for r in rows] == [2900, 4900]
    for r in rows:
        assert r["vat_cents"] + r["net_cents"] == r["gross_cents"]
    assert rows[0]["vat_cents"] == round(2900 * 25.5 / 125.5)


def test_markdown_report_has_a_total_line():
    md = to_markdown(bookkeeping_rows(events(), 25.5), "Demo")
    assert md.splitlines()[-1].startswith("| | **Total** | 78.00 |")


def test_daily_copy_is_safe_to_repeat(tmp_path):
    a = save_daily_copy(tmp_path, TODAY, events(), 25.5, "owner")
    first = [p.read_text() for p in a]
    b = save_daily_copy(tmp_path, TODAY, events(), 25.5, "owner")
    assert a == b and [p.read_text() for p in b] == first and len(list(tmp_path.iterdir())) == 2
    assert "person" not in first[0] and ",a," not in first[0]


def test_caps_stay_inside_their_bounds():
    caps = {}
    lo, hi = CAP_BOUNDS["ai_spend_cents_per_day"]
    assert set_cap(caps, "ai_spend_cents_per_day", 10**9, "owner") == hi
    assert set_cap(caps, "ai_spend_cents_per_day", -5, "owner") == lo
    with pytest.raises(KeyError):
        set_cap(caps, "no_limit_at_all", 1, "owner")
    with pytest.raises(NotAllowed):
        set_cap(caps, "ai_spend_cents_per_day", 1, "editor")
