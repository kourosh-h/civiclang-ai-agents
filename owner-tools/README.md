# Owner tools

The platform is meant to be run by course owners who do not write code. The owner tools give them the
content, the numbers and the AI limits, while the code stays out of reach. This folder holds the teaching
version of the numbers; the edit flow of the studio is in
[`workflows/suggest-publish/`](../workflows/suggest-publish/), and the ideas behind both are in
[`docs/10-owner-tools.md`](../docs/10-owner-tools.md).

| Owner page | What it does | Shown here as |
|---|---|---|
| Dashboard | Accounts, people on the site now, active learners, page views, trial places and new messages, in one view, refreshed live | [`numbers/`](numbers/) and a screenshot |
| Visitor numbers | Visits and page views per day, and which features are used | a screenshot |
| AI costs | Estimated AI cost today, in the last 30 days and in all, per feature | [`numbers/`](numbers/) |
| Reports and bookkeeping | Payments and activity as CSV and Markdown, with a copy kept for each day | [`numbers/`](numbers/) and a screenshot |
| Feedback collector | Messages from learners with the page they came from, marked new, read or fixed | a screenshot |
| Trial codes | Free-trial codes, how many places are used and who has started | a screenshot |
| Inkwell studio | Suggest, approve, publish and undo for every text on the site | [`workflows/suggest-publish/`](../workflows/suggest-publish/) and screenshots |
| AI caps | Daily AI limits that the owner can change, only inside bounds set in code | [`numbers/`](numbers/) |

All screenshots come from a local preview build with made-up learners and made-up numbers.

```mermaid
flowchart LR
    O([Owner]) --> I[Inkwell<br/>content]
    O --> N[Numbers<br/>dashboard, costs, reports]
    O --> K[AI caps<br/>inside code bounds]
    X[Code] -. out of reach .- O
```

## Files

- `numbers/`: dashboard counts, AI cost estimates, bookkeeping reports, the daily copy and safe caps, with
  tests.
