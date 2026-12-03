# Learner-data guard (teaching version)

**What it is.** A check that runs in every test and every deploy, and stops an update that would lose or mix
up learners' data.

**Why it matters.** A learner's progress points at lesson ids, card ids and storage keys. If an update
removes a lesson id, their progress on it is gone. If it reuses a card id for a different word, their
review history now belongs to the wrong card. Neither shows up as an error; learners simply lose work.

**How it works.**

1. After a reviewed release, save a **snapshot** of every id with a short fingerprint of what it means.
2. Before each deploy, compare the new content with the snapshot:
   - an id that is gone → stop;
   - an id whose meaning changed → stop;
   - new ids, or small wording fixes → fine.
3. Check each database migration: it may **only add** (no drop, rename, delete or truncate).

> Never edit the snapshot to make the guard pass. Fix the content, or make a reviewed snapshot update with a
> reason.

The data format here is invented.

```bash
python data_guard.py snapshot content.json snapshot.json
python data_guard.py check    content.json snapshot.json
pytest -q
```
