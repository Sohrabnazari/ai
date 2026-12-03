# english-coach

A skill that adds a short "English check" to the end of each reply. See `SKILL.md` for the rules.

## Install

```bash
npx skills add Sohrabnazari/ai --skill english-coach -y -a claude-code
```

Claude Code: the skill lands in `.claude/skills/english-coach/`. For all projects, copy the folder to `~/.claude/skills/english-coach/`. Claude (chat): zip the `english-coach` folder and upload it under Settings, Capabilities, Skills. Other agents load it from their own skill folder.

## Always on

A skill loads when the model judges it relevant, so it may not fire on every message. For an always-on check:

- Claude Code: add a line to your `CLAUDE.md`, for example "Use the english-coach skill on every message."
- Chat: put the same instruction in your personal preferences.

## Your profile

Copy `references/learner-profile.template.md` to `learner-profile.md` in the installed skill folder and fill it in. Keep it out of repositories.

## Limits

The skill is instructions, not code: whether it follows them is up to the model. It does not read or send your writing anywhere. Its behavior is checked against the examples in `references/correction-examples.md` by reading, not by an automated test.
