# Connectors

Connectors link an AI app to a platform's data through MCP. Two are in this repository:

| Connector | What it shows | Where |
|---|---|---|
| Course helper tools | Seven read-only tools over a course index, used by the helper agent and by any MCP client | `agents/helper-agent/src/helper_agent/mcp_server.py` |
| Sign-in demo | Identity from a token, role checks, plan checks, data scoped to one person, capped writes | `mcp-login-demo/` |
| App identity checks | An AI app that names itself by a web address: the address and its document are checked before use | `mcp-login-demo/client_document.py` |

The design rules behind both are in `docs/03-ai-locks.md` and `docs/10-owner-tools.md`.

## Adding a connector to an AI app

The steps a learner follows, field by field. The address is an invented example.

**Claude (web or desktop).** Customize, then Connectors (the desktop app may show it under Plugins, on the
Connectors tab). Choose "+" or Add, then "Add custom connector".

| Field | What to put |
|---|---|
| Server URL | The connector address, for example `https://learn.example.com/course/mcp` |
| Name | The platform's name |
| Sign-in method | OAuth. Some versions of the AI app show "Auto" instead; Auto also works, because the connector's discovery documents lead the app to the same OAuth sign-in. |
| OAuth client | Claude's own client (shown as "Claude's OAuth client (CIMD)" or "Use Claude's published identity"). The connector reads the app's details from its web address, see `client_document.py`. |
| Add extra header | Leave empty. The connector never needs a key in a header. |

In plain words: each learner connects their own AI app and account to their own platform account. The sign-in
gives that app a token that reaches only that one account, and the platform has no AI account of its own for
anyone to use.

Then Add, Connect, sign in to the platform in the window that opens, and Allow. In a chat, turn it on under
"+" and Connectors. On a phone, add it on the web or desktop first; it then shows in the phone app. A free
Claude plan allows one custom connector; on a team plan an owner adds it for everyone.

**ChatGPT (web).** Turn on developer mode in the settings, then add a custom MCP server with the same address
and OAuth sign-in, then confirm the warning and use it in a chat. Plans and menu names change, so if a name
differs, check the AI app's own help page.

## Lesson: a site behind an access lock

A staging or launch site is often behind an access lock (a login page in front of every path). An AI app
cannot pass that page: it sees a redirect (HTTP 302) and stops with "could not connect". The fix is a bypass
rule for the connector's own paths only, so the rest of the site stays locked:

- the connector address (`/course/mcp`),
- the sign-in paths (`/course/oauth/*`),
- the discovery documents (`/course/.well-known/*` and the root `/.well-known/*`).

The connector stays safe without the lock: every call needs the person's own sign-in token, and the plan
check, role check and caps still apply. A quick check from a terminal: the connector address should answer
401 (sign in first), not 302 (a login page).

If the owner keeps the whole site locked for now (a closed beta), the connector cannot be added yet, and the
pages must say so plainly: a short note above the steps that the AI app will answer "HTTP 302" until the site
opens, and which other way to use meanwhile. One switch turns the note off on opening day. Features that need
the connector (for example sending a photo for the AI app to fetch) send nothing while the switch is on.
