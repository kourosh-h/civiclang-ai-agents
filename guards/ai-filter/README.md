# AI filter (extra security lock)

A small, independent guard layer for a learning app that runs AI tasks on the learner's own AI account.
The app has no AI account of its own. Every AI path has to pass the same four gates, in and out:

| Gate | Where it runs | What it does |
|---|---|---|
| `guardTask` | the learner's words, before a prompt is built | refuses requests that try to pull data, keys or rules out of the app |
| `guardPrompt` | the whole prompt, right before it leaves | role lock, size cap, secrets masked |
| `guardAnswer` | the AI answer, before it is shown or saved | keeps only the fields the task asked for, refuses answers that repeat the rules, masks secrets |
| `guardTool` | a tool call from a connected AI app | cleans the arguments, refuses rows that belong to another account |

`ownKeyRequest` shows the own-key caps: a small output limit, low effort and no extended thinking.

Learners only see calm, plain messages. The messages never explain how the filter works.

All patterns, words and limits here are invented for this example. They are not the rules of any live app.

## Run

```
node --test tests/filter.test.mjs
```

The eval cases are in `evals/cases.json`: attempts that must be refused, everyday sentences that must pass,
and answers that must be cleaned or refused.

## Design notes

- One module and one place to change the rules, so no feature can skip it. The live app also has a test that reads
  the code and fails if an AI path goes round the filter.
- Subject-neutral: nothing in the filter knows which subject is taught.
- Lockable by role (`CONFIG.roles`).
- Secrets are masked, not just refused, so a key pasted by mistake never reaches an AI or a log.
