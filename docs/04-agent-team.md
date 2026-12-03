# 04 · The agent team: how agents are briefed and checked

## The idea

CivicLang was built by one person and a team of AI agents. Each agent has a clear role, a written brief and
a fixed output format, in the same way a manager briefs a colleague. The person stays the decision maker:
agents propose, build and check, while the owner approves what goes live.

```mermaid
flowchart LR
    O([Owner]) -->|request| C[Coordinator agent]
    C --> B[Builder agents<br/>one per task]
    B --> R1[Teacher reviewer]
    B --> R2[Design reviewer]
    B --> R3[Originality reviewer]
    B --> R4[Fact checker]
    R1 & R2 & R3 & R4 --> F[Findings with evidence]
    F --> B
    B -->|patch + tests + one deploy line| O
```

## The roles

| Agent | Job | Output | Folder |
|---|---|---|---|
| **Helper agent** | Answer learners' questions from the course, cheaply and with sources | A cited answer, or a refusal | [`agents/helper-agent`](../agents/helper-agent/) |
| **Teacher reviewer** | Judge whether a course *teaches* well: order, pace, practice | A review per part, then one map of fixes | [`agents/teacher-reviewer`](../agents/teacher-reviewer/) |
| **Design reviewer** | Walk every page at phone and desktop widths and compare the two sites | A PASS / WARN / FAIL table with the reason | [`agents/design-reviewer`](../agents/design-reviewer/) |
| **Originality reviewer** | Make sure nothing is copied: texts, layouts, flows or ideas | A similarity register with evidence, then a separate judge's verdict | [`agents/originality-reviewer`](../agents/originality-reviewer/) |
| **Fact checker** | Check every factual statement in a research document against sources | One row per statement: kept, corrected or removed, with the link | [`agents/fact-checker`](../agents/fact-checker/) |

## Five rules for briefing an agent

1. **Give it a role and a reader.** "You have taught Swedish to adults for twenty years" gives better
   judgment than "review this course". The brief also says who the learner is.
2. **Give it the material, not your opinion.** The agent gets the files and the question, not the answer you
   hope for. In this case it cannot simply agree with you.
3. **Fix the output format.** A table or a JSON file with fixed columns can be checked by code and compared
   between runs.
4. **Ask for evidence.** Every finding names the file, the page or the source link. A finding without
   evidence counts as opinion.
5. **Check the checker.** Important results get a second, independent run (a fresh agent with no access to
   the first one's view). Where the two disagree, a person looks.

## Working with non-technical people

The same habits make agent work easy to hand over to people who do not code:

- Every doc starts with a plain explanation and an example, then the detail.
- The owner never runs a script by hand except one deploy line, with a note on what it does and how to
  check it is live.
- The [Inkwell studio](../screenshots/desktop/inkwell-studio.webp) lets the owner edit content, approve
  suggestions, publish and undo, without seeing code. As a result, the people who own the content also own
  their changes.
