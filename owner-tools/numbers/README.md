# Owner numbers

A teaching version of the numbers behind the owner pages: the dashboard, the AI cost page, the bookkeeping
reports with a daily copy, and the AI caps that an owner can change only inside safe bounds. It works on a
list of invented events, so the ideas can be read and tested on their own. The real pages, their data
sources, prices and bounds stay private.

![Owner dashboard with made-up learners](../../screenshots/owner/owner-dashboard.webp)

## What is checked

| Rule | How | Test |
|---|---|---|
| Owner only | Every function that returns numbers checks the role first | `test_only_an_owner_sees_numbers` |
| Counts, not people | The dashboard returns counts; a person is counted once per window | `test_dashboard_counts_people_once_and_shows_no_ids` |
| AI cost estimate | Tokens times the price per million, summed per day and per feature | `test_ai_costs_per_day_and_feature` |
| Bookkeeping | Each payment is split into VAT and net, and the parts add up to the gross amount | `test_vat_is_taken_out_of_the_gross_amount` |
| Readable report | The Markdown report ends with a total line | `test_markdown_report_has_a_total_line` |
| Daily copy | The day's report is written as CSV and Markdown; a repeated run gives the same files | `test_daily_copy_is_safe_to_repeat` |
| Safe caps | A value outside the bounds is pulled back inside them; an unknown cap is refused | `test_caps_stay_inside_their_bounds` |

## How the parts fit

```mermaid
flowchart LR
    E[(Events<br/>visits, lessons,<br/>feedback, AI uses,<br/>payments)] --> D[Dashboard<br/>counts]
    E --> C[AI costs<br/>per day, per feature]
    E --> B[Bookkeeping rows<br/>gross, VAT, net]
    B --> R1[CSV]
    B --> R2[Markdown]
    R1 & R2 --> S[(Daily copy<br/>in storage)]
    O([Owner]) -->|changes a cap| K[Cap bounds<br/>in code]
    K --> L[AI limits]
```

The VAT part of a gross amount $g$ at rate $r$ percent is

$$\text{VAT} = \frac{g \, r}{100 + r},$$

rounded to whole cents, and the net amount is the rest. In this way the parts always add up to the amount
that was paid.

## Files

- `owner_numbers.py`: events, dashboard, AI costs, bookkeeping rows, CSV and Markdown output, daily copy and
  caps.
- `test_owner_numbers.py`: seven tests.

```bash
pytest -q
```
