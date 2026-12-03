# MCP connector with sign-in and roles

A teaching version of a connector that lets a person use a learning platform from their own AI app. The
connector always acts as one signed-in person: the sign-in token decides who that person is and which role
they have, each tool checks the role, and each read or write is limited to that person's own data. The
people, tokens, lessons and tools are invented; the production connector has its own sign-in flow and tools.

## How a call flows

```mermaid
flowchart LR
    A[AI app] -->|token| S[Sign-in<br/>hash + constant-time compare]
    S -->|one person, one role| T{Tool}
    T --> R[Role check]
    T --> P[Plan check]
    T --> Q[Own data only]
    T --> L[Size, write and call caps]
    R & P & Q & L --> O[Result or a plain refusal]
```

## What is checked

| Lock | How | Test |
|---|---|---|
| Identity | The token is hashed and compared in constant time; an unknown token cannot connect | `test_unknown_token_cannot_connect` |
| Fixed identity | The token decides the person; no tool takes a person id | `test_a_tool_cannot_be_used_to_act_as_someone_else` |
| Plan | A learner reads only the lessons their plan opens | `test_plan_decides_which_lessons_open` |
| Data scope | Each person sees and writes only their own word list | `test_each_person_sees_only_their_own_words` |
| Role | Totals need the editor role, and contain counts only | `test_role_lock_on_totals` |
| Limits | Input length and the size of each list are capped | `test_input_limits_are_enforced`, `test_write_cap_per_person` |
| Call cap | Every tool call counts against the person's cap per minute; a refused call does not count. The demo caps per minute only; a live connector also caps per hour, day and month (see `guards/own-ai`) | `test_tool_calls_are_capped_per_person_per_minute`, `test_old_minutes_are_not_kept` |
| Fresh identity | Each call reads the person again, so a changed role or plan applies at once, also in an open session | `test_a_changed_role_applies_at_once_in_an_open_session` |
| App identity | An app that names itself by a web address is checked before its document is fetched (https, a public host name, no IP address, port or local name); the document must name the same address, list only https return addresses and stay small; a redirect, a time-out or a mismatch is a refusal, and only a checked document is kept, for one day. The consent page shows the host, not the name the app chose | `test_client_document.py` (24 tests) |
| Sign-out | A new password ends every connected app's sign-in, also in an open session | `test_a_new_password_signs_out_every_connected_app`, `test_a_session_opened_before_the_new_password_stops_too` |

## Files

- `connector.py`: the store, the sign-in, the call cap, the sign-out on a new password, the role check and the
  MCP server with five tools.
- `test_connector.py`: thirteen tests that call the tools through a real MCP client.
- `client_document.py`: the checks for an AI app that names itself by a web address, with a cache.
- `test_client_document.py`: twenty-four tests; the fetch is passed in, so no network is used.

## Running the tests

```bash
pip install "mcp>=2.3,<3" pytest
pytest -q
```

The tools are annotated as read-only or as writes to the person's own data, so an MCP client can show the
difference to the user.
