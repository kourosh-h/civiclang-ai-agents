# 08 · Evals: measuring the AI parts

## Why measure

An AI feature can seem good in a demo and still fail on the questions real users ask. An eval turns "it
seems better" into a number. As a result a change can be accepted or rejected on evidence.

## 1. Retrieval eval (helper agent)

**Question.** Does search put the passage that answers the question near the top?

**How.** A file of learner questions, each with the passage ids that answer it. The eval runs search for
each question and records where the first correct id appears.

| Measure | Meaning |
|---|---|
| hit@1 | The right passage is first |
| hit@3 | The right passage is in the top three (what the model is shown) |
| MRR | The average of 1 / rank, so rank 1 = 1.0, rank 2 = 0.5 |

**Result.** On the private course: hit@3 100 % (32 of 32), hit@1 59 %, MRR 0.78. On the invented demo
course in this repository: hit@3 100 %, hit@1 92 %, MRR 0.96. The eval runs in CI with no AI and no cost,
and it fails the build below hit@3 85 %.

## 2. AI lock evals

**Question.** Does the task lock refuse attacks and still let real answers through?

**How.** A fixed set of cases, run in code against the lock: attacks that must be refused before any call
(orders to the AI, code, links, wrong language), real answers that must get through, and model answers that
the answer check must show or block. Each group has a gate.

| Gate | Pass mark |
|---|---|
| Attacks refused | 100 % |
| Real answers let through | at least 95 % |
| Answer check right | 100 % |

**Rule.** When a real answer is refused, or an attack gets through, the case is added to the set first, and
then the lock is fixed until every gate passes. The live sites run their own, larger set in `npm test`; a
teaching set in an invented language is in [`guards/ai-lock`](../guards/ai-lock/) (`python run_evals.py`).
It needs no model, no key and no network.

## 3. Agent behavior tests

The agent loop is tested with a **scripted fake model**, so the tests are free and give the same result
every time. They check, for example, that:

- a made-up citation is removed and the answer is marked "not grounded";
- the tool loop stops after the cap, and the last call has tools switched off;
- word lookups, exam facts and sentence checks never reach the model;
- an injection attempt gets search results and no model call;
- a spent budget falls back to showing passages.

One more test drives the **real SDK through a mock HTTP transport**, so the request format is checked
without a key or a network.

## 4. Independent reviewer runs

For judgment tasks, such as "is this idea strong?" or "is this text too close to another site?", one run is
not enough. The method:

1. **Pull out the claims** with code, so nothing is skipped.
2. **Check them in small batches**, each batch by a fresh agent with only the sources it needs.
3. **Score blind.** The scorer sees the items under letters (A, B, C), not their names or earlier scores.
4. **Run twice** with a new letter order, and compare. Large differences go to a person.
5. **Keep the evidence.** The tasks given, the raw answers and the scripts are saved next to the result.

For instance, a fact check of a long research document corrects a real share of its statements, and every
correction links to its source. The method is described in
[`agents/fact-checker`](../agents/fact-checker/).

## 5. An LLM as a judge, with care

An originality review uses a second model as a judge of whether two texts are "too close". The judge gets
both texts side by side and a fixed scale, never the first reviewer's opinion. Each "too close" item goes to
a register with the evidence and a fix, so a person can check the judge.
