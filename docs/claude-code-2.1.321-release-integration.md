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
| `/storage` | Desktop / CLI | Local capability | Preview deletion; warn about dirty worktrees; require explicit confirmation; keep sessions, conversations, and branches |
| `/usage` recommendations | CLI | Fresh usage observation | `f` starts a proposed fix; preview CLAUDE.md edits and require approval |
| Idle compaction | CLI / desktop / VS Code | Version/runtime capability; long idle context | Compact eligible conversations before cache expiry; preserve summary; allow configuration opt-out |
| Model-switch summary | CLI / desktop / VS Code | Target model visible and context exceeds its limit | Summarize with the current model before switching; preserve handoff context |
| Queued-message recovery | Desktop local sessions | Local session capability | Restore queued messages after restart with idempotent delivery; never replay acknowledged messages |
| Fable 5.2 | CLI | v2.1.321+, exact model alias, verified account and separate Fable usage | Tier alone never grants access; no API/provider fallback |
| `ultrathink` | CLI | Runtime supports xhigh effort | Apply xhigh to one turn only; do not mutate session effort |
| `/auto-mode-setup` | CLI | Project and recent-command evidence | Draft narrow repo/domain/cloud-storage allowlists; require approval before writing settings; no wildcards or secret values |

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
| C8.3 | Cloud environment and secret-form safety contract | Documented |
| C8.4 | `/storage` worktree deletion safety contract | Documented |
| C8.5 | `/usage` recommendations and approved auto-fix contract | Documented |
| C8.6 | Idle compaction, model-switch summary, queued-message recovery | Documented |
| C8.7 | One-turn xhigh `ultrathink` contract | Documented |
| C8.8 | `/auto-mode-setup` scoped trust contract | Documented |
| C8.9 | Synthetic validation, pack/skill integration, and runtime handoff | Implemented; CI/review pending |

**C8 contract artifact coverage: 9/9 (100%). Runtime feature verification: 0/9 (0%).** The 100% figure measures schema/policy/documentation artifacts staged in this PR, not the Anthropic product features themselves.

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
