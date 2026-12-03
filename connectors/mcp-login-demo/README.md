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
    T --> L[Size and write caps]
    R & P & Q & L --> O[Result or a plain refusal]
```

## What is checked

| Lock | How | Test |
|---|---|---|
| Identity | The token is hashed and compared in constant time; an unknown token cannot connect | `test_unknown_token_cannot_connect` |
| Fixed identity | The person is set once per session; no tool takes a person id | `test_a_tool_cannot_be_used_to_act_as_someone_else` |
| Plan | A learner reads only the lessons their plan opens | `test_plan_decides_which_lessons_open` |
| Data scope | Each person sees and writes only their own word list | `test_each_person_sees_only_their_own_words` |
| Role | Totals need the editor role, and contain counts only | `test_role_lock_on_totals` |
| Limits | Input length and the size of each list are capped | `test_input_limits_are_enforced`, `test_write_cap_per_person` |

## Files

- `connector.py`: the store, the sign-in, the role check and the MCP server with five tools.
- `test_connector.py`: eight tests that call the tools through a real MCP client.

## Running the tests

```bash
pip install "mcp>=2.3,<3" pytest
pytest -q
```

The tools are annotated as read-only or as writes to the person's own data, so an MCP client can show the
difference to the user.
