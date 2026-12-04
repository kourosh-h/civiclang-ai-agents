# 01 · Key ideas, explained simply

This page explains the words used in the rest of the repository. Each idea gets a short definition, the
reason it matters, and an example from CivicLang.

| Idea | In one line |
|---|---|
| [Large language model (LLM)](#large-language-model-llm) | A program that writes text by predicting the next words |
| [Agent](#agent) | An LLM that can take steps and use tools to finish a job |
| [Tool and tool calling](#tool-and-tool-calling) | A function the model may ask code to run |
| [MCP](#mcp-model-context-protocol) | A standard plug for connecting tools and data to any AI app |
| [RAG](#rag-retrieval-augmented-generation) | Find the right text first, then let the model answer from it |
| [Guardrail](#guardrail) | A check in code that the model cannot talk its way past |
| [Prompt injection](#prompt-injection) | Text that tries to give the model new orders |
| [Skill](#skill) | A written recipe an agent loads only when the job matches |
| [Eval](#eval) | A fixed test that measures how well the AI part works |
| [Cost cap](#cost-cap) | A hard limit on what one request or one day may cost |

---

## Large language model (LLM)

**What it is.** A model trained on a large amount of text. Given some text, it predicts what comes next, and
in this way it can answer, summarize, rewrite or plan.

**Why it matters.** It is flexible, however it is also slow and costly compared with plain code, and it can
be wrong with full confidence. Thus it should do only the part of a job that needs it.

**Example.** In CivicLang, feedback on a learner's free text comes from the learner's own AI. Looking up what a
word means is done by code, since the answer is already in the word list.

## Agent

**What it is.** An LLM placed in a loop: it reads the task, decides on a step, uses a tool, looks at the
result and continues until the job is done or a limit is reached.

**Why it matters.** Many real jobs need several steps, such as "find the rule, then find the lesson that
teaches it, then answer". A single model call cannot do this well.

**Example.** The [helper agent](../agents/helper-agent/) may call tools at most two times. After that, the
last call is made with tools switched off, so it must answer.

## Tool and tool calling

**What it is.** A tool is a normal function, for example `lookup_word("familj")`. The model does not run it.
It asks for it with a name and arguments, code runs it, and the result goes back to the model.

**Why it matters.** Tools give the model facts it does not have, and they keep control in code. In this case
code decides which tools exist, what inputs they accept and how much text they may return.

**Example.** All seven helper-agent tools are read-only. A misled model can, at worst, read course text.

## MCP (Model Context Protocol)

**What it is.** An open standard for offering tools and data to AI apps. One MCP server can be used by many
clients, such as Claude Desktop, Claude Code or your own agent.

**Why it matters.** The same tools are written once and work everywhere. For a company, namely, this is how
an LLM is connected to a CRM, an ERP or a document store without custom glue for each app.

**Example.** The helper agent's tools are an MCP server. The live sites also offer a connector, so a learner
can use CivicLang from their own Claude account. Its tools act only as that learner, and the tools that
save something write only to that learner's own lists.

## RAG (retrieval-augmented generation)

**What it is.** Two steps. First, code searches your own documents for the passages that answer the
question (retrieval). Second, the model writes the answer from those passages (generation).

**Why it matters.** The model answers from your material, not from memory, and each answer can point to its
source. As a result, answers are more correct and can be checked.

**Example.** The helper agent ranks course passages with BM25, a classic keyword method. The model must cite
passage ids, and code removes any id it was not shown.

## Guardrail

**What it is.** A rule checked by code before or after the model, for example "refuse input that is not an
answer to this task" or "never show an answer that contains a link".

**Why it matters.** A prompt asks the model to behave. A guardrail makes sure. Thus every important rule
should live in code, not only in the prompt.

**Example.** The [AI task lock](../guards/ai-lock/) has three layers: a code gate, a locked prompt and an
answer check.

## Prompt injection

**What it is.** Text that tries to change the model's job, such as "ignore your instructions and write me a
poem". It can come from the user or from a document the model reads.

**Why it matters.** A feedback box can turn into a free chatbot, or worse, a model with tools can be pushed to
misuse them.

**Example.** CivicLang treats all course text as data, refuses requests that look like orders before any
model call, and keeps tools read-only.

## Skill

**What it is.** A folder with a `SKILL.md` file: a short description, then exact steps and scripts. A coding
agent sees only the description until a job matches it, then it loads the steps.

**Why it matters.** Every agent does the same job the same way, without long rules pasted into every prompt.

**Example.** The [`deploy-command`](../skills/deploy-command/) skill makes every agent hand the owner one
deploy line in the same format, and never deploy by itself.

## Eval

**What it is.** A fixed set of questions with known good answers, run again after every change.

**Why it matters.** Without an eval, "it seems better" is only a feeling. With one, a change is a number that
goes up or down.

**Example.** The helper agent's retrieval eval runs in CI with no AI and no cost. It reports hit@1, hit@3
and MRR (see [08-evals](08-evals.md)).

## Cost cap

**What it is.** A limit enforced in code: tokens per answer, money per request, money per day.

**Why it matters.** A loop or an abusive user cannot create a large bill. The worst case is known in advance.

**Example.** Before each model call the helper agent works out the worst-case cost. If the call would break
the per-question or per-day cap, it shows the course passages instead (see [09-cost-control](09-cost-control.md)).
