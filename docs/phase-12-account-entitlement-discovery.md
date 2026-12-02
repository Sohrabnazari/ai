# Phase 12 P8 — Offline-first account entitlement discovery

## Goal
Choose Claude Code execution paths from the account tier and feature eligibility actually observed on the local machine. A plan name is not proof that every feature works; API credentials are not a subscription; separate account slots never imply pooled quota.

This is a contract and local evidence workflow in the reusable distribution repository. It does not log in, switch accounts, inspect credential stores, scrape private endpoints, or run paid tasks.

## Evidence collection
1. Complete first-party authentication through Claude Code's normal interactive flow.
2. Inspect the interactive /status surface and account settings manually. Record only the plan tier and a SHA-256 digest of a separately retained, redacted evidence note.
3. Distinguish claude.ai subscription, Anthropic API, third-party provider, and unknown authentication. API and third-party auth cannot claim a Claude subscription tier.
4. Record capabilities individually as available, unavailable, conditional, unknown, or not_tested. Plan documentation is eligibility evidence, not proof of local runtime support.
5. Never infer remaining usage, reset time, concurrency, or quota from plan tier. P7 remains the authoritative usage gate.

## Documented eligibility snapshot
| Capability | Published eligibility/conditions | Local verification |
|---|---|---|
| Claude Code subscription | Free, Pro, Max, Ultra, Team, Enterprise subscription auth | Local interactive sign-in |
| Cloud sessions | Pro, Max, Ultra, Team, Enterprise; Enterprise may require eligible seats/roles | Verify account, org role and CLI |
| CLI computer use | Pro, Max, Ultra; macOS and interactive; not Team/Enterprise | Verify OS, /mcp exposure and permission |
| Subagents | Runtime capability; plan tier alone is insufficient | CLI smoke test |
| Agent Teams | Runtime/version/config dependent | Explicit opt-in smoke test |
| Session resume/teleport | First-party claude.ai subscription authentication | Same-account CLI smoke test |
| Structured output | CLI/version dependent | Local schema-output smoke test |

Official sources:
- https://code.claude.com/docs/en/claude-code-on-the-web
- https://code.claude.com/docs/en/computer-use
- https://code.claude.com/docs/en/settings
- https://code.claude.com/docs/en/legal-and-compliance

Recheck the official matrix before enabling a feature; eligibility can change.

## Policy
- Unknown plan/auth means premium-only routes stay disabled.
- API-key or third-party auth keeps subscription tier unknown.
- A plan matrix can mark a feature conditional, never automatically available.
- Local smoke evidence is required before routing work to a capability.
- No account switching, quota pooling, API fallback, or automatic upgrade.
- Account slots remain independent; no shared allowance or concurrency is inferred.
- P7's authoritative usage gate remains the only subscription-usage decision source.

## Acceptance gates
1. Schema/validator reject secrets, account IDs, raw evidence and unsupported plan/auth combinations.
2. Unknown evidence never enables premium features.
3. API/third-party auth cannot claim a subscription tier.
4. Conditional features require conditions; available features require evidence.
5. Synthetic fixtures and negative tests pass.
6. CI performs no login, credential read, network request, account switch or paid execution.

## P8 progress
| Step | Deliverable | State |
|---|---|---|
| 1 | Plan/auth and capability evidence model | Added |
| 2 | Strict schema and unverified example | Added |
| 3 | Offline validator and synthetic fixture | Added |
| 4 | Regression tests, docs and CI | Added; CI pending |
| 5 | Local operator collection and real account smoke evidence | Not run; requires user action |

**P8 contract delivery: 4/5 (80%). Real account evidence: 0/1.** This is artifact progress only, not evidence of a real account tier, quota or capability.

## Phase 12 progress
Phase 12 has **8 milestones (P1–P8)**. P1–P7 remain in progress in their existing draft PR stack; P8 artifacts are staged here. **Accepted completion: 0/8.**

~~~mermaid
xychart-beta
 title "Phase 12 milestone state"
 x-axis ["Accepted","In progress / draft","Planned"]
 y-axis "Milestones" 0 --> 8
 bar [0,8,0]
~~~
