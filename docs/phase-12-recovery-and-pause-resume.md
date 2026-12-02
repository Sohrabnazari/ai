# Phase 12 P7 — usage-aware orchestration, pause/resume, and recovery

## Scope

P7 defines the durable contracts and policy for pausing and recovering Claude Code subscription runs. This repository remains the distribution/contract layer; the actual scheduler, encrypted local state store, and Claude Code runtime integration belong in the AI Coding Hub/runtime.

P7 reuses the Phase 11 usage-event schema and the Phase 12 P6 runtime capability ledger. It does not create a second usage ledger, infer subscription quota from token counts, or claim that a live scheduler exists.

## Contract artifacts

- Checkpoint: schemas/claude-run-checkpoint.schema.json
- Usage gate: schemas/claude-usage-gate-decision.schema.json
- Append-only event: schemas/claude-run-recovery-event.schema.json
- Policy: registry/claude-recovery-policy.json
- Synthetic fixtures: tests/platform/fixtures/claude-run-*.example.json
- Validator: tools/claude_recovery_contracts.py
- Regression tests: tests/machine/test_claude_recovery_contracts.py

## Usage gate rules

| Signal | Required evidence | Decision |
|---|---|---|
| Available | Authoritative account usage source, current and available | Continue may be considered |
| Near limit | Authoritative account usage source | Pause or request human review; no quota extrapolation |
| Limit reached | Authoritative account usage source | Pause; no automatic resume |
| Unknown / unavailable | Missing, stale, estimated, or non-authoritative source | Needs human; do not infer remaining allowance |
| API-equivalent estimate | Never an allowance signal | Never use to continue, pause, or bill a subscription run |

Token telemetry and API-equivalent estimates remain diagnostics. They are not subscription allowance. If no authoritative account usage source is exposed, the safe result is unknown and human review, not a guessed quota.

## Recovery state machine

~~~mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running: start
  running --> paused: authoritative usage limit / operator pause
  running --> needs_review: unknown usage / workspace drift / repeated failure
  running --> completed: verified success
  running --> failed: terminal failure
  running --> cancelled: operator cancel
  paused --> resume_pending: human approval
  needs_review --> resume_pending: human approval
  needs_review --> paused: checkpoint preserved
  needs_review --> failed: human decision
  needs_review --> cancelled: human decision
  paused --> cancelled: operator cancel
  resume_pending --> running: runtime revalidates and resumes
  resume_pending --> needs_review: revalidation failed
~~~

There is no direct paused-to-running transition. Every resume passes through a human-approved resume_pending state, then the runtime revalidates the checkpoint and workspace before dispatch.

## Checkpoint contents and privacy

A checkpoint records identifiers, immutable Git references, an owner-files digest, optional patch digest, bounded attempt counters, runtime version/capability snapshot reference, and hashes of local artifacts.

- Raw prompts, raw model output, credentials, OAuth/session IDs, private paths, and environment values are prohibited.
- A same-session resume may be selected only when P6's session capability is smoke-tested as passed. The checkpoint stores only a SHA-256 reference to a session handle held in local private storage; the raw session ID never enters the repository contract.
- If P6 session resume is not verified, use a fresh session with a sanitized checkpoint summary or require manual recovery.
- Dirty workspaces require a captured patch digest. Conflicted or changed owner-file scopes require review; never clean or overwrite them automatically.
- Local checkpoint payloads and session handles must be stored outside the public repository with owner-only permissions and encryption at rest supplied by the runtime host.

## Retry, concurrency, and billing boundaries

- Maximum concurrent Claude sessions: 2.
- Maximum retries per run: 2, and every retry requires a classified failure plus a changed corrective action.
- Rate-limit or authoritative usage-limit signals pause the run. Resume requires a human approval and a fresh authoritative availability decision.
- Unknown usage state requires human review. Do not turn token totals or API-equivalent estimates into a subscription quota.
- No API-key fallback, external-provider fallback, subscription identity switching, or separately billed execution.
- Merge, publish, release, deployment, and destructive operations remain human-approved.

## Validation

Run the contract validator and regression tests:

~~~bash
python3 tools/claude_recovery_contracts.py
python3 tests/machine/test_claude_recovery_contracts.py
~~~

The checked-in examples are synthetic contract fixtures, not runtime records. CI validates policy invariants and state transitions; it does not call Claude, inspect account quota, save session IDs, or prove a real pause/resume cycle.

## P7 implementation phases

| Phase | Deliverable | State |
|---|---|---|
| 1 | Recovery policy and state machine | Contract added |
| 2 | Checkpoint schema and privacy rules | Contract added |
| 3 | Authoritative usage-gate schema | Contract added |
| 4 | Append-only recovery event schema | Contract added |
| 5 | Validator, synthetic fixtures, tests, docs and CI | In progress pending CI |
| 6 | Runtime scheduler, encrypted checkpoint store, live resume/recovery tests | Planned |

**P7 contract implementation: 4/6 phases represented (66.7%); runtime verification: 0/5 scenarios.** Phase 5 is complete only after CI passes. Phase 6 requires the separate runtime repository and authenticated Claude Code evidence.


## P8 account entitlement workstream ownership

P8 drafts are reconciled in [the P8 workstream document](phase-12-p8-workstream-reconciliation.md). P8 supplies account/plan/capability evidence only. P7 remains the sole authority for authoritative usage, pause/resume and recovery. P8 must not create a competing usage ledger, route executor, credential store or account-rotation mechanism.
