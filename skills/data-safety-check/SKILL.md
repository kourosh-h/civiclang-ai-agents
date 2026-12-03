---
name: data-safety-check
description: Pre-ship check for CivicLang site changes. Covers learner-data safety, AI locks, no secrets, nothing private online, and QA. Use before calling any site change ready to deploy.
---

# Data safety and AI lock check

Run this in each changed site folder, and report every result, green or red.

## 1. Learners' data

- Read the site's data-safety notes if the change touches lessons, course ids, accounts, passes, progress,
  notes, word lists, scores, browser storage or the database.
- Run the tests. They include the learner-data guard. Red means stop.
- Never edit the guard's snapshot to make it pass.
- Database changes only add tables or columns. Never drop, rename or rewrite learners' rows. Browser storage
  keys are never renamed.

## 2. AI locks

For every AI path the change touches:

- [ ] It acts only as the signed-in person. No owner key behind a learner's request.
- [ ] Content is returned only if the person's pass allows it.
- [ ] Every database read is scoped to that one person.
- [ ] The owner's or editor's AI sees content and totals, not a learner's private data.
- [ ] Learner text passes the code gate before any AI call, and answers pass the answer check.
- [ ] Code does what it can first. AI gets the rest, inside the caps.

## 3. Nothing private ships

- Run the privacy guard in each site.
- Run the scan for secrets, agent files and private names (the method is shown in `guards/check-private`).
- The owner's real name may appear only as the creator credit.

## 4. Look and QA

Run the font, overflow, contrast and theme checks that fit the change, and look at the page at phone and
desktop width.
