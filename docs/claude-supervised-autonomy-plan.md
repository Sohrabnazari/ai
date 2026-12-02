# Claude Code supervised autonomy profile — implementation plan

## Goal and repository fit
Add an opt-in Claude provider profile without changing existing user settings or duplicating the repository's installer, task state, or worktree manager. Provider-native configuration stays in `providers/claude/`; installable skills stay in `skills/`; shared workflows and evidence remain in `core/` and `packs/review-loop/`.

## Six phases

| Phase | Scope | Status | Evidence |
|---|---|---|---|
| 1 | Inspect architecture, Phase 3 branch, Claude settings, and PR dependencies | Complete | README, ARCHITECTURE, provider manifest, settings, compatibility docs inspected |
| 2 | Add conservative global/project settings profiles | Complete | Two JSON profiles; default permission mode, secret denies, protected-action prompts |
| 3 | Add specialist agents and installable skills | Complete | Seven agents and four registered skills |
| 4 | Add metadata-only audit and reuse destructive guard | Complete | SessionStart/PostToolUse audit; PreToolUse guard reference |
| 5 | Add validation, provider manifest, registry, and documentation | Complete | Standard-library validator and updated metadata/docs |
| 6 | Run live Claude Code smoke tests on Ubuntu | Pending | Requires local CLI/session; not claimed by this PR |

**Artifact progress: 5/6 phases (83.3%). Runtime compatibility remains unverified.** This is phase-gate accounting, not effort or production-readiness percentage.

## State and worktree ownership
Do not add another task state machine. Use `core/workflows/`, ticket status/file ownership in `packs/review-loop/`, and its evidence template. Human approval is required before implementation and protected Git actions. Use `claude --worktree <ticket-branch>`; concurrent tasks require disjoint `owner_files`.

## Static verification
```bash
python3 tests/providers/validate.py
python3 tests/providers/validate_claude_supervised.py
python3 -m json.tool providers/claude/profiles/supervised/user.settings.json >/dev/null
python3 -m json.tool providers/claude/profiles/supervised/project.settings.json >/dev/null
python3 -m py_compile providers/claude/profiles/supervised/hooks/audit-event.py
```
CI remains authoritative for repository checks. Static validation cannot prove live Claude Code behavior.

## Acceptance criteria
- Existing Claude settings examples remain unchanged.
- Supervised settings use normal permission mode and no broad Bash allow rules.
- Secret reads are denied; protected Git/publish actions require approval.
- Seven agents have unique names and correct model/tool boundaries.
- Four skills are registered and have matching skill frontmatter.
- Audit hook records metadata only, never prompts, commands, file contents, or tool output.
- Destructive protection reuses the existing provider hook.
- Existing workflow, evidence, and worktree contracts remain authoritative.
- No credentials, personal settings, project data, or machine-specific paths are committed.
- Runtime smoke test is explicitly pending until executed.
