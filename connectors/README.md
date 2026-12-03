# Connectors

Connectors link an AI app to a platform's data through MCP. Two are in this repository:

| Connector | What it shows | Where |
|---|---|---|
| Course helper tools | Seven read-only tools over a course index, used by the helper agent and by any MCP client | `agents/helper-agent/src/helper_agent/mcp_server.py` |
| Sign-in demo | Identity from a token, role checks, plan checks, data scoped to one person, capped writes | `mcp-login-demo/` |

The design rules behind both are in `docs/03-ai-locks.md` and `docs/10-owner-tools.md`.
