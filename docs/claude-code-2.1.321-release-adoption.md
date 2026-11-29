# Claude Code 2.1.321 release adoption

Status: release-note-driven contract and adoption plan. The supplied release notes have not yet been independently verified against the official changelog, and no live Claude account or desktop/cloud runtime was inspected.

## Scope and ownership

This is a focused extension of Phase 12's account-aware Claude runtime work. It reuses P8 account snapshots, P9 eligibility decisions, P7 authoritative usage gates, and Phase 13 capacity policy. It must not create another account inventory, usage ledger, model router, or concurrency authority.

- This repository owns the versioned capability catalog, schemas, policy, fixtures, validation, and operator runbook.
- Claude Code CLI/Desktop/Cloud own their native commands and UI.
- The AI Coding Hub runtime owns session orchestration, account snapshot refresh, usage observations, routing execution, approvals, and telemetry.
- Real account identifiers, credentials, usage screenshots, and private snapshots remain local and must never enter this public repository.

The machine-readable catalog is `registry/claude-code-release-capabilities.json`; its contract is `schemas/claude-code-release-capability.schema.json`.

## Release capabilities mapped

| Area | Capability | Minimum version from supplied notes | Account/plan rule |
|---|---|---:|---|
| Cloud sessions | Guided cloud environment setup, dependency/network detection, approved domain access, secret form, persisted environment | 2.1.321 | Pro, Max, Ultra stated; verify on the signed-in account |
| Cloud sessions | No-repository cloud session | 2.1.318 | Feature availability still needs runtime confirmation |
| Cloud sessions | Setup script failure no longer prevents session start | 2.1.314 | Surface failure; never report setup as successful |
| Storage | `/storage` and Settings storage dialog; inspect/remove inactive worktrees | 2.1.321 | Warn and block accidental loss of uncommitted work |
| Usage | `/usage` diagnostics and fix recommendations | 2.1.321 | Preview changes; require approval before edits |
| Model effort | `ultrathink` requests xhigh effort for one turn | 2.1.321 | Do not change the session's default effort |
| Trust | `/auto-mode-setup` proposes trusted repos/domains/storage | 2.1.321 | Proposal only until operator accepts |
| Permissions | `permissions.blockWritesOutsideWorkingDirectories` | 2.1.314 | Applies to Write/Edit/NotebookEdit; does not constrain shell, MCP, or hooks |
| Session efficiency | Idle compaction after cache expiry and incremental prompt updates | 2.1.314 | Preserve queued user messages and visible compaction status |
| Desktop | Restore queued local messages after restart | 2.1.321 | Preserve ordering and prevent duplicate submission |
| Model | Fable 5.2 alias `claude-fable-5-2` | 2.1.321 | Require exact alias in the signed-in runtime's model list |
| Session efficiency | Lower background-subagent overhead | 2.1.316 | Vendor's ~5% test result is not a per-account guarantee |
| Cloud routines | Per-routine effort selection | 2.1.312 | Record model and effort with each routine revision |

The catalog deliberately marks these claims `documented_unverified` until an official source or local runtime probe confirms them.

## Account and premium-tier policy

The feature matrix is not a subscription entitlement oracle. The account pipeline must join three independent evidence classes:

1. **Account evidence:** explicitly selected provider account, authentication method/state, and subscription vs API billing mode.
2. **Plan evidence:** plan label, status, source, confidence, captured timestamp, and applicable promotional eligibility.
3. **Capability evidence:** exact model alias, feature availability, current usage state, runtime version, and source timestamp.

Only use an account the operator explicitly connected. Prefer an eligible existing subscription over API billing, but do not silently select between multiple eligible accounts. Never pool quotas, rotate identities, or switch accounts to evade limits. API billing, usage credits, and paid upgrades require a separate explicit approval and budget.

A Pro/Max/Ultra/Team label does not prove Fable availability, cloud entitlement, model access, remaining usage, or concurrency. Use `/model` for the exact currently available model, `/usage` and Settings > Usage for the current usage state, and the provider's billing surface/admin evidence for plan status. Unknown or stale observations require human review. P9 decides account/model eligibility; Phase 13 alone owns concurrency/capacity.

### Fable 5.2 dates in the supplied release note

- Pro and Team Standard promotional inclusion ended **November 16, 2026**. As of the catalog capture date (November 29, 2026), this promotion is expired; it must not be counted as current allowance.
- The described legacy-subscriber reset required a paid subscription before **November 9, 2026 at 10:00 PT**. The supplied note gives **March 8, 2027** as the Max/Ultra/Team Premium use-by date. Verify the reset in Settings > Usage; never assume it exists.
- The note says Max, Ultra and Team Premium can have a reset through March 8, 2027. It does not prove that any particular account is eligible.
- Usage credits are distinct from included subscription allowance and require explicit opt-in. API credits are a separate billing dimension.

These are transcribed from the operator-supplied notes and remain unverified until checked against the official release/changelog and the account's own Usage screen.

## Safe behavior requirements

### Cloud environment setup
- Produce a proposed environment diff listing missing dependencies, requested network domains, and required environment-variable names.
- Require approval for every new domain and persisted environment change.
- Collect secrets only through the provider's protected form; the model, logs, fixtures, and repository must never receive secret values.
- Persist only approved non-secret configuration and secret references. Do not persist plaintext API keys in the repository or task artifacts.
- A failed setup script may leave a session available, but the session must be marked partially configured until a health check succeeds.

### Storage cleanup
- Report worktree path alias, age, disk usage, branch association, and dirty/clean state.
- Default to preview-only. Require explicit confirmation before deleting a worktree.
- A dirty worktree is a hard warning and must not be removed by bulk cleanup without a separate explicit decision.
- Preserve session, conversation, and branch records; explain that uncommitted changes are stored in the worktree and disappear if it is deleted.
- Recalculate disk usage after deletion. Do not infer that removing a worktree deletes its Git branch.

