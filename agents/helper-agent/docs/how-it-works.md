# How the helper agent works

This page explains the helper agent without code. It answers a learner's question from the course itself:
plain code answers everything it can at no cost, and only the open questions go to a small model, which must
cite the course and cannot spend more than a fixed amount.

## Five steps

1. **Door check (guard).** A question longer than 400 characters is refused. A question that tries to give the
   assistant orders ("ignore your instructions") never reaches the model.
2. **Quick answers (code routes).** Many questions have one exact answer in the course: what a word means, how
   long the speaking test is, which lesson teaches the passive, whether "På lördag vi spelar" is correct. Code
   looks these up and answers at once.
3. **Search (retrieval, the "R" in RAG).** For an open question, code ranks the course passages (lessons,
   rules, test facts, tips, model texts) with BM25, a classic keyword method. If nothing matches well, the
   helper says it only knows the course, again with no model call.
4. **Model step (generation, the "G" in RAG).** The model gets the question and the best passages. It may ask
   for more through tools (look up a rule, find a lesson) at most two times. Before each call, code works out
   the worst possible cost and stops if the call would break the cap per question ($0.005) or per day ($0.25).
5. **Citation check.** Each fact in the answer carries the id of its passage, such as `[rule:G01]`. Code removes
   any id the model was not shown and marks the answer as not grounded, so an invented source never reaches
   the learner.

## Terms

| Term | Meaning here |
|---|---|
| RAG | Find the right course passages first, then let the model answer from them, not from memory |
| Tool calling | The model asks the program to run a function, such as `explain_rule("G01")`, and reads the result |
| MCP | A standard way to offer tools to AI apps; the same seven tools work in this agent, in Claude Desktop and in any MCP client |
| Agent | A loop in which the model picks the next tool until it can answer, here with at most two tool rounds |
| Guardrails | Limits and checks in code: input size, injection flag, read-only tools, spend caps, citation check |
| Prompt injection | Text that tries to give the model new orders; course text is marked as data and the tools cannot change anything |
| Eval | A fixed set of questions with the passages that answer them, run on every change |
| Token | The unit a model is billed in, about three to four characters |

## In numbers

- Seven MCP tools, all read-only.
- 30 automated tests. The model is replaced by a scripted fake, so the tests cost nothing.
- About $0.002 per open question in the worst case. Most questions cost nothing, since code answers them.
