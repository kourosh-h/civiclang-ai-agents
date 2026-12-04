# Security and privacy notes

## What this repository does not contain

The CivicLang platform is deployed in a private beta and will be offered to other course owners. For this reason its working
parts stay private. This repository contains **none** of the following:

- site code, engines, games, visual tools or the owner studio code;
- the course itself, content packs or the content schema (a few lines of lessons can be seen in the screenshots);
- learner data of any kind;
- endpoints, back-end addresses, database or storage names, table layouts, migrations or infrastructure
  settings;
- payment code;
- the real AI limits, the real guard rules, word lists or patterns;
- secrets, keys, tokens or account ids;
- private notes, working logs, prompts or messages from the project's own work.

The guards in [`guards/`](guards/) are teaching versions with example data. The helper agent ships with an
invented demo course. Screenshots come from the current site code run locally, with made-up learners.

## How this was checked

1. Every file was written for this repository or rewritten for it. Files were copied from the private
   workspace and cleaned, never moved.
2. Before publishing, every file was scanned for local paths, e-mail addresses, personal names and
   key-like strings.
3. The whole repository was then read with one question: could anything here help someone attack, copy or
   rebuild CivicLang? Every finding was fixed.

## Reporting

If you think something here should not be public, please open an issue without details, and the owner
will contact you.
