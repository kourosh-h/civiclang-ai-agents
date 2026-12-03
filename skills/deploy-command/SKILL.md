---
name: deploy-command
description: Build the single-line Terminal command the owner runs to deploy the live CivicLang sites after an update passed QA. Use whenever site work is ready to go live. Agents never deploy themselves.
---

# Deploy command for the owner

Agents never run a deploy. You hand the owner **one line**, with the steps joined by `&&` so it stops at the
first failure, plus a short note.

## 1. Collect what is pending

- Read the work log from the top down to the last `deployed` line. Every `ready to deploy` line above it is
  pending. Your update goes after them, in log order.
- For each pending patch, check whether it is already applied or applied by the command. Patches are
  re-runnable, so applying again is safe; check its README.
- New database migration? It runs before that site's deploy, and it may only add.

## 2. Build the line

Order: patches → migrations (add only) → site A → site B → root page (only if it changed).

```bash
# shape only
apply-pending-patches && migrate-site-A && deploy-site-A && migrate-site-B && deploy-site-B
```

The deploy step runs the learner-data guard and the privacy guard itself. Never add a flag that skips them.

## 3. Test before you hand it over

Run every step except the real deploy and migration on a scratch copy, plus a dry-run deploy in each site.
Say what you ran.

## 4. The message to the owner

- The line, in one code block.
- One sentence: which version goes to which site.
- How to check it is live, and how to roll back.
- Add a `ready to deploy` line to the work log. After the owner confirms, add `deployed`.
