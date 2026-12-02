# Provider runtime smoke-test matrix

Automated manifest validation checks the repository's provider contracts. It does not prove that each installed application loads the instructions or project configuration at runtime. Complete this checklist against a clean temporary project before publishing a stable release.

## Test fixture

1. Create a disposable Git repository with a minimal `AGENTS.md` containing a unique marker, for example `AI-KIT-SMOKE-2026-01`.
2. Install or copy only the provider files documented by the corresponding provider manifest. Do not copy user-level settings into the fixture.
3. Start the provider from the fixture root.
4. Ask the agent to report the unique marker and summarize the project instructions.
5. Where supported, repeat from a nested directory to verify instruction discovery.
6. Record provider version, OS, date, exact install method, and pass/fail evidence. Do not mark a provider passed based only on the manifest validator.

## Provider checks

### Claude Code

Manifest: `providers/claude/manifest.json`

- [ ] Start Claude Code from the fixture root.
- [ ] Confirm the shared `AGENTS.md` content is loaded through the `CLAUDE.md` compatibility import.
- [ ] Inspect effective permissions with `/permissions`.
- [ ] Review configured hooks before enabling them.
- [ ] Confirm project settings did not modify user-level settings.

### OpenAI Codex

Manifest: `providers/codex/manifest.json`

- [ ] Run Codex from the fixture root and ask it to summarize active project instructions.
- [ ] Confirm it discovers `AGENTS.md` natively.
- [ ] Repeat from a nested directory and verify the expected instruction chain.
- [ ] Confirm project-scoped configuration is only active in a trusted checkout.
- [ ] Record that Codex-specific agent and hook files are not currently installed by this kit.

### Cursor

Manifest: `providers/cursor/manifest.json`

- [ ] Open the fixture repository in Cursor.
- [ ] Confirm `AGENTS.md` instructions are available to Agent.
- [ ] Inspect active project rules.
- [ ] Validate each installed `.mdc` file's frontmatter and path scope.
- [ ] Confirm no duplicate copy of the complete shared policy was introduced.

### Gemini CLI

Manifest: `providers/gemini/manifest.json`

- [ ] Confirm `.gemini/settings.json` was merged rather than replaced.
- [ ] Confirm `context.fileName` includes both `AGENTS.md` and `GEMINI.md`.
- [ ] Run `/memory show` and verify the unique marker is loaded.
- [ ] Run `/memory reload` after changing a context file and verify the change is visible.
- [ ] Confirm unrelated pre-existing settings remain unchanged.

### Grok Build

Manifest: `providers/grok/manifest.json`

- [ ] Open the trusted fixture repository in Grok Build.
- [ ] Run `grok inspect` and inspect discovered instructions and rules.
- [ ] Confirm `AGENTS.md` appears in the discovered project rules.
- [ ] Review `.grok/config.toml` before enabling project permissions or integrations.
- [ ] Confirm no user-level configuration was changed.

## Evidence record

For each provider, attach or record:

| Field | Value |
|---|---|
| Provider and version | |
| OS and version | |
| Test date | |
| Fixture commit | |
| Install method and command | |
| Instruction marker loaded | Pass / Fail |
| Nested discovery (if applicable) | Pass / Fail / N/A |
| Settings preserved | Pass / Fail |
| Permission and hook review | Pass / Fail / N/A |
| Evidence link or notes | |

A provider is release-ready only after its runtime checks pass and evidence is recorded. A failure in one provider should not be hidden by passing results from another.
