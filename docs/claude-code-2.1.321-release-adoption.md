# Claude Code 2.1.321 release adoption

Status: release-note-driven contract and adoption plan. Selected CLI/model/offer claims are cross-checked against official sources; several desktop-specific claims remain unverified. No live Claude account or desktop/cloud runtime was inspected.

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
| Cloud sessions | No-repository cloud session | 2.1.321 Anthropic-hosted; 2.1.318 self-hosted | Officially documented; feature/account availability still needs runtime confirmation |
| Cloud sessions | Setup script failure no longer prevents session start | 2.1.314 | Officially documented; surface failure and never report setup as successful |
| Storage | `/storage` and Settings dialog; inspect/remove inactive worktrees and tasks | 2.1.321 | Dirty worktrees need a separate explicit decision; uncommitted changes are lost with the worktree |
| Usage | `/usage` diagnostics; press `f` to request a repair, including `/effort auto` and a proposed `CLAUDE.md` diff | 2.1.321 | Review the generated prompt and exact diff; no automatic file edit without approval |
| Model effort | `ultrathink` requests xhigh effort for one turn | 2.1.311 | Officially documented for Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.1; do not infer Fable 5.2 support |
| Trust | `/auto-mode-setup` proposes trusted repos/domains/storage | 2.1.304 | Command documented; proposal only until operator accepts |
| Permissions | `permissions.blockWritesOutsideWorkingDirectories` | 2.1.314 | Applies to Write/Edit/NotebookEdit; does not constrain shell, MCP, or hooks |
| Session efficiency | Idle compaction after prompt-cache expiry; incremental prompts and summarize-before-model-switch are separate claims | 2.1.314 | Idle compaction documented for idle 200K+ conversations; exact one-hour timing, `/config` toggle and prompt/model-switch details remain unverified |
| Desktop | Restore queued local messages after restart; IDE extension is no longer auto-installed from an IDE terminal | 2.1.321 / 2.1.318 | Preserve ordering and prevent duplicate submission; install/update the extension explicitly via the IDE or `/ide` from an external terminal |
| Model | Fable 5.2 alias `claude-fable-5-2`; reported up to 30% faster than Fable 5.1 | 2.1.321 | Require exact alias and separate usage evidence; Opus 5.5 remains the suggested starting point for typical coding |
| Session efficiency | Lower background-subagent overhead | 2.1.316 | Vendor's ~5% test result is not a per-account guarantee |
| Cloud routines | Per-routine effort selection | 2.1.312 | Officially documented; record model and effort with each routine revision |

The catalog records evidence per capability: official-source-confirmed CLI behavior is `documented_verified`; desktop newsletter claims without a public source match remain `documented_unverified`; account eligibility still requires fresh per-account runtime evidence.

## Account and premium-tier policy

The feature matrix is not a subscription entitlement oracle. The account pipeline must join three independent evidence classes:

1. **Account evidence:** explicitly selected provider account, authentication method/state, and subscription vs API billing mode.
2. **Plan evidence:** plan label, status, source, confidence, captured timestamp, and applicable promotional eligibility.
3. **Capability evidence:** exact model alias, feature availability, current usage state, runtime version, and source timestamp.

Only use an account the operator explicitly connected. Prefer an eligible existing subscription over API billing, but do not silently select between multiple eligible accounts. Never pool quotas, rotate identities, or switch accounts to evade limits. API billing, usage credits, and paid upgrades require a separate explicit approval and budget.

A Pro/Max/Ultra/Team label does not prove Fable availability, cloud entitlement, model access, remaining usage, or concurrency. Use `/model` for the exact currently available model, `/usage` and Settings > Usage for the current usage state, and the provider's billing surface/admin evidence for plan status. Unknown or stale observations require human review. P9 decides account/model eligibility; Phase 13 alone owns concurrency/capacity.

### Fable 5.2 dates and plan treatment

