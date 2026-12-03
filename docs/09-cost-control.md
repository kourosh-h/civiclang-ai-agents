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

The same levers apply, with owner-adjustable caps inside safe bounds set in code, and an owner page that
shows the estimated AI cost per day and per feature. Learners who use their own AI account pay their own
usage, so the site's cost for them is zero. The real limits are not published here.
