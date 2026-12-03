# Skills

Agent skills: each folder holds a `SKILL.md` with a one-line "use when" description and exact steps. A coding
agent loads a skill only when a task matches its description. See [docs/05-skills.md](../docs/05-skills.md)
for the idea and how the skills work together.

| Skill | Use when |
|---|---|
| [site-patch](site-patch/SKILL.md) | Changing live site code |
| [data-safety-check](data-safety-check/SKILL.md) | Before calling a change ready |
| [deploy-command](deploy-command/SKILL.md) | A change is ready to go live |

These are the public versions: real paths, commands and rule lists are left out on purpose.

## Use them

**Claude Code:** link or copy the folders into `.claude/skills/` in your project.
**Claude apps:** zip one skill folder and add it under Skills in the settings.
