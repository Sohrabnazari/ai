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

## Third-party Claude Code capabilities

Do not install external bundles wholesale. The [third-party capability adoption specification](docs/third-party-claude-code-capability-adoption.md) records the reviewed candidates, overlap with this kit, safe installation commands, pilot order, security checks and rollback requirements.

Shortlist for controlled pilots:
- Superpowers — planning, TDD and review workflow; compare with the existing frontend/review-loop skills first.
- Ponytail — minimal-change/review guidance; inspect lifecycle hooks before enabling.
- Subagents Pane — optional visibility for Claude Code parallel sessions.
- Impeccable and Anthropic frontend-design — frontend-only design guidance.
- Anthropic webapp-testing — optional Playwright workflow, subject to project test setup.
- Anthropic skill-creator and Vercel Find Skills — skill authoring and discovery utilities.
- Anthropic MCP Builder — use only when a concrete integration gap justifies a new server.

Evaluate later rather than installing by default: Claude-Mem (duplicate memory risk), Everything Claude Code (large overlap), Best Claude Skills (catalog rather than runtime requirement), gstack (overlapping role/browser workflow), and Champion Kit (team-adoption use case).

Installation instructions are candidates only. Verify the publisher, version, permissions, hooks, data handling and rollback path before running any command. No item in this list should be treated as installed merely because it is documented.
