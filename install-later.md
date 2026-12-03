# Install later

These skills are not vendored here. Add them when a project needs them.

```bash
npx skills add nrwl/nx-ai-agents-config
npx skills add nrwl/nx-ai-agents-config --skill nx-workspace
npx skills add mattpocock/skills --skill grill-me --skill grilling
npx skills add mattpocock/skills --skill grill-with-docs --skill grilling --skill domain-modeling
npx skills add mattpocock/skills --skill improve-codebase-architecture
```

Install a skill from this repository. The short GitHub form is `Sohrabnazari/ai`.

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
```

Superpowers is a Claude Code plugin. It is not installed here. In a Claude Code session, user scope, then restart:

```text
/plugin install superpowers@claude-plugins-official
```

The marketplace form is `/plugin marketplace add obra/superpowers-marketplace` and then `/plugin install superpowers@superpowers-marketplace`. The workflow those skills reinforce is in `CONTEXT.md`.

The full URL works the same way:

```bash
npx skills add https://github.com/Sohrabnazari/ai --skill frontend-workflow
npx skills add https://github.com/Sohrabnazari/ai --skill review-loop
```

For plugin and skill candidates, their fit, and how to share them across machines and with coworkers, see [docs/skills-and-plugins-catalog.md](docs/skills-and-plugins-catalog.md).
