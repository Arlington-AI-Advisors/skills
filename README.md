# Arlington AI Advisors Skills

A collection of [Agent Skills](https://agentskills.io) for Claude Code, Codex, and other
tools that read `SKILL.md` files. Each folder in `skills/` is one skill.

| Skill | What it does |
|---|---|
| [`openclaw-studio`](skills/openclaw-studio/SKILL.md) | Guides a non-technical user through designing, building, and activating their own OpenClaw AI studio in Discord. |
| [`keepsake-archive`](skills/keepsake-archive/SKILL.md) | Turns your own texts, photos, songs and letters into a designed keepsake, such as a printed book, zine, card box or poster. |

## Install

With the [`skills` CLI](https://github.com/vercel-labs/skills), for any supported tool:

```bash
npx skills add Arlington-AI-Advisors/skills
```

In Claude Code, as a plugin marketplace:

```text
/plugin marketplace add Arlington-AI-Advisors/skills
/plugin install openclaw-studio@arlington-ai-advisors
/plugin install keepsake-archive@arlington-ai-advisors
```

Non-technical users should start from the
[guided installer](https://github.com/Arlington-AI-Advisors/openclaw-agent-installer),
which installs the tools, this skill, and an AI guide in one command.

## Add a skill

Create `skills/<skill-name>/SKILL.md` with `name` and `description` frontmatter, keep
supporting files beside it, add the skill to the table above, and add its path to
`.claude-plugin/marketplace.json`.

## Show a skill on the website

[arlingtonaiadvisors.com/skills](https://arlingtonaiadvisors.com/skills/) is built from this repo. A skill appears
there once it has a file in `catalog/`, named after its folder. Copy `catalog/keepsake-archive.json` and edit the
text. The file sits outside the skill's folder so it isn't installed along with the skill.

| Field | What it's for |
|---|---|
| `name`, `tagline` | Title and one-line description |
| `label` | What's written on the floppy disk, one or two short lines |
| `added` | Date added, `YYYY-MM-DD`. The newest skill comes first. |
| `for` | Who or what it suits |
| `stepsTitle`, `summary`, `steps` | How it works. Each step is a heading and a sentence or two. |
| `prompts` | Things to say to get started |
| `know` | What to know first. Each item is a heading and a sentence or two. |

The page's address is `/skills/<folder name>/`, and it's stored on the physical disk's NFC tag. **Never rename or
delete a skill that's in `catalog/`**, or its disks stop working.

Run `python3 scripts/check.py origin/main` before merging: it finds mistakes and removed skills, and GitHub doesn't run
it for you. Merging to `main` rebuilds the website, so review changes here as
carefully as changes to the site. This needs a `SITE_DEPLOY_TOKEN` secret: a fine-grained token for the
`arlingtonaiadvisors-site` repo with **Actions: Read and write**. Without it, the site picks up changes the next time
it deploys.
