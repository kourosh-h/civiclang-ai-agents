# Site safety (teaching version)

A small safety layer around a learning app whose AI tasks run on the learner's own AI account. It sits next to the
AI filter (`ai-filter`) and covers what happens around the AI tasks: what people write for others to read, the cost
of the learner's own key, outside bots, signed-in scripts, and the owner's data.

| Part | What it does |
|---|---|
| `politeCheck` | texts other people read (feedback, display names): offensive words are blocked, not hidden |
| `Warnings` | each block is a warning kept only in that learner's own account data; at `CONFIG.lockAt` the account is locked until the owner reviews it; the owner's note says who, never what; nothing is deleted by itself |
| `CostCap` | a monthly cost cap for the learner's own key, counted on the learner's device (20 by default, the learner can set another); the warning says plainly that the real limit belongs at the AI company |
| `botGuard`, `robotsTxt` | self-named AI crawlers get a plain no; connector sign-in paths are left alone |
| `PersonCheck`, `calmPage` | a robot check now and then for signed-in users: at a random moment inside a span the owner sets, only when a main page opens (never inside a quiz, a test or the exam), sooner after unusual use; a failed check signs the device out; a check skipped for long stops the API for that account |
| `sealText`, `openText` | owner data (reports) locked with AES-GCM before it goes to storage; plain copies from before still open |

The words, crawler names and messages here are examples, and the numbers are sample settings. They are not the
rule list of any live app. The offensive words are placeholders.

## Run

```
node --test tests/safety.test.mjs
```

The eval cases are in `evals/cases.json`: placeholder offensive messages and polite ones, crawler and browser
user agents, and pages where the person check may or may not show.

## Design notes

- The warning record stays with the person it is about: it is in their own data export and goes when the account
  goes. Shared logs and the owner's inbox never hold the blocked text.
- Lock, then review: an automatic delete would turn a false positive into lost data.
- The cost cap is counted where the key is used. The server never sees the key, so it cannot count for it; the cap
  is a second line, and the message says so.
- Person checks never interrupt a task in progress. A script that skips pages is stopped by the API instead.
- The secret for sealed data is set by the owner and kept outside the code. A lost secret means sealed copies stay
  closed, so the README of a real setup should say where to keep it.
