# Phase 12 P8 — Offline-first account entitlements and premium-aware routing

## Goal

Use the active Claude subscription plan as one input to routing without confusing plan tier, model availability, or remaining usage. The design supports one Claude subscription identity and never switches accounts to multiply quota.

## Three independent evidence domains

| Domain | Source of truth | What it can authorize |
|---|---|---|
| Account plan and product entitlements | Official account source when exposed; otherwise a short-lived operator-confirmed snapshot | Plan-level Claude Code, subagent and feature eligibility |
| Runtime model capabilities | P6 capability evidence from the installed Claude Code CLI | Which model aliases and runtime features actually work on this host |
| Remaining usage / rate limits | P7 authoritative account usage gate | Whether a run may continue now, pause, or require human review |

A plan tier does not prove a model is available. A model being available does not prove remaining usage. Token totals, API-equivalent estimates, subscription price, and plan labels are never treated as quota.

## Offline-first snapshot lifecycle

1. Read an allowlisted local entitlement snapshot from the user's private configuration directory.
2. Prefer an official account/product source if one is supported and available.
3. If no authoritative source is exposed, allow the operator to confirm the plan tier after checking the account UI. Mark it as operator-confirmed with manual confidence; never relabel it authoritative.
4. Cache the snapshot locally with observation and expiry timestamps. The default maximum age is 24 hours.
5. When offline, reuse only an unexpired snapshot. An expired, future-dated, unknown, or malformed snapshot requires human review and enables no model tiers.
6. Intersect plan-declared model tiers with P6 runtime-verified model tiers. The intersection is the only eligible model set.
7. Before every run and resume, pass through P7's authoritative usage gate. Manual plan confirmation cannot authorize usage or override a limit.

The 24-hour window is a conservative default for cached plan metadata, not a subscription quota reset interval.

## Privacy and billing

- Keep the snapshot under a user-private XDG configuration path in the runtime host, never in the public repository or project checkout.
- Do not store account IDs, emails, OAuth/session tokens, cookies, credentials, raw usage exports, raw prompts, or session IDs.
- Do not scrape private web pages, reverse-engineer undocumented endpoints, or use browser cookies as an account API.
- No API billing, API-key fallback, external provider fallback, or subscription identity switching.
- Do not encode plan-specific token quotas, reset times, or concurrency promises in static policy.
- Plan entitlement and usage allowance are separate data classes; P7 remains the only usage gate.

## Contracts and implementation

- Schema: schemas/claude-account-entitlement.schema.json
- Policy: registry/claude-entitlement-policy.json
- Synthetic fixture: registry/claude-account-entitlement.example.json
- Validator/evaluator: tools/claude_entitlements.py
- Regression suite: tests/machine/test_claude_entitlements.py

Example commands:

~~~bash
python3 tools/claude_entitlements.py
python3 tests/machine/test_claude_entitlements.py
python3 tools/claude_entitlements.py ~/.config/ai-dev-kit/entitlements/claude.json --runtime ~/.local/share/ai-dev-kit/runtime-evidence/claude-capabilities.json
~~~

The committed fixture is synthetic. It is not a real account snapshot and does not verify any user's Claude plan. The runtime paths shown above are private and must not be committed.

## P8 milestones

| Step | Deliverable | State |
|---|---|---|
| 1 | Entitlement schema and strict privacy boundary | Implemented |
| 2 | Offline-first snapshot policy and expiry semantics | Implemented |
| 3 | Plan/runtime capability intersection | Implemented |
| 4 | P7 usage-gate integration boundary | Contracted; runtime pending |
| 5 | Validator and regression tests | Implemented in branch; CI pending |
| 6 | Private local snapshot reader/writer and official source adapter | Planned |
| 7 | Real-account verification and host smoke test | Blocked on user-side account check and local runtime |

**P8 artifact delivery: 5/7 steps (71.4%). Runtime verification: 0/2 steps.** This is a deliverable count, not an effort-weighted completion estimate.

## Safety acceptance

- Unknown, expired, or future-dated snapshots never enable model tiers.
- Manual confirmation can establish a local plan label but is not authoritative usage evidence.
- Eligible model tiers equal the intersection of plan declarations and P6 runtime evidence.
- P7 usage gating is required before every run and resume.
- No account identifiers, credentials, session IDs, or raw usage data are stored.
- No unsupported account API, private-page scraping, or hidden billing fallback is introduced.
