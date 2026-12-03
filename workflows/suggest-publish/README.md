# Suggest, approve, publish, undo

A teaching version of the edit flow of the Inkwell owner studio. Content changes never go live on their own:
an editor, or an AI helper acting for an editor, can only suggest; an owner approves, and approval publishes
a numbered edition. Undo publishes the earlier text again as one more edition, so the history is never lost.
Roles, names and texts are invented.

| Rule | Test |
|---|---|
| A suggestion does not change the live text | `test_a_suggestion_does_not_change_the_live_text` |
| Only an owner publishes | `test_only_an_owner_publishes` |
| A viewer cannot suggest | `test_a_viewer_cannot_suggest` |
| AI drafts wait for review like any other | `test_ai_suggestions_wait_like_any_other` |
| Undo is a new edition; nothing is deleted | `test_undo_is_a_new_edition_and_nothing_is_lost` |
| Undo of the first edition restores the shipped text | `test_undo_of_the_first_edition_restores_the_shipped_text` |
| Unknown keys and oversized texts are refused | `test_limits_on_suggestions` |

## The flow

```mermaid
flowchart LR
    E[Editor or AI helper] -->|suggest| Q[(Waiting)]
    Q -->|owner approves| P[Edition n<br/>live at once]
    P -->|undo| U[Edition n+1<br/>earlier text again]
```

## Files

- `editions.py`: the studio, the roles, suggestions and editions.
- `test_editions.py`: seven tests.

```bash
pytest -q
```
