# Arlington AI Advisors Skills

A collection of [Agent Skills](https://agentskills.io) for Claude Code, Codex, and other
tools that read `SKILL.md` files. Each folder in `skills/` is one skill.

| Skill | What it does |
|---|---|
| [`openclaw-studio`](skills/openclaw-studio/SKILL.md) | Guides a non-technical user through designing, building, and activating their own OpenClaw AI studio in Discord. |

## Install

With the [`skills` CLI](https://github.com/vercel-labs/skills), for any supported tool:

```bash
npx skills add Arlington-AI-Advisors/skills
```

In Claude Code, as a plugin marketplace:

```text
/plugin marketplace add Arlington-AI-Advisors/skills
/plugin install openclaw-studio@arlington-ai-advisors
```

Non-technical users should start from the
[guided installer](https://github.com/Arlington-AI-Advisors/openclaw-agent-installer),
which installs the tools, this skill, and an AI guide in one command.

## Add a skill

Create `skills/<skill-name>/SKILL.md` with `name` and `description` frontmatter, keep
supporting files beside it, add the skill to the table above, and add its path to
`.claude-plugin/marketplace.json`.
