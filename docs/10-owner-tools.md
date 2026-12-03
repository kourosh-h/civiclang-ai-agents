# 10 · Owner tools: running the platform without code

## The idea

A platform that will be run by course owners must not need a developer for daily work. The owner tools give
the owner control over content, AI and numbers, while the code stays out of reach. The same rules as
everywhere else apply: every change is reviewed, every AI path is locked, and nothing is lost.

## Inkwell, the owner studio

Inkwell is the studio where owners and editors read and change the course, the site pages, the legal pages
and the e-mails.

```mermaid
flowchart LR
    E[Editor<br/>or AI helper] -->|suggest| Q[(Suggestions waiting)]
    Q -->|owner approves| P[New edition<br/>published at once]
    Q -->|owner declines| X[Kept, not published]
    P -->|undo| U[Earlier text published<br/>as one more edition]
```

| Step | Rule |
|---|---|
| Suggest | Editors, and AI helpers acting for an editor, can only suggest. A suggestion never changes the live text. |
| Approve | Only an owner publishes. Approval makes a numbered edition with who and why. |
| Undo | Undo never deletes. It publishes the earlier text as one more edition, so the history stays complete. |
| Roles | Owner, editor and viewer rights, set per person. Data access is a separate right. |
| Design | Menu order, page sections and the look are changed from the studio, with the same publish and undo. |

A teaching version of this flow, with tests, is in `workflows/suggest-publish/`. Inkwell also runs as a
Mac app for larger edits before an update; see [11-inkwell.md](11-inkwell.md).

## AI inside the studio

An owner can use their own AI app through a connector to draft lessons or texts. The drafts arrive as
suggestions, in a fixed, versioned file format that the studio checks before it accepts anything. A file
that does not fit the format is refused with a plain message and a tip. In this way an AI draft goes through
the same review as a person's draft.

## Numbers for the owner

| Page | Shows |
|---|---|
| Dashboard | Visitors, active learners, lessons done, feedback, in one view |
| AI costs | The estimated cost of AI per day and per feature, at the live prices |
| Reports | Bookkeeping and activity reports as CSV and Markdown, with a daily copy kept in storage |
| Trial codes | Free-trial codes and their use |

The AI caps can be changed by the owner, but only inside safe bounds set in code. As a result a wrong value
cannot remove a limit.

## "My AI" for learners

Learners with a pass or a trial can bring their own AI account: a ready prompt for their own AI chat, their
own key, or a connector inside their own AI app. A free account has no My AI. The learner pays their own
usage and the platform never sees the key. Before a key is saved, and before every task on it, the learner
sees a cost warning, and the My AI page shows their use today and this month on every way in. The connector's tools act
only as that learner, open only what the learner's plan allows, and write only to that learner's own lists.
A teaching version of such a connector is in `connectors/mcp-login-demo/`, and a teaching version of the
numbers behind the owner pages is in `owner-tools/numbers/`.
