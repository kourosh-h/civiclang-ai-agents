# How CivicLang was built

CivicLang prepares adults in Finland for the YKI language test and the citizenship test. It began as a
study kit, and the course platform went from its first version to two deployed sites in a private beta in under three weeks.
This page lists the main steps and the decisions behind them. The technical details are in [`docs/`](docs/).

## The steps

| When (2026) | Step | Decision behind it |
|---|---|---|
| Sep to mid Nov | A study kit for the Swedish YKI test: practice app, printable sheets and audio around the exam's task types | Start from the test's real tasks: e-mails, an opinion text and spoken role plays |
| 15 to 20 Nov | First course platform, offline phone apps, release checks for fonts and layout, spaced review | A full course, not exam tricks; every word and rule belongs to a lesson |
| 21 to 23 Nov | Research on adult learning, a new name, a second language (Finnish) on the same core, security work, a daily learning path in four phases | One shared core with languages as content packs, so every fix reaches both sites |
| 24 to 26 Nov | A simulated learner took the whole course and a test-style exam; teacher, design and copyright reviews; code-first AI with hard limits | Measure before adding more; code does what it can, AI gets only the rest |
| 27 to 30 Nov | Free trial, plan limits, access locks on every AI path, launch checklist | Each AI task has one job, one person and one budget |
| 1 to 2 Dec | Both sites deployed (private beta); learner-data guard on every update; privacy scan on every build; reports for the owner | An update may add data, never lose or mix it |
| 2 to 3 Dec | Inkwell, the owner studio: suggest, approve, publish and undo for every text, page and lesson | The owner runs the platform without touching code, and nothing is ever lost |
| 3 Dec | Originality audit against other sites and fixes; own looks and icons; licenses listed on a sources page | Only original material; every outside tool is checked and cited |
| 3 Dec | Inkwell for Mac: the same editor as a desktop app, with review before save and a locked backup before every save | Larger edits are made and checked on the owner's computer; going live stays one separate step |
| 3 Dec | My AI: the learner's own AI app or key is the only AI path; the platform's own AI account is switched off | The learner controls and pays for their AI use; the platform holds no AI account anyone could misuse |

## What stayed the same throughout

- **Code first.** Lookups, scoring, the text checker and most feedback run as plain code, at no cost and
  with the same answer every time. A model is called only where language understanding is needed.
- **Checks before release.** Tests, layout checks, the privacy scan and the learner-data guard run on every
  change, and a change goes live only through one reviewed deploy step.
- **Agents as a team, a person in charge.** Coding and review agents did much of the building and checking,
  with written briefs, fixed output formats and separate judges. Every product decision and every deploy
  stayed with the owner.

## Where it stands

Two sites are deployed in a private beta: Swedish and Finnish, each with a course from the first lesson to test level, citizenship
test practice, games and visual tools, an owner studio online and on the Mac, and owner reports. This repository shows the AI
engineering parts as teaching versions; the product code and the course stay private.
