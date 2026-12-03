# 09 · Cost control: small, capped and mostly free

## The rule

> Code does all the analysis it can first. The AI gets only the part that is left, with hard limits on what
> it reads, writes and costs.

## Four levers

```mermaid
flowchart LR
    A[Fewer calls<br/>code routes, cache] --> B[Smaller calls<br/>capped context]
    B --> C[Cheaper model<br/>the smallest that works]
    C --> D[Hard caps<br/>per request and per day]
```

### 1. Fewer calls

Most requests are answered by code, and a repeated question comes from a cache. In this case the cost is
zero.

### 2. Smaller calls

The model reads only the top passages, cut to a fixed number of characters, and writes a fixed maximum of
tokens. Each tool result is also capped.

### 3. The smallest model that works

The helper agent uses the smallest current Claude model at low effort. A larger model is used only where a
test shows the small one is not good enough.

### 4. Hard caps

Before each call, code estimates the **worst-case cost** from the token caps and the model's price. If the
call could break the per-request cap or the remaining daily budget, it is not made, and the user gets the
code result or the passages instead. After the call, the real cost from the API's token counts is recorded.

## The helper agent's numbers

| Limit | Default |
|---|---|
| Question length | 400 characters |
| Text the model may read | 6,000 characters |
| One tool result | 2,500 characters |
| Model output | 900 tokens |
| Tool rounds | 2 |
| Cost per question | $0.005 |
| Cost per day | $0.25 |

The worst case for one model call is about $0.0007. Thus a question costs at most about $0.002, and usually
far less.

## On the live sites

The live sites run no AI on their own account: that path is locked in code (see
[03-ai-locks](03-ai-locks.md)), so the platform's AI cost is zero. The only AI in use is the learner's own,
and the same levers now protect the learner's account instead:

- **Fewer calls.** Code checks run first, and the AI gets only what is left.
- **Smaller calls.** Hard limits on what goes in and what comes out of every task.
- **Cheap models only** on a learner's key.
- **Hard caps per way in**, per minute, day and month, counted on the server before the work, with a second
  count in the learner's browser. The owner can move a cap only inside a safe range set in code.
- **Warnings.** Before a key is saved, and before every task on it, the learner is told that an API key is
  paid by use, can cost more than expected, and that they should check their billing and API usage.

The real limits are not published here. A teaching version with invented numbers is in
[`guards/own-ai`](../guards/own-ai/).
