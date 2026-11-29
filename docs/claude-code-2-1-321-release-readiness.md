# Claude Code 2.1.321 release readiness

## Scope and source

This workstream turns the supplied Claude Code release notes into reusable, testable capability policy. It covers cloud environment setup, cloud sessions without a repository, local storage cleanup, usage remediation, idle compaction, queued-message recovery, model switching, one-turn ultrathink, auto-mode trust setup, and write-boundary settings.

The public kit contains contracts, policy and offline validation only. It does not log in to Anthropic, read local Claude credentials, inspect browser sessions, call undocumented endpoints, or store a real account snapshot. The separate AI Coding Hub owns live account adapters, session execution, usage observations and dispatch.

## Reuse existing account work

- P8 / PR #93 owns the provider-neutral account snapshot, Claude plan catalog and subscription/API billing boundary.
- Phase 13 / PR #107 owns local-private account inventory and operator-guided plan capture.
- P7 / PR #81 remains the authoritative usage and pause/resume gate.
- This release layer consumes those contracts; it does not add another account registry, usage ledger, router or credential reader.

A plan name is descriptive evidence, not proof of a particular feature, model alias, quota or remaining usage. Use an opaque account_ref from the P8 snapshot and keep the populated snapshot outside Git.

## Capability and plan policy

### Cloud environment setup

The supplied release notes identify Pro, Max and Ultra as eligible tiers. This is a published baseline, not a per-account guarantee. A positive decision requires:

1. A Claude Code subscription account explicitly marked available and authenticated.
2. Fresh plan evidence showing active Pro, Max or Ultra (unknown/team/enterprise tiers remain needs_human unless independently documented).
3. Runtime version 2.1.321 or later.
4. A fresh runtime observation that cloud environment setup is actually available to that account.
5. Fresh authoritative usage evidence before dispatching a cloud task.

Domain/network additions require approval. API keys must be entered through the dedicated secret form; never put key material in prompts, repository files, logs or evidence. Persist references to approved secrets, not their values. The setup can be reused by later sessions. A setup script failing no longer necessarily prevents the session from starting; the operator must still verify dependencies and application readiness.

The no-repository cloud-session option was introduced in 2.1.318. Treat it as a separately observed runtime feature; do not infer it from Pro/Max/Ultra alone.

### Fable 5.2 and model selection

The supplied announcement says Fable 5.2 is available through /model claude-fable-5-2 on Claude Code 2.1.321 or later, with a vendor-claimed up-to-30% speed improvement over Fable 5.1 for open-ended tasks. This is not an independent benchmark. The announcement recommends Opus 5.5 as the starting point for most coding.

The promotion dates in the announcement are already partly elapsed as of 2026-11-29:

- Pro and Team Standard's up-to-50%-weekly-limit promotion ended November 16, 2026. Do not advertise it as active.
- Max, Ultra and Team Premium reset eligibility is described through March 8, 2027, but only for subscribers who were paid before November 9, 2026 at 10:00 a.m. Pacific. Confirm the reset in Settings > Usage; never infer it from the plan label.
- After the promotion, usage credits are a separate, opt-in billing path. Do not enable credits or incur paid usage automatically.

Fable can be selected only when the exact alias appears in the authenticated account's current /model list and the account's billing/usage gate permits the run. Model alias presence does not establish remaining quota.

### Local storage: /storage

The desktop dialog reports session/worktree storage and can remove inactive worktrees/tasks. Removing a worktree removes its uncommitted changes. Before cleanup:

- Inspect dirty status and surface the affected worktree/path.
- Require explicit confirmation for each dirty worktree.
- Do not imply that sessions, conversations or branches are removed by this action.
- Refresh the storage report after cleanup; do not estimate reclaimed space before the app reports it.

The release does not authorize unattended worktree deletion or cleanup of arbitrary directories.

### Usage remediation: /usage

The CLI shows what is consuming the plan and may offer a fix flow. Pressing f delegates a remediation attempt to Claude. Treat every suggested setting or CLAUDE.md change as a patch requiring diff review and operator approval. Do not silently rewrite project instructions or alter persistent effort settings.

Idle compaction is intended to preserve prompt-cache efficiency. The release notes describe automatic compaction after long inactivity (about one hour near cache expiry), with a disable control in /config. VS Code and desktop Code-tab support is described for conversations over 200K tokens.

