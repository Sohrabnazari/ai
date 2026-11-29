# Claude Code 2.1.321+ release capability integration

Status: C8 contract and policy proposal. The registry is based on the release notes supplied for this task; it is not independent runtime verification.

## Scope and ownership

This repository owns the release capability catalog, account-aware policy, reusable operator guidance, synthetic fixtures, and validation. Claude Code itself owns the CLI and desktop behaviors. The separate AI Coding Hub owns runtime session ingestion, task orchestration, telemetry, storage, and dashboards. This PR does not patch Anthropic's desktop application or implement those runtime services.

The capability catalog is `registry/claude-code-release-capabilities.json`. Its schema is `schemas/claude-code-release-capabilities.schema.json`. Runtime integration must consume observed local evidence and the canonical Phase 12 P8/P9 account-entitlement decisions rather than reimplementing plan logic.

## Account-aware model policy

1. Select one explicitly chosen Claude subscription account for a run. Do not rotate identities, pool quotas, or switch to API billing to bypass a limit.
2. Verify subscription authentication, current plan evidence, and exact model visibility in `/model`.
3. For Fable, additionally require a separate Fable usage observation from `/usage` or Settings > Usage. Ordinary Claude usage is not a substitute.
4. A tier label is a workload hint, not proof of model access, remaining usage, or concurrency.
5. Unknown/stale usage requires human review; an unobserved model is blocked. P7 remains the authoritative usage pause/recovery gate and Phase 13 remains the capacity authority.

### Fable 5.2

- The supplied release notes specify `claude-fable-5-2` on Claude Code v2.1.321 or later.
- Release notes claim up to 30% faster generation than Fable 5.1; this repository has not benchmarked that claim.
- P9's existing feature-usage gate uses the normalized entitlement key `fable`. The runtime adapter maps `claude-fable-5-2` to `fable` for that gate while separately retaining and verifying the exact `claude-fable-5-2` value from `/model`.
- P9's existing feature-usage gate uses the normalized entitlement key `fable`. The runtime adapter must map `claude-fable-5-2` to `fable` for that gate while separately retaining and verifying the exact `claude-fable-5-2` value from `/model`; do not weaken the exact-model check.
- Use Fable for large, open-ended tasks only when the exact alias is present in fresh `/model` evidence and separate Fable allowance is observed.
- For most coding, prefer the Opus route when the authenticated account exposes it; the logical `opus` alias must still be verified at runtime.
- The Pro and Team Standard promotional window ended November 16, 2026. After that, Pro use requires usage credits to be enabled and explicitly approved; Team Standard requires explicit account-usage evidence.
- Max and Ultra have a separate weekly Fable limit. The described reset window may be used through March 8, 2027, subject to the account's own Settings > Usage evidence.
- Team Premium reset eligibility also requires explicit team-admin or account-UI evidence; do not infer it from the tier name.
- The reset offer applies only to paid subscribers from before November 9, 2026 at 10:00 PT. This is a qualification rule, not proof that a particular account received a reset.

No promo window is encoded as a permanent entitlement. No actual account was inspected for this PR.

## Release feature matrix

| Feature | Surface | Account / version gate | Required safety behavior |
|---|---|---|---|
| Cloud environment setup | Desktop cloud sessions | Pro, Max, or Ultra plus observed cloud-session entitlement | Approve dependencies/domains; collect API keys in a host-managed form the model cannot read; reuse approved environment; setup-script failure does not block opening the session |
| No-repository cloud session | Desktop cloud sessions (2.1.318) | Observed cloud-session capability | Explicit no-repository mode; do not attach or create a repository implicitly |
| Cloud routine effort picker | Cloud routines (2.1.312) | Runtime capability | Select effort on create/edit; do not silently change existing routines |
| `/storage` | Desktop / CLI | Local capability | Preview deletion; warn about dirty worktrees; require explicit confirmation; keep sessions, conversations, and branches |
| `/usage` recommendations | CLI | Fresh usage observation | `f` starts a proposed fix; preview CLAUDE.md edits and require approval |
| Idle compaction | CLI / desktop / VS Code (2.1.314) | Version/runtime capability; long idle context | Compact eligible conversations before cache expiry; preserve summary; allow configuration opt-out |
| Incremental message transmission | CLI | Runtime capability | Send new messages rather than the full history where supported; preserve required context and do not infer quota savings |
| Model-switch summary | CLI / desktop / VS Code | Target model visible and context exceeds its limit | Summarize with the current model before switching; preserve handoff context |
| Queued-message recovery | Desktop local sessions | Local session capability | Restore queued messages after restart with idempotent delivery; never replay acknowledged messages |
| Fork subagents by default | Desktop / VS Code (2.1.302) | Runtime capability | Forks inherit the full conversation; preserve disjoint work scopes and account for inherited context |
| Background subagent status efficiency | CLI (2.1.316) | Runtime capability | Status updates use short notes; the release-note ~5% test result is not a guaranteed saving |
| Fable 5.2 | CLI | v2.1.321+, exact model alias, verified account and separate Fable usage | Tier alone never grants access; no API/provider fallback |
| `ultrathink` | CLI | Runtime supports xhigh effort | Apply xhigh to one turn only; do not mutate session effort |
| `/auto-mode-setup` | CLI | Project and recent-command evidence | Draft narrow repo/domain/cloud-storage allowlists; require approval before writing settings; no wildcards or secret values |
| Working-directory write boundary | CLI (2.1.314) | Explicit settings approval | `permissions.blockWritesOutsideWorkingDirectories` limits Write/Edit/NotebookEdit only; it does not constrain shell, MCP, or hooks |
| IDE extension install behavior | CLI / IDE (2.1.318) | Runtime capability | No automatic install from IDE terminals; use `/ide` outside the IDE terminal or the editor's extension view |