The [official launch-offer terms](https://support.claude.com/en/articles/17506494-claude-fable-5-2-launch-offers) confirm:
- Pro and Team Standard: Fable included up to 50% of weekly usage from November 9 through November 16, 2026 at 23:59 PT, plus one reset for accounts meeting the paid-billing cutoff. After the week, Fable uses usage credits if enabled; the Pro/Team Standard reset also expired November 16.
- Max, Ultra and Team Premium: one to three Fable resets based on subscription duration, if paid billing was in place before November 9, 2026 at 10:00 PT. Resets expire March 8, 2027 at 23:59 PT.
- Team and Enterprise resets also require the organization's billing cutoff and the seat holder to have joined before the cutoff. Only premium seats on legacy seat-based Enterprise qualify; standard legacy seats, self-serve Enterprise, usage-based Enterprise and HIPAA-ready Enterprise are excluded.
- A reset restores previously spent Fable usage; it does not increase the plan limit. Check Settings > Usage for the actual reset.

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

Sources checked: the [official Claude Code changelog](https://code.claude.com/docs/en/changelog), Anthropic's [Fable 5.2 announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2), and the [Fable 5.2 launch-offer terms](https://support.claude.com/en/articles/17506494-claude-fable-5-2-launch-offers).

| Claim | Public-source result | Catalog treatment |
|---|---|---|
| Fable 5.2 and `claude-fable-5-2` | Confirmed in CLI 2.1.321 and Anthropic's announcement | Documented verified; exact model visibility and current allowance still require account evidence |
| Fable speed and model recommendation | Anthropic reports outputs up to 30% faster than Fable 5.1 and recommends Opus 5.5 as the daily starting point for most coding/knowledge tasks | Vendor-reported benchmark, not an individual workload guarantee |
| Fable launch offer | Help Center confirms the Nov 9 paid-billing cutoff, Pro/Team Standard inclusion through Nov 16 at 23:59 PT, reset counts, and Mar 8, 2027 reset expiry | Verified date policy; each account's reset must still appear in Settings > Usage |
| No-repository cloud sessions | CLI 2.1.321 for Anthropic-hosted environments; CLI 2.1.318 for self-hosted environments | Documented verified with host-specific version boundary |
| IDE extension install behavior | CLI 2.1.318 no longer auto-installs/updates the IDE extension from an IDE terminal | Documented verified |
| `permissions.blockWritesOutsideWorkingDirectories` | Confirmed in CLI 2.1.314 | Documented verified; does not constrain shell commands, MCP tools or hooks |
| Idle compaction | CLI 2.1.314 documents idle compaction for conversations over 200K tokens after prompt-cache expiry | Documented verified; the supplied approximately-one-hour timing and `/config` toggle remain unverified |
| One-turn `ultrathink` | CLI 2.1.311 documents xhigh for that turn on Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.1 | Documented verified for listed models; do not infer Fable 5.2 support from the Fable 5.1 entry |
| Cloud setup script failure | CLI 2.1.314 lets web/desktop/mobile cloud sessions start even when setup scripts exit with an error | Documented verified; session start does not mean environment setup succeeded |
| Cloud routine effort selector | CLI 2.1.312 adds effort selection when creating/editing cloud routines | Documented verified |
| `/auto-mode-setup` | CLI 2.1.304 documents the guided setup that reads project/recent sessions | Command verified; the exact generated trust proposal must be reviewed before saving |
| Background-subagent summaries | CLI 2.1.316 documents short-note summaries instead of rereading full progress conversations | Behavior verified; the newsletter's approximately 5% usage saving remains a vendor test, not a guarantee |
| Guided cloud environment wizard, domain approval, protected API-key form; desktop `/storage`; `/usage` press-`f`; exact idle timing/toggle; incremental prompts; summarize-before-switch; queued-message restoration | Not matched to a public CLI changelog entry in this review | Keep documented-unverified until the official desktop changelog or local runtime confirms them |

The catalog-wide `source.verified=false` remains intentional because the supplied newsletter contains both confirmed CLI changes and desktop claims that were not matched to a public changelog entry. Each capability carries its own evidence state and, when documented-verified, an official source reference. A public source proves that a feature shipped; it does not prove that a specific account has the feature enabled or remaining usage.

### Verified Fable tier/usage matrix

| Account tier | Fable 5.2 model entitlement | Current usage gate |
|---|---|---|
| Pro | Fable included only during the expired launch week; afterward usage credits only | Explicit usage-credit opt-in plus fresh authoritative usage |
| Max | Included with a separate Fable weekly limit | Exact model alias plus current authoritative usage; eligible legacy reset is an optional bonus |
| Ultra | Included with a separate Fable weekly limit | Exact model alias plus current authoritative usage; verified Ultra status affects five-hour limits, not Fable model visibility |
| Team Standard | Fable included only during the expired launch week; afterward usage credits only | Exact Team Standard label, admin/organization evidence, usage-credit opt-in and fresh usage |
| Team Premium | Included with a separate Fable weekly limit | Exact Team Premium label, admin/organization evidence and fresh usage; eligible legacy reset is an optional bonus |
| Enterprise | Organization/seat-contract specific | This subscription evaluator does not dispatch Enterprise billing; premium legacy seat reset must be verified separately |

The official launch offer confirms: Pro and Team Standard received Fable inclusion up to 50% of weekly usage from November 9 through November 16, 2026 at 23:59 PT, plus one reset for eligible paid accounts. After November 16, those tiers require usage credits to be enabled. Max, Ultra and Team Premium receive one to three resets based on subscription duration, expiring March 8, 2027 at 23:59 PT. Eligibility requires paid billing before November 9, 2026 at 10:00 PT; Team and Enterprise also require the organization's billing cutoff and seat membership cutoff. Premium seats on legacy seat-based Enterprise are included; standard legacy seats, self-serve Enterprise, usage-based Enterprise and HIPAA-ready Enterprise are excluded. A reset restores previously used allowance; it does not raise plan limits.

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

Cross-checked against the [official Claude Code changelog](https://code.claude.com/docs/en/changelog), Anthropic's [Fable 5.2 announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2), and the [official Fable launch-offer terms](https://support.claude.com/en/articles/17506494-claude-fable-5-2-launch-offers).

**Confirmed by official public sources**
- CLI 2.1.321 adds Fable 5.2 as the default Fable model and the `claude-fable-5-2` alias. Saved Fable 5.1 picks move to Fable on Pro and Max; Team and Enterprise depend on organization enablement. The changelog also describes the Enterprise-seat usage-credit display correction.
- CLI 2.1.321 adds a no-repository option for cloud sessions on Anthropic-hosted environments; CLI 2.1.318 adds it for self-hosted environments.
- CLI 2.1.318 stops automatically installing/updating the IDE extension when launched from an IDE terminal; use `/ide` from an external terminal or the editor's extension view.
- CLI 2.1.314 documents `permissions.blockWritesOutsideWorkingDirectories` and idle compaction for idle 200K+ conversations after prompt-cache expiry.
- Anthropic's November 9 Fable announcement reports outputs up to 30% faster than Fable 5.1 and recommends Opus 5.5 as the daily starting point for most coding/knowledge tasks. This is a vendor comparison, not a guaranteed speedup for a specific workload or account.
- The official Fable launch-offer article confirms the November 9, 2026 10:00 PT paid-billing cutoff, Pro/Team Standard inclusion through November 16 at 23:59 PT, one reset for qualifying Pro/Standard Team accounts, and March 8, 2027 at 23:59 PT expiry for Max/Ultra/Team Premium and premium legacy Enterprise resets.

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

The launch-offer article confirms: Pro and Team Standard received Fable inclusion up to 50% of weekly usage from November 9 through November 16, 2026, plus one reset for accounts paid before November 9 at 10:00 PT; after November 16, these tiers require usage credits to be enabled. Max, Ultra and Team Premium receive one to three resets based on subscription duration, expiring March 8, 2027 at 23:59 PT. Team/Enterprise eligibility uses organization billing and seat-join dates. Legacy Enterprise resets are limited to premium seat-based plans; standard legacy seats, self-serve Enterprise, usage-based Enterprise and HIPAA-ready Enterprise are excluded. A reset restores previously used allowance; it does not raise plan limits. The individual account's Settings > Usage remains the deciding evidence.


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


### Verified Fable tier/usage matrix (captured 2026-11-29)

| Account tier | Fable 5.2 model entitlement | Current usage gate |
|---|---|---|
| Pro | Model may be visible; not included after promotion | Explicit usage-credit opt-in plus fresh authoritative usage |
| Max | Included with a separate Fable weekly limit | Exact model alias plus current authoritative usage; eligible legacy reset is an optional bonus |
| Ultra | Included with a separate Fable weekly limit | Exact model alias plus current authoritative usage; verified Ultra status affects five-hour limits, not Fable model visibility |
| Team Standard | Model may be visible; promotion expired | Exact Team Standard label, admin/organization evidence, usage-credit opt-in and fresh usage |
| Team Premium | Included with a separate Fable weekly limit | Exact Team Premium label, admin/organization evidence and fresh usage; eligible legacy reset is an optional bonus |
| Enterprise | Organization/seat-contract specific | Subscription evaluator does not dispatch Enterprise billing; premium legacy seat reset must be verified separately |

The launch offer is time-limited and does not increase plan limits. Pro/Team Standard inclusion ended November 16, 2026; their reset also expired then. Max/Ultra/Team Premium eligible resets expire March 8, 2027 at 23:59 PT. Reset eligibility requires paid billing before November 9, 2026 at 10:00 PT; Team and Enterprise also require the organization billing cutoff and seat membership cutoff. A model appearing in `/model` proves visibility only, not included allowance or current capacity.


## Running the account-aware release evaluator

The repository now has two deliberately separate account formats:

- `installer/account.py` is the existing Claude-specific plan recommendation helper. It checks the selected plan, billing/auth state, exact aliases from `/model`, and current usage evidence.
- `tools/claude_release_account.py` consumes the provider-neutral P8 snapshot schema (`schemas/account-entitlement-snapshot.schema.json`) so it can join one account's plan, authentication, capability and usage evidence to a release capability. Use its own template; do not pass the Claude-specific installer snapshot to it.

Create a private, unknown-only P8 snapshot:

```bash
python3 tools/claude_release_account.py \
  --template-output ~/.config/ai-dev-kit/accounts/claude-primary.json \
  --account-ref claude-primary
```

Populate the template manually from the signed-in account's Settings > Billing/Usage, `/status`, `/usage`, and `/model`. Never paste credentials, cookies, account emails, raw account IDs, or API keys. For the Fable model check, record a `model_access` capability with value `claude-fable-5-2`. For Pro and Team Standard after November 16, 2026, also record a fresh `tool_access` capability `fable_usage_credits_opted_in` only if usage credits are actually enabled. For an eligible legacy reset, record a `usage_window` capability `fable_limit_reset` with the exact Settings > Usage expiry in `reset_at`.

Run the evaluator:

```bash
python3 tools/claude_release_account.py \
  --capability fable_5_2_model \
  --cli-version 2.1.321 \
  ~/.config/ai-dev-kit/accounts/claude-primary.json

python3 tools/claude_release_account.py \
  --capability fable_reset_for_eligible_legacy_subscribers \
  --cli-version 2.1.321 \
  ~/.config/ai-dev-kit/accounts/claude-primary.json
```

The evaluator checks per-capability official source status, exact plan tier, billing mode, fresh authentication, exact feature/model evidence, credit opt-in where required, authoritative usage no older than 15 minutes, and the installed CLI minimum. It returns `conditional` for capabilities whose only source is the supplied newsletter (including the desktop setup wizard, `/storage`, and `/usage` repair UI) even if the account has a paid tier. This is intentional: account premium level never overrides missing product evidence.

When multiple accounts qualify, the report returns `operator_must_choose`; it does not automatically switch identities, rotate accounts, pool quotas, or fall back to API billing. A single eligible account is surfaced as a candidate only; this tool never dispatches a task. Real snapshots must remain outside Git.

## Account-aware runtime readiness

The release adoption plan is paired with an offline evaluator that consumes two independent private inputs:

- The existing P8 account snapshot establishes opaque account identity, subscription billing mode, verified plan tier/label, account availability, and authentication freshness.
- The runtime-evidence record captures installed Claude Code version, supported surfaces/commands, exact feature/model observations, current usage, and billing/reset evidence.

A plan label is not proof of a feature. Dispatch also rejects operator-asserted-only authentication, plan, or runtime-version provenance; those observations may be recorded for review but cannot authorize readiness. Cloud environment setup is gated to active, verified Pro, Max, or Ultra subscription accounts, a current runtime feature observation, and fresh authoritative usage. Fable 5.2 requires the exact claude-fable-5-2 model alias and a separate billing gate. Pro/Team Standard's promotional allowance is expired. Max/Ultra/Team Premium have included Fable usage with a separate weekly limit; legacy reset eligibility is an optional bonus and is confirmed separately in current Settings > Usage evidence. Explicitly enabled usage credits are a separate opt-in billing path. Team Premium requires the exact verified label; generic Team and Team Standard do not inherit Premium reset eligibility.

Run the evaluator locally with private evidence files:

```bash
python3 tools/claude_code_release_readiness.py validate-runtime-evidence /path/to/runtime-evidence.json
python3 tools/claude_code_release_readiness.py report \
  --account-snapshot /path/to/claude-primary.json --runtime-evidence /path/to/claude-primary-runtime.json \
  --account-snapshot /path/to/claude-secondary.json --runtime-evidence /path/to/claude-secondary-runtime.json
```

The report is advisory and fail-closed. It does not read credentials, call provider APIs, launch Claude, enable credits, start cloud sessions, change settings, or delete worktrees. Unknown/stale evidence remains blocked or conditional. The report evaluates each explicitly connected account separately and returns eligible account aliases per dispatchable feature. If more than one account is eligible for the same feature, it marks that feature as requiring operator choice and provides no recommended account. It never selects, rotates, or pools accounts automatically.

### Runtime readiness implementation subphases

| Subphase | Deliverable | State |
|---|---|---|
| R2.1 | Reuse P8 account snapshot and plan evidence | Staged |
| R2.2 | Runtime evidence schema and freshness validation | Staged |
| R2.3 | Per-feature readiness for cloud setup, Fable, and desktop/CLI features | Staged |
| R2.4 | Synthetic regression coverage and CI | Staged |
| R2.5 | Real account/runtime verification and operator sign-off | Planned |

**Readiness artifacts: 4/5 (80%). Accepted: 0/5. Live account/runtime evidence: 0.**

**Inventory integration boundary:** this evaluator currently accepts the provider-neutral P8 account snapshot defined by PR #93 plus one runtime-evidence file per account. It does not accept the Phase 11 PR #98 inventory or the Claude-specific installer/account.py snapshot directly. PR #109 is still reconciling the canonical private inventory and P8 contract ownership. Do not copy or convert a populated private inventory into another schema until that decision is reviewed; the adapter is a follow-up to that canonicalization, not a second inventory.


### Private runtime-evidence template (R5.1)

Create an unknown-only runtime-evidence file on the machine running Claude Code:

```bash
python3 tools/claude_code_release_readiness.py template-runtime-evidence \
  --output "$HOME/.config/ai-dev-kit/accounts/claude-runtime-evidence.json"
```

The command creates a private parent directory (mode `0700`), writes the file with
mode `0600`, refuses overwrite and symlink paths, and refuses paths inside this
repository. All unknown feature/model/usage/billing observations keep a null
`verified_at`; the timestamp is populated only after an actual observation. The
template itself does not run Claude, inspect browser sessions, or read account
credentials.

Fill the template only with facts you manually verify: CLI version, supported surfaces
and commands, feature observations and timestamps, the exact `claude-fable-5-2` alias,
current usage, usage-credit opt-in, and Settings > Usage reset eligibility. Leave
anything you cannot verify as `unknown`. Do not paste raw terminal transcripts,
account emails, IDs, API keys, OAuth tokens, cookies, or billing screenshots.

Then run `validate-runtime-evidence` and the readiness `report` command above. A
valid template is not an eligible account: the evaluator remains fail-closed until
real account and runtime observations replace the unknown values.

R5 is split into three operator-facing steps: **R5.1 private template and schema
validation** (this PR), **R5.2 sanitized account evidence**, and **R5.3 live runtime
feature probes plus owner sign-off**. R5.2 and R5.3 remain pending.
