# Privacy guard (teaching version)

**What it is.** A scan of the built site that stops the build if anything private would be served.

**Why it matters.** Agents write notes, logs and memory files next to the code. One wrong copy step could put
them online. A person's name in a code comment, or a tool name in the wrong place, is the same kind of leak.

**How it works.** Everything it looks for comes from a config file:

| Config key | Meaning |
|---|---|
| `blocked_files` | File names that must never be served (agent notes, env files, backups) |
| `blocked_patterns` | Text that must not appear in any served file |
| `private_names` | Names allowed only inside the exact creator credit |
| `allowed_only_on` | Words allowed only on certain pages (for example a provider name on the privacy page) |

The config here, [`privacy.example.json`](privacy.example.json), is invented. The real guard runs at the end
of every build, so a local preview and a deploy both stop on a problem.

```bash
python check_private.py path/to/built/site
pytest -q
```
