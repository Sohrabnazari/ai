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
| Cloud sessions | Guided cloud environment setup: missing dependency/network/API-key detection, approved domain access, protected secret form, saved environment, app preview | 2.1.321 | Pro, Max, Ultra stated; verify each signed-in account and capability |
| Cloud sessions | No-repository cloud session | 2.1.318 | Feature availability still needs runtime confirmation |
| Cloud sessions | Setup script failure no longer prevents session start | 2.1.314 | Surface failure; never report setup as successful |
| Storage | `/storage` and Settings dialog; inspect/remove inactive worktrees and tasks | 2.1.321 | Dirty worktrees need a separate explicit decision; uncommitted changes are lost with the worktree |
| Usage | `/usage` diagnostics; press `f` to request a repair, including `/effort auto` and a proposed `CLAUDE.md` diff | 2.1.321 | Review the generated prompt and exact diff; no automatic file edit without approval |
| Model effort | `ultrathink` requests xhigh effort for one turn | 2.1.321 | Do not change the session's default effort |
| Trust | `/auto-mode-setup` proposes trusted repos/domains/storage | 2.1.321 | Proposal only until operator accepts |
| Permissions | `permissions.blockWritesOutsideWorkingDirectories` | 2.1.314 | Applies to Write/Edit/NotebookEdit; does not constrain shell, MCP, or hooks |
| Session efficiency | Idle compaction after cache expiry (about one hour), incremental prompts, and summarize-before-model-switch | 2.1.314 | Preserve queued messages and visible notice; disable idle compaction in `/config` if desired |
| Desktop | Restore queued local messages after restart; IDE extension is no longer auto-installed from an IDE terminal | 2.1.321 / 2.1.318 | Preserve ordering and prevent duplicate submission; install/update the extension explicitly via the IDE or `/ide` from an external terminal |
| Model | Fable 5.2 alias `claude-fable-5-2`; reported up to 30% faster than Fable 5.1 | 2.1.321 | Require exact alias and separate usage evidence; Opus 5.5 remains the suggested starting point for typical coding |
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


## Official-source cross-check (November 29, 2026)

