---
name: site-patch
description: Make a code change to the live CivicLang sites as a re-runnable patch folder (README, apply script with exact anchors, test) that works on both site folders. Use for any change to live site code.
---

# Site patch

The live code sits in two site folders that have drifted apart, so the same change often needs different
anchors per site. Every change is kept as a patch folder, so it can be reviewed, applied again and reported.

## Steps

1. Check that no other session is editing the same files, and start from the live version of the code.
2. If the change touches lessons, accounts, storage or the database, read the site's data-safety notes first.
3. Create `<patches>/v<version>-<short-topic>/` with:
   - `README.md` from `templates/README.md`: what the owner asked, what changes, files, migration yes/no,
     how to apply.
   - `apply.py` from `templates/apply.py`: each edit is an exact anchor that must occur once. If any anchor is
     missing in a site, nothing is written to that site. A marker makes it safe to run again.
   - a unit test when behavior changes.
4. Run `apply.py` on a scratch copy first, then on both site folders.
5. In each site run the tests, the relevant QA scripts and the privacy guard. Report the pass and fail counts
   before and after your change. Name old failures as old.
6. Code comments: `// v2.xx (Owner1, <date>): why`. Never a personal name. Nothing that ships may mention
   AI tools.
7. Hand over with skill `deploy-command`. Do not deploy.