### Auto-mode trust setup

/auto-mode-setup drafts trusted repositories, domains and cloud-storage targets from project context and recent commands. Recent use is not consent. Display the exact allowlist, reject broad wildcards by default, and require explicit operator approval before writing ~/.claude/settings.json.

### Other compatibility notes

- Queued messages are restored after desktop app restart/update/crash for local sessions.
- Most requests now send only new messages instead of retransmitting the full conversation.
- Model switching may summarize a long conversation before the switch.
- Cloud routines expose an effort-level selector when creating or editing a routine.
- IDE extensions are no longer installed automatically from an IDE terminal; use /ide from an outside terminal or the editor's extension view to install/update.
- Fork subagents inherit the full conversation and are the default in desktop and VS Code; terminal already used this default.
- permissions.blockWritesOutsideWorkingDirectories blocks Write/Edit/NotebookEdit outside working directories, but does not constrain shell commands, MCP tools or hooks. Those need independent permission boundaries.
- Background subagent efficiency and all speed/usage claims remain vendor-reported until measured in a controlled benchmark.


## Engineering workflow practices highlighted in the release notes

The release also highlights two useful operating patterns that fit the existing Engineering OS workflow:

- Delegate reversible implementation choices up front, record the choices made, and return for review. Keep irreversible actions, external communication, billing changes, production operations and trust-boundary changes behind explicit approval.
- Test design extensibility with a throwaway implementation in a separate worktree. Keep it deliberately small, record where the design obstructs the experiment, then remove the worktree only after checking for uncommitted work. Do not merge the spike into the product branch by default.

The repository already owns the shared review workflow; this release branch does not introduce a second review lifecycle.

## Evidence format and command

Runtime evidence is separate from the P8 account snapshot. It records only a sanitized runtime version, surfaces, feature/model availability, usage state and billing opt-ins.

    python3 tools/claude_code_release_readiness.py validate-runtime-evidence /path/to/runtime-evidence.json
    python3 tools/claude_code_release_readiness.py report --account-snapshot /path/to/private-claude-account-snapshot.json --runtime-evidence /path/to/private-claude-runtime-evidence.json

Keep both populated inputs outside this repository. Use a synthetic fixture for CI. The report is advisory: it does not launch Claude Code, start a cloud session, change settings, delete worktrees, enable usage credits or select a model.

## Five-phase workstream and progress

| Phase | Scope | State |
|---|---|---|
| R1 | Release inventory and compatibility mapping | Artifact staged |
| R2 | Tier-aware entitlement and model policy | Artifact staged |
| R3 | Runtime evidence contract and readiness evaluator | In progress |
| R4 | Regression tests, CI and operator documentation | In progress |
| R5 | Live account and runtime verification | Planned |

**Progress:** 4/5 phases have artifacts staged (80% artifact coverage); 0/5 are accepted complete pending PR review. Live account/runtime verification is 0/1. Artifact coverage is not a claim of runtime readiness or effort completion.

    xychart-beta
      title "Claude Code 2.1.321 workstream"
      x-axis ["Artifact staged", "In progress", "Planned", "Accepted"]
      y-axis "Phases" 0 --> 5
      bar [2, 2, 1, 0]

## Acceptance gates

- [ ] P8 account snapshot is validated and contains no identifying/credential fields.
- [ ] Runtime version and each capability are freshly observed.
- [ ] Cloud setup is limited to verified active Pro/Max/Ultra accounts; unknown tiers require review.
- [ ] Cloud dispatch requires a fresh authoritative usage signal.
- [ ] Fable alias and billing eligibility are confirmed in the account UI.
- [ ] Usage credits are never enabled automatically.
- [ ] Dirty worktree deletion, trust allowlist changes and config edits require explicit approval.
- [ ] Local runtime smoke tests and a real account review are recorded outside this public repository.
- [ ] No account switching, quota pooling, API fallback or automatic plan upgrade is introduced.

## Review requested

Please review the feature matrix, expired Pro/Team Standard promotion handling, Max/Ultra/Team Premium reset attestation, and the safety gates for /storage, /usage and /auto-mode-setup. Do not merge until reviewed and CI passes.