The supplied newsletter combines changes from several CLI releases and product surfaces; it should not be treated as a single 2.1.321 changelog entry. The official [Claude Code changelog](https://code.claude.com/docs/en/changelog) and Anthropic's [Fable 5.2 announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2) were checked after this catalog was drafted.

| Claim | Public-source result | Catalog treatment |
|---|---|---|
| Fable 5.2 and `claude-fable-5-2` | Confirmed in CLI 2.1.321 (November 9, 2026); Anthropic's model announcement also confirms the model and alias | Model identity confirmed; account entitlement and the supplied “up to 30% faster” comparison still require separate evidence |
| No-repository cloud sessions | Confirmed in CLI 2.1.318 | Versioned feature claim confirmed; plan availability and account enablement remain runtime checks |
| IDE extension no longer auto-installs from an IDE terminal | Confirmed in CLI 2.1.318 | Versioned behavior confirmed |
| `permissions.blockWritesOutsideWorkingDirectories` | Confirmed in the official changelog (2.1.314) | Setting and stated Write/Edit/NotebookEdit scope confirmed; shell, MCP and hook exceptions must remain explicit |
| One-turn `ultrathink` / xhigh behavior | Official changelog documents xhigh behavior and the VS Code rollout/fix across 2.1.311–2.1.316 | Feature direction confirmed; exact supported models and current runtime behavior still require local probe |
| Background-subagent usage reduction | Official changelog documents the optimization in 2.1.316; the approximately 5% figure is a vendor test result | Do not treat 5% as a user/account guarantee |
| Cloud routine effort selector | Confirmed in CLI 2.1.312 | Versioned feature claim confirmed |
| `/auto-mode-setup` | Official changelog documents its introduction and later behavior | Command existence confirmed; the exact supplied setup summary and proposed trust list still require runtime review |
| Cloud environment dependency/domain/secret-form wizard; `/storage`; `/usage` press-`f` repair; idle compaction details; incremental prompt-only transmission; summarize-before-model-switch; queued-message restoration; setup-script nonfatal startup | Not independently matched to a public changelog entry during this review | Keep operator-supplied / documented-unverified; do not promote to verified capability |
| Fable promotional dates and legacy reset deadline | The model announcement confirms launch-period extra usage, but the supplied exact cutoff and reset deadlines were not independently confirmed from the sources checked | Expired Pro/Team Standard promotion remains a conservative date-based policy from the supplied note; account-specific reset eligibility stays unknown until Settings > Usage confirms it |

This cross-check is deliberately granular. It does **not** change the catalog-wide `source.verified=false` flag: several newsletter claims, promotional dates, and account-specific entitlements remain unverified. A public changelog entry proves that a product behavior shipped, not that a particular Pro/Max/Ultra/Team/Enterprise account has it enabled or has remaining usage.

### Account-tier implications

- Anthropic's Fable 5.2 announcement lists Pro, Max, Ultra, Team, and Enterprise availability at the product level. This is not proof of an individual seat's entitlement or remaining Fable allowance.
- The exact model alias must still appear in the signed-in runtime's `/model` output, and current usage must be checked independently.
- Never use the public plan list to upgrade a local account snapshot, increase concurrency, or bypass a usage limit.
- Keep account records private; this source review used public documentation only and inspected zero personal provider accounts.


## Review requested

1. Confirm the eight work packages and the distribution/runtime boundary.
2. Confirm the cloud setup approval and secret-form boundary.
3. Confirm that dirty worktrees cannot be bulk-deleted.
4. Confirm that Fable Pro/Team Standard promotional allowance is treated as expired after November 16, 2026.
5. Confirm that plan tier never overrides exact model and current usage evidence.
6. Confirm that Phase 13 remains the sole concurrency/capacity authority.
7. Provide sanitized local account evidence only if you want the account-specific matrix populated; never paste API keys, OAuth tokens, cookies, or raw account IDs.

**Draft implementation. Keep unmerged for owner review.**


## Release-note details added in the adoption review

### Cloud session setup
The desktop flow must identify missing dependencies, required network domains, and missing API keys. It previews the environment changes, asks for approval before granting each new domain, collects API keys only through the provider-controlled secret form, and opens the application preview only after the environment is ready. Approved environment configuration is reused by later sessions. A key's value must never enter model context, logs, fixtures, or repository files.

The cloud environment setup entitlement is listed for Pro, Max, and Ultra in the supplied notes. That is a plan-level availability statement, not proof that a particular account has the entitlement enabled. Capture the selected account's plan, billing mode, current entitlement evidence, and runtime capability independently.

### Storage and usage commands
- `/storage` and Settings show session/worktree disk usage. Cleanup may remove inactive tasks and unused worktrees while preserving session, conversation, and branch records. Removing a dirty worktree destroys its uncommitted changes; dirty worktrees require an explicit separate confirmation and must not be silently included in bulk cleanup.
- `/usage` identifies major usage contributors and offers repair guidance. Pressing `f` asks Claude to attempt a repair; the proposed `/effort auto` or `CLAUDE.md` changes must be surfaced as a diff before application. The command is not permission to edit credentials, switch billing modes, or rotate accounts.

### Idle compaction and model switching
Idle conversations over the applicable context threshold are compacted after the prompt cache expires (approximately one hour in the supplied notes). The user sees a compaction notice, and can disable this behavior in `/config`. When switching to a model that cannot accept the current context, the prior model summarizes first. Incremental prompt transmission must preserve the logical conversation; queued local messages restored after a desktop restart must retain order and be submitted at most once.

### Fable 5.2 and model choice
The supplied note reports up to 30% faster generation than Fable 5.1 and recommends starting typical coding with Opus 5.5. Treat the performance figure as a vendor-reported comparison, not a per-account guarantee. The exact `claude-fable-5-2` alias, current usage allowance, promotional eligibility, and plan tier are separate facts. The Pro/Team Standard promotion ended November 16, 2026 and is expired at this capture date. A legacy reset is only counted when the account's Settings > Usage screen confirms it.

### IDE extension behavior
From CLI 2.1.318, Claude Code no longer installs the IDE extension automatically merely because it was launched from an IDE terminal. Install or update the extension through the editor's extension view, or run `/ide` from an external terminal. Do not treat the extension as a cloud-session entitlement.

### Account-specific evidence checklist
For every account the operator chooses to evaluate, keep separate fields for:
- opaque account alias and authentication freshness (never credentials or raw account IDs);
- observed subscription tier and billing mode;
- plan evidence source and timestamp;
- cloud environment setup entitlement;
- exact model aliases returned by `/model`;
- current allowance and reset/promotion state from `/usage` and Settings > Usage;
- operational capability and whether the account is actually connected/usable.

A plan tier alone must never promote an account to eligible. Eligibility requires the capability needed by the task plus fresh account and usage evidence. Unknown, stale, or ambiguous values remain conditional and require operator review. No real account was inspected while updating this PR.


## Official-source cross-check and claim status

Cross-checked against the [official Claude Code changelog](https://code.claude.com/docs/en/changelog) and Anthropic's [Fable 5.2 announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2).

**Confirmed by official public sources**
- CLI 2.1.321 adds Fable 5.2 as the default Fable model and the `claude-fable-5-2` alias. Saved Fable 5.1 picks move to Fable on Pro and Max; Team and Enterprise depend on organization enablement. The changelog also describes the Enterprise-seat usage-credit display correction.
- CLI 2.1.321 adds a no-repository option for cloud sessions on Anthropic-hosted environments; CLI 2.1.318 adds it for self-hosted environments.
- CLI 2.1.318 stops automatically installing/updating the IDE extension when launched from an IDE terminal; use `/ide` from an external terminal or the editor's extension view.
- CLI 2.1.314 documents `permissions.blockWritesOutsideWorkingDirectories` and idle compaction for idle 200K+ conversations after prompt-cache expiry.
- Anthropic's November 9 Fable announcement reports up to 30% faster output than Fable 5.1. This is a vendor comparison, not a guaranteed speedup for a specific workload or account.

**Not independently matched to an official public changelog entry in this review**
- Guided cloud-environment setup wizard, per-domain approval and protected API-key form.
- Desktop `/storage` inventory/cleanup and `/usage` press-`f` repair flow.
- Exact idle-cache timing, the `/config` toggle, incremental prompt-only transmission, summarize-before-model-switch, and queued-message restoration.
- Nonfatal cloud setup-script failure, `/auto-mode-setup`, cloud-routine effort selector, and the newsletter's exact Fable promotion/reset dates.

Those items remain supplied-note claims and must stay `documented_unverified` until the corresponding official desktop changelog or runtime evidence is available. The catalog-level source remains unverified because only part of the supplied newsletter was confirmed.

### Plan and entitlement cross-check

| Account plan | Fable model baseline | Important restriction |
|---|---|---|
| Pro | Official changelog moves saved Fable 5.1 picks to Fable | Current model picker and usage state still required; temporary promotion is expired |
| Max | Official changelog moves saved Fable 5.1 picks to Fable | Current model picker and usage state still required |
| Ultra | Do not infer from the name alone | Require the signed-in account's model and usage evidence |
| Team Standard / Team Premium | Organization must allow Fable | Promotion/reset is a separate, dated usage entitlement |
| Enterprise | Only when the organization/seat plan includes Fable | Admin/seat entitlement plus exact model and usage evidence required |

The release newsletter's Pro/Team Standard promotion and legacy reset deadlines are not promoted to verified plan policy by the Fable announcement. Use the individual account's Settings > Usage and organization policy as the deciding evidence.


## Local account inventory hand-off (Phase 12 P8)

This release workstream consumes the existing P8 account snapshot and P9 eligibility policy. It does not create another account-discovery mechanism. The current P8 Claude profile is operator-curated: `doctor` checks local CLI/API-key presence only; it does not log in, read OAuth/session files, query Anthropic, or verify a plan automatically.

Use the P8 flow on the machine where Claude Code is already configured:

```bash
python3 installer/account.py doctor
python3 installer/account.py template --output ~/.config/ai-dev-kit/accounts/claude-primary.json
# Fill only sanitized facts from Settings > Billing, /status, /usage, and /model.
python3 installer/account.py validate ~/.config/ai-dev-kit/accounts/claude-primary.json
python3 installer/account.py recommend ~/.config/ai-dev-kit/accounts/claude-primary.json
```

For multiple accounts, create one opaque snapshot per account and compare the resulting recommendations. Do not place snapshots in this repository or paste account emails, IDs, credentials, cookies, API keys, or raw command output into GitHub.

P8 dispatch freshness gates remain authoritative: authentication within 60 minutes, usage within 15 minutes, model capability within 24 hours, and plan evidence within 30 days. Unknown or stale values require human review. The plan label is not a numerical growth score or model capability proxy; select the account that has the exact capability required by the task and verified current allowance. If multiple subscription accounts qualify, the operator selects one; do not rotate or pool them.

## Account-aware runtime readiness

The release adoption plan is now paired with an offline evaluator that consumes two independent private inputs:

- The existing P8 account snapshot establishes opaque account identity, subscription billing mode, verified plan tier, account availability, and authentication freshness.
- The runtime-evidence record captures installed Claude Code version, supported surfaces, command availability, exact feature/model observations, current usage, and billing/reset evidence.

A plan label is not proof of a feature. Cloud environment setup is limited to a verified active Pro, Max, or Ultra subscription and still requires an observed runtime feature plus fresh authoritative usage. Fable 5.2 requires the exact claude-fable-5-2 model alias and a separate current billing gate. The Pro/Team Standard promotion is expired; Max/Ultra/Team Premium reset eligibility must be confirmed in Settings > Usage. Explicitly enabled usage credits are a separate approved billing path. Team Premium is recognized only from the exact verified Team Premium label, never a generic Team label or a substring match.

Create a private, unknown-by-default runtime evidence file, then populate it from the local Claude Code UI and the account's own Usage/Billing screens:

```bash
python3 tools/claude_code_release_readiness.py template --output ~/.local/share/ai-dev-kit/runtime-evidence/claude-code.json
python3 tools/claude_code_release_readiness.py validate-runtime-evidence ~/.local/share/ai-dev-kit/runtime-evidence/claude-code.json
python3 tools/claude_code_release_readiness.py report --account-snapshot /path/to/private-account-snapshot.json --runtime-evidence ~/.local/share/ai-dev-kit/runtime-evidence/claude-code.json
```

The template probes only `claude --version`, using a restricted environment and storing only the parsed semantic version. If the CLI is missing or the version cannot be parsed, it records `0.0.0` with source `unknown`. Surfaces, commands, effort levels, features, model aliases, usage and billing start unknown/empty; null usage/billing timestamps mean no observation exists, not zero usage. The file is created outside the repository with mode `0600` in a mode-`0700` directory, refuses symlinks and overwrites, and never reads account credentials or raw command output. The existing P8 account snapshot remains a separate required input.

The report is advisory and fail-closed. It does not read credentials, call provider APIs, launch Claude, enable credits, start cloud sessions, change settings, or delete worktrees. Unknown/stale evidence remains blocked or conditional. Multiple eligible subscriptions require operator choice.

### Runtime readiness implementation subphases

| Subphase | Deliverable | State |
|---|---|---|
| R2.1 | Reuse P8 account snapshot and plan evidence | Staged |
| R2.2 | Runtime evidence schema, private unknown-only template and freshness validation | Staged |
| R2.3 | Per-feature readiness for cloud setup, Fable, and desktop/CLI features | Staged |
| R2.4 | Synthetic regression coverage and CI | Staged |
| R2.5 | Real account/runtime verification and operator sign-off | Planned |

**Readiness artifacts: 4/5 (80%). Accepted: 0/5. Live account/runtime evidence: 0.**
