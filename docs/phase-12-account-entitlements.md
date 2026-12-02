# Phase 12 P8 — verified account entitlements and adaptive capability routing

## Objective
Discover the Claude subscription tier and features actually available to the authenticated account, then make capability decisions from fresh, verified evidence. P8 is not a quota monitor or authentication manager.

## Audit and reuse
- P7 defines the authoritative usage gate and recovery state machine (PR #81); P8 reuses it and adds no usage ledger.
- Phase 11 defines model capability discovery, routing policy, and usage telemetry (PR #37); P8 consumes those contracts rather than creating a second model router.
- P6 records runtime capability evidence. A plan tier never substitutes for a runtime model/capability probe.
- Existing P8/P13-named branches were inspected. They point to the P7 commit and contain no separate entitlement implementation or matching PR.

## Evidence contract
A local snapshot records account mode (Claude subscription, API key, third-party provider, or unknown), plan tier (Free, Pro, Max, Ultra, Team, Enterprise, Console, or unknown), explicit plan verification/source, per-feature eligibility (eligible, ineligible, unknown), source/timestamp, and an optional SHA-256 account-reference digest. It never stores an email, account ID, token, credential, raw CLI output, or usage amount.

The snapshot is an operator attestation from visible Claude account settings/status or an organization administrator. The tool does not inspect OAuth files, cookies, browser storage, environment variables, local Claude databases, or undocumented Anthropic endpoints. The example fixture is deliberately unknown and cannot authorize work.

## Decision policy
1. Require Claude subscription authentication; API-key and third-party-provider modes are denied for this profile.
2. Require a known, explicitly verified plan tier and current evidence (default maximum age: 7 days).
3. Require a separate, fresh, verified entitlement for every requested feature. Plan names alone do not imply feature access.
4. Unknown, missing, stale, expired, or unverified evidence returns needs_human.
5. Explicitly ineligible capabilities return deny.
6. eligible means only that the feature entitlement is confirmed. Model execution still requires P6 runtime capability evidence and Phase 11 risk/capability routing.
7. Remaining allowance, reset time, usage percentages, and quota values are not stored or inferred. P7 remains the only authority for continue/pause decisions.

## CLI
~~~bash
python3 tools/claude_entitlements.py validate registry/claude-account-entitlements.example.json
python3 tools/claude_entitlements.py report registry/claude-account-entitlements.example.json
python3 tools/claude_entitlements.py decide registry/claude-account-entitlements.example.json --capability cloud_sessions
python3 tests/machine/test_claude_entitlements.py
~~~

To create a real local snapshot, copy the example and fill it from the account's visible plan and feature settings. Set plan_verified only after checking the source. Set a feature verified only when access is explicitly visible or confirmed by an administrator. Do not commit personal account data or usage exports.

## Adaptive routing boundary
Entitlement is a gate, not a tier-to-model lookup table. A Max or Ultra label does not prove a model alias, beta feature, concurrency level, or quota is available. The router must intersect current P8 entitlement evidence, P6/Phase 11 runtime capability evidence, Phase 11 task risk policy, and P7 authoritative usage evidence. Unknown evidence requires human review or a safe lower-capability plan. Never silently switch to API billing, another provider, or another subscription identity.

## Privacy
No credentials, OAuth/session tokens, raw account identifiers, raw CLI output, raw usage exports, or private paths are persisted. Account references are optional SHA-256 digests. Evidence expires and must be refreshed. Synthetic fixtures do not count as live account verification.

## P8 implementation phases
| Sub-phase | Deliverable | State |
|---|---|---|
| 1 | Account/plan evidence schema and privacy contract | Implemented |
| 2 | Capability evidence and source freshness rules | Implemented |
| 3 | Fail-closed entitlement decision engine | Implemented |
| 4 | CLI validate/report/decide commands | Implemented |
| 5 | Synthetic regression tests, CI, roadmap and docs | In progress pending CI |
| 6 | Live account-source adapter and authenticated verification | Planned; requires a documented supported source |

**P8 contract phases: 4/6 implemented (66.7%); CI pending; live account verification 0/5.**

## Phase 12 progress
Phase 12 now contains 8 milestones (P1–P8). P1–P8 are implementation tracks; none is accepted complete until review and exit gates pass. P5/P6 still have competing drafts; P7 is PR #81; P8 is this draft.

~~~mermaid
xychart-beta
  title "Phase 12 milestone state"
  x-axis ["In progress", "Planned", "Accepted complete"]
  y-axis "Milestones" 0 --> 8
  bar [8, 0, 0]
~~~

~~~mermaid
xychart-beta
  title "P8 sub-phase delivery"
  x-axis ["Contract", "CLI", "CI", "Live account"]
  y-axis "Sub-phases" 0 --> 6
  bar [3, 1, 1, 1]
~~~

Charts describe tracked implementation state, not verified production capability. Live account adapter remains planned because no supported public subscription-entitlement API is established by this repository.
