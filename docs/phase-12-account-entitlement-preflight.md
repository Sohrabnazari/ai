# Phase 12 P8 — Claude account entitlement preflight

## Objective

Capture the currently available Claude subscription tier and observed weekly allowance before selecting a Claude Code execution profile. This is a local, operator-confirmed preflight for one Claude Ultra subscription; it is not a quota API, credential inspector, or account proxy.

## Why this exists

The Phase 11 and P7 contracts correctly distinguish measured tokens from authoritative subscription allowance, but they do not establish which plan is active on a developer's machine. P8 closes that local setup gap without scraping private endpoints or collecting OAuth/session credentials.

Anthropic currently documents Ultra as 10x Pro weekly usage. Verified Ultra accounts do not have a five-hour session bar; an account that still shows the Current session bar is not yet verified for that benefit. The weekly usage limit remains, and Max/Ultra have a separate Fable weekly limit. Plan usage is shared across Claude and Claude Code surfaces. Limits may change, so the local snapshot is time-bounded and manually observed.

## Source of truth and limits

- Confirm the subscription tier on your Claude account plan/billing page.
- Open [Claude Settings > Usage](https://claude.ai/settings/usage) while signed in to the same account and record weekly usage/reset and the Ultra verification indicator.
- For Ultra verification, the absence of a Current session bar indicates verified Ultra status. A visible bar means a temporary limit still applies.
- Record whether Usage credits are enabled. Usage credits switch to pay-as-you-go pricing after included limits are exhausted; P8 blocks that path.
- Monthly API credits are separate from subscription usage and are never counted as included Claude Code allowance.
- P8 does not read account cookies, OAuth tokens, local Claude session files, or private endpoints. It does not log in or make network requests.

Official references:
- [Ultra plan and verification](https://support.claude.com/en/articles/17728952-what-is-the-ultra-plan)
- [Usage and length limits](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work)
- [Claude Code subscription login and billing](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)
- [Claude Code authentication restrictions](https://code.claude.com/docs/en/legal-and-compliance#authentication-and-credential-use)

## Commands

~~~bash
python3 tools/claude_entitlements.py capture
python3 tools/claude_entitlements.py status
python3 tools/claude_entitlements.py validate ~/.config/ai-dev-kit/claude/entitlement.json
~~~

Capture asks the operator to transcribe the visible plan/usage values. It checks only whether the claude executable exists, runs claude --version, and tests for the presence (never the value) of API-key/provider override environment variables. It does not test authentication or prove that a subscription token is active.

The default file is $XDG_CONFIG_HOME/ai-dev-kit/claude/entitlement.json (or ~/.config/...). The directory is set to mode 0700 and the file to 0600 where supported. Existing snapshots are not overwritten unless --overwrite is explicit. The local file is not committed or uploaded.

## Decisions and thresholds

| Decision | Rule |
|---|---|
| eligible | Ultra manually confirmed, verified status confirmed, subscription sign-in confirmed by operator, Usage credits off, no API/provider override environment, CLI/version found, fresh usage observation below 80% |
| needs_review | Plan is not Ultra/unknown, verification unknown or temporary, missing usage, unknown Usage credits state, missing CLI version, or snapshot older than 24 hours |
| pause | Weekly usage is at or above the local 95% pause threshold |
| blocked | Subscription sign-in not confirmed, API-key/token environment present, provider override present, or Usage credits enabled |

The 80% review and 95% pause values are local safety thresholds, not Anthropic-published plan limits. They do not predict how many tokens/tasks remain. The tool never derives quota from token counts or API-equivalent costs.

## Relationship to P7 and runtime ownership

P8 adds a local entitlement observation. It reuses P7's authoritative usage-gate semantics and does not create a second usage ledger, scheduler, or recovery state machine. A future AI Coding Hub runtime may consume a sanitized snapshot reference, but it must not collect or intermediate Claude subscription credentials.

Anthropic's terms require the unmodified Claude Code binary and the end user's own authentication flow. A third-party service must not use Claude subscription credentials or OAuth tokens on behalf of the user. The Hub integration must therefore run Claude Code in a user-controlled local environment or use a separately authorized API agreement; the latter is outside this Claude Ultra-only profile.

## P8 subphases

| Subphase | Deliverable | State |
|---|---|---|
| 1 | Entitlement snapshot schema and policy | Added |
| 2 | Local-only capture/status/validation CLI | Added |
| 3 | Synthetic fixture and regression tests | Added |
| 4 | Isolated CI validation workflow | Added |
| 5 | Run on the user's machine and verify actual plan/usage | Pending user execution |

P8 artifact delivery: 4/5 (80%). Actual account verification: 0/1. No account tier or remaining allowance is claimed until the local capture is run by the account owner.

## Privacy

Never commit the generated entitlement JSON. It contains private usage observations even though it excludes account IDs and credentials. The checked-in fixture is synthetic and must not be mistaken for a real account snapshot.
