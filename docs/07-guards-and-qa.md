# 07 · Guards and QA: checks that run on every build

## Why checks in code

A rule that lives only in a prompt or in a person's memory will be broken one day. A rule that runs in the
build stops the build. Thus CivicLang keeps its most important rules as code that runs on every test and
every deploy.

## The three guards

| Guard | Protects | How it works (in general terms) | Teaching version |
|---|---|---|---|
| **Privacy guard** | What the site serves | Scans every built file for agent notes, project files, authorship marks, private names and AI brand words outside the pages that must name them. Any hit stops the build. | [`guards/check-private`](../guards/check-private/) |
| **Learner-data guard** | Learners' progress, notes, lists and passes | Compares the stable ids that learner data points to (lessons, cards, storage keys) with a saved snapshot. If an id disappears or changes meaning, the deploy stops. Database changes may only add. | [`guards/data-guard`](../guards/data-guard/) |
| **AI task lock** | Every AI path | Code gate, locked prompt, answer check (see [03-ai-locks](03-ai-locks.md)) | [`guards/ai-lock`](../guards/ai-lock/) |
| **Site safety** | Around the AI tasks | Offensive texts blocked with warnings and a lock after three (owner reviews, nothing deleted by itself), own-key monthly cost cap on the device, AI crawlers refused, random person checks only on calm pages, owner reports sealed | [`guards/site-safety`](../guards/site-safety/) |
| **AI filter** | Every AI path, in and out | Data-pull requests refused, prompt role lock and cap, answer shape check, tool calls scoped to the caller, secrets masked | [`guards/ai-filter`](../guards/ai-filter/) |

The teaching versions use invented rules and data. They show the method, not the real lists.

### A rule about guards

> Never edit a guard's snapshot or rule list to make a build pass.

When a guard is red, the change is wrong, or the guard needs a reviewed update with a reason. This rule is
written into the skills, so agents follow it too.

## QA scripts

The product must look right on every screen. The QA scripts open the site in a headless browser and check it
automatically:

| Check | What it looks for |
|---|---|
| Fonts | No text below the minimum size on any page |
| Overflow | No element wider than the screen, at six widths from 320 px to 1920 px, in light and dark |
| Looks | The same overflow check across all color themes |
| Contrast | Text and background contrast high enough to read |
| Back links | Every page has a working way back |
| Undefined names | A lint pass that catches names used before they are defined |

For example, the overflow check alone opens every page at six widths and two themes, so a layout bug on a
small phone is caught before a learner sees it.

## Tests

Each site has a few hundred unit tests, and most patches add one. Agents report the pass and fail counts
before and after their change, so a new failure cannot hide among old ones.
