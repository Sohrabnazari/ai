# Phase 12 P8 — Claude account plan and entitlement-aware capability gating

## Objective

Adapt the workflow to the Claude account plan actually available, without assuming a subscription label guarantees a model, Agent Teams, concurrency, or remaining quota. P8 adds an offline-first, operator-confirmed plan snapshot and conservative capability evaluator.

## Account plan capture

1. Sign in to Claude Code on the target machine using the account intended for this workflow.
2. Open the official Claude account settings/billing page yourself and confirm the displayed plan.
3. Record only the plan tier in a local snapshot. Do not copy email, account ID, billing data, screenshots, OAuth/session files, cookies, or API keys into this repository.
4. Keep the snapshot local/private. The committed example is synthetic and used only by tests.
5. Refresh the snapshot within seven days; expired or unknown snapshots fall back to the baseline profile.

Supported plan labels: free, pro, max_5x, max_20x, team, enterprise, unknown. These labels are descriptive; P8 does not encode quota multipliers or infer exact feature availability from a plan name.

## Commands

~~~bash
python3 tools/claude_entitlements.py validate registry/claude-account-entitlement.example.json
python3 tools/claude_entitlements.py evaluate registry/claude-account-entitlement.example.json
python3 tests/machine/test_claude_entitlements.py
~~~

Use the synthetic example only for validation. For a real account, create a private copy in the local config directory and populate the plan after operator confirmation. Do not commit real snapshots.

## Capability resolution

- Plan tier is account metadata, not a model router.
- Optional capabilities require explicit evidence. model:* capabilities additionally require a passed P6 runtime evidence record.
- Unknown, stale, future-dated, or unsupported evidence disables optional capabilities and returns baseline_only.
- P7 remains the only source of subscription usage/remaining allowance. P8 never estimates quota from plan, tokens, time, or API-equivalent cost.
- P7 controls concurrency and pause/resume. P8 cannot raise its two-session safety cap.
- No automatic account switching, API billing fallback, or external-provider fallback is permitted.
- The evaluator stores no account email, account ID, raw account page, payment data, OAuth/session state, or credentials.

## Milestones and progress

| Sub-phase | Deliverable | State |
|---|---|---|
| 1 | Versioned plan/entitlement schema | In progress |
| 2 | Conservative plan-to-capability policy | In progress |
| 3 | Offline validator and evaluator | In progress |
| 4 | Synthetic fixture, regression tests, CI | In progress |
| 5 | Local account-status integration and real-machine verification | Planned |

P8 contract implementation is in progress. No live account was inspected, no real plan snapshot was generated, and no runtime entitlement API is claimed. P8 cannot be considered complete until local account-plan capture is verified on a real Claude Code installation and stale/unknown behavior is exercised.

## Non-goals

- Scraping undocumented Anthropic endpoints or browser sessions.
- Extracting subscription credentials or sharing sessions between machines.
- Treating Max 5x/20x as guaranteed token budgets or concurrency multipliers.
- Enabling Opus, Agent Teams, or subagents solely because a plan name suggests eligibility.
- Replacing the P6 runtime evidence registry or P7 authoritative usage gate.