### Usage repair
- Report observed usage contributors and their provenance.
- Recommendations are suggestions, not automatic policy changes. Show the exact diff before applying `/effort auto`, CLAUDE.md, or settings changes.
- Never change permissions, trust, model billing mode, or account identity as an automatic usage optimization.
- Preserve authoritative usage evidence; token telemetry and API-equivalent cost are not subscription quota.

### Trust and filesystem boundaries
- `/auto-mode-setup` creates a proposed trust set; the operator reviews repositories, domains, and storage before writing `~/.claude/settings.json`.
- Enable write-boundary protection only with an explicit explanation of its scope and exceptions: shell commands, MCP tools, and hooks are not constrained by that setting.
- Test permission behavior in each supported permission mode before recommending it as a security boundary.

### Session continuity and efficiency
- Idle compaction is a context-management feature, not evidence of quota remaining.
- Incremental prompt transmission must preserve the full logical conversation and source ordering.
- Model switching must summarize before switching when required; preserve the previous model's summary and the user's queued messages.
- Restored queued messages must be idempotent so a restart cannot submit the same request twice.
- Measure background-subagent savings on equivalent tasks; the vendor-reported 5% is not a guaranteed user result.

## Eight implementation phases

| Phase | Work package | Contract / distribution artifacts | Runtime acceptance evidence |
|---|---|---|---|
| R1 | Release source and version compatibility | Capability schema, versioned catalog, source provenance | Official source cross-check and installed CLI/Desktop version |
| R2 | Account/plan entitlement join | P8/P9 integration rules and dated tier/promotion semantics | Redacted local account snapshot with current plan evidence |
| R3 | Cloud environment setup | Approval, domain allowlist, secret-reference and readiness contracts | Disposable cloud repo: missing dependency/domain/key flow and preview health check |
| R4 | Storage lifecycle | Worktree inventory and dirty-worktree removal rules | Disk usage before/after; dirty worktree protected |
| R5 | Usage diagnostics and repair | Recommendation/diff/approval contract | `/usage` evidence; proposed fix reviewed before apply |
| R6 | Session efficiency and continuity | Compaction, incremental context, model-switch and queue-idempotency requirements | Restart, idle-compaction, model-switch and background-subagent tests |
| R7 | Trust, permissions and one-turn effort | Trust proposal and write-boundary policy | Domain/repo approval and permission-mode tests; ultrathink affects one turn only |
| R8 | Hub integration and operational rollout | Runtime API/report mapping, observability and rollback requirements | Live account/CLI/Desktop/Cloud verification and operator sign-off |

**Release adoption: 7/8 contract/documentation work packages are staged (87.5%); 0/8 are accepted complete.** R8 requires a separate Hub/runtime implementation and live account evidence. The 87.5% is artifact coverage only, not feature availability or production readiness.

### Current progress chart

```mermaid
xychart-beta
  title "Claude Code 2.1.321 release adoption work packages"
  x-axis ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]
  y-axis "Artifact coverage" 0 --> 1
  bar [1, 1, 1, 1, 1, 1, 1, 0]
```

### Account availability and runtime evidence

| Measure | Current evidence |
|---|---:|
| Provider account plans inspected in this task | 0 |
| Live Claude accounts verified | 0 |
| Cloud setup flows runtime-tested | 0 |
| Storage cleanup flows runtime-tested | 0 |
| Usage repair flows runtime-tested | 0 |
| Fable 5.2 model availability probes | 0 |
| Contract work packages staged | 7/8 |
| Accepted work packages | 0/8 |

No account credentials, browser sessions, API keys, or private account data were accessed. The current repository integration can inspect GitHub source, not Anthropic account subscriptions.

## Validation and review gates

- Validate the schema and registry with the standard-library validator.
- Confirm every catalog feature has a safety control and an owning runtime.
- Keep release source provenance explicitly unverified until official documentation is cross-checked.
- Keep the Fable Pro/Team Standard promotion expired relative to the capture date.
- Verify the account snapshot, plan catalog, and exact runtime model/usage evidence before routing.
- Do not merge this branch until CI runs and the owner reviews the account-tier mapping.

## Review requested

1. Confirm the eight work packages and the distribution/runtime boundary.
2. Confirm the cloud setup approval and secret-form boundary.
3. Confirm that dirty worktrees cannot be bulk-deleted.
4. Confirm that Fable Pro/Team Standard promotional allowance is treated as expired after November 16, 2026.
5. Confirm that plan tier never overrides exact model and current usage evidence.
6. Confirm that Phase 13 remains the sole concurrency/capacity authority.
7. Provide sanitized local account evidence only if you want the account-specific matrix populated; never paste API keys, OAuth tokens, cookies, or raw account IDs.

**Draft implementation. Keep unmerged for owner review.**

## R2 account-evidence hardening follow-up

The release-specific account join reuses the Phase 12 Claude snapshot helper. Regression gates require the complete usage-evidence tuple (confidence, source, and capture mode), use the exact claude-fable-5-2 runtime alias, and distinguish model visibility from included plan allowance. A Pro account may show the model but is not treated as having included Fable allowance; Max/Ultra require the exact alias plus the catalog entitlement. The Pro/Team Standard promotion remains expired as of November 29, 2026.

The CLI template command uses the same private writer as the library helper: outside the repository, exclusive-create, and mode 0600. It cannot bypass those protections.

R2 follow-up acceptance: incomplete evidence returns a controlled validation error, Fable access requires exact runtime model evidence and tier allowance, and CLI template creation enforces the private-file boundary. Live account verification remains operator work.