## Additional release behavior

- Cloud setup may start without a repository (2.1.318), and a failing setup script no longer blocks session startup (2.1.314); surface degraded setup clearly rather than widening access.
- The `permissions.blockWritesOutsideWorkingDirectories` setting blocks Write, Edit, and NotebookEdit outside configured working directories, but does not limit shell commands, MCP tools, or hooks. It is not a complete sandbox.
- Desktop and VS Code fork subagents are enabled by default (2.1.302) and inherit the full conversation. Background status updates use shorter notes in 2.1.316; the supplied ~5% usage reduction is a test result, not a universal promise.
- IDE terminals no longer trigger automatic extension installation (2.1.318). Use `/ide` from an outside terminal or the editor's extension manager.
- Long conversations send only new messages where supported, reducing repeated request payload without treating payload size as quota measurement.

## Team workflow patterns from the release notes

The engineering notes recommend giving agents clear authority for reversible decisions while keeping destructive and external actions gated. A practical instruction is: “Use your best judgment for reversible decisions, implement the task, then report the decisions made.” For architecture validation, build a throwaway feature in a separate worktree, keep it unpolished, and use the friction points to assess extensibility before deleting it.

These are workflow patterns, not permission to bypass repository approval rules, path ownership, review, or CI.

## Safety and destructive-action boundaries

### Cloud environments
- Show missing dependencies, requested network domains, and environment changes before applying them.
- Each domain/network expansion requires explicit approval.
- API keys are entered through a host-managed secret form; the model receives only a secret reference or success/failure signal.
- Reuse approved environment configuration, but keep credentials in the host secret store and out of Git, prompts, telemetry, and logs.
- A failing setup script must not silently expand permissions. The session may still start in a degraded state with the failure surfaced.

### Local storage
- Removing a worktree deletes uncommitted changes inside it. The operator must inspect and commit or separately approve discarding those changes.
- Cleanup is local-only. It must not delete remote branches, Git history, conversations, or sessions.

### Usage optimization
- Usage recommendations must distinguish subscription allowance, API billing, and token telemetry.
- The `f` workflow is a suggestion engine, not permission to edit instructions or enable paid credits.
- Any `CLAUDE.md` change is shown as a diff and approved before it is written.

### Auto mode
- The setup command proposes trust scopes; it does not authorize them itself.
- Prefer exact repository remotes and narrow domains. Wildcard hosts and broad filesystem/cloud scopes are rejected.
- The settings write is an explicit user-approved action.

## C8 subphases

| Subphase | Deliverable | State in this PR |
|---|---|---|
| C8.1 | Release/version capability catalog and schema | Implemented as repository artifacts |
| C8.2 | Fable 5.2 tier, model, and separate-usage gates | Policy mapped to P8/P9; live account evidence pending |
| C8.3 | Cloud environment, no-repository sessions, and routine effort selection | Documented |
| C8.4 | `/storage` worktree deletion safety contract | Documented |
| C8.5 | `/usage` recommendations and approved auto-fix contract | Documented |
| C8.6 | Incremental messages, idle compaction, model-switch summary, and queued-message recovery | Documented |
| C8.7 | One-turn xhigh `ultrathink` contract | Documented |
| C8.8 | `/auto-mode-setup` and working-directory write-boundary controls | Documented |
| C8.9 | Fork defaults and background-subagent efficiency | Documented |
| C8.10 | IDE extension installation behavior | Documented |
| C8.11 | Engineering code-review and throwaway-worktree patterns | Documented |
| C8.12 | Synthetic validation, pack/skill integration, and runtime handoff | Implemented; CI/review pending |

**C8 contract artifact coverage: 12/12 (100%). Runtime feature verification: 0/16 (0%).** The 100% figure measures schema/policy/documentation artifacts staged in this PR, not the Anthropic product features themselves.

## Runtime handoff checklist

The separate Hub runtime must later:
- detect CLI/desktop version and supported feature capabilities;
- import the private account alias and P8/P9 decision without copying credentials;
- observe exact model availability and feature-specific usage with source, timestamp, and confidence;
- preserve cloud secret references and require explicit domain approval;
- record storage cleanup previews and approval receipts;
- store idle-compaction and model-switch summaries without transcript bodies;
- deduplicate restored queued messages by stable IDs;
- record one-turn effort overrides without persisting them as session settings;
- store auto-mode trust scopes only after a user-approved settings diff.

No live account, quota, credentials, desktop app, cloud environment, or runtime session was accessed by this PR.
