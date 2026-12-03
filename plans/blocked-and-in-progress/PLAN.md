# Plan: finish the blocked and in-progress milestones

State on 2026-12-03 from the task ledger (102 done, 43 blocked, 30 to do, 2 in progress of 177). Every blocked milestone waits on an unfinished root, so the work is to finish roots in dependency order. Done here means what this repository can hold: contract, schema, offline tool, validator, tests and docs, merged. Roadmap items carry titles only; the normative text lives in the docs named below.

## What can and cannot be finished in this repository

| Group | Milestones | Verdict |
|---|---|---|
| Runtime services | H1 to H6, E8, R20, R22 to R25, R31, R32, C9, C10, C17, D3 to D5, U4 to U8 | Cannot be marked done here. They need the Hub runtime, live provider evidence (#15, #16) and deployment decisions (#17). Their contracts can be prepared; the milestones stay open |
| Provider and account evidence | P6, M4, D2, X3, X4, R8, N3, N4, V8, V11, V14 | Partly. Offline adapters, schemas and fixtures can land; real accounts, a real Dify server, real renderers and real profile audits cannot be faked |
| Offline contracts and tools | U1, E4 to E7, B5 to B8, W4 to W6, R19, C12 to C15, V4 | Yes. These are the roots to build first |
| Unblocked by those roots | W2, W3, W7, W8, R21, U2, U3, C16, V5, V6, V9, V12, V15 to V18, X5, X6, N5, N6, E9 | Yes, once their roots are merged, to the same offline standard |

## Waves

1. **Wave 1, cluster A (this change):** U1 policy and autonomy, E4 plan approval, E5 verification gate, E6 approval bound to action hashes, E7 derived progress. Unblocks U2, U3, R31 (partly) and the E5/E6 half of H4.
2. **Wave 1, cluster B:** B5 to B8 Brain contracts. Unblocks W2, W3, W8.
3. **Wave 1, cluster C:** W4 to W6, R19, C12 to C15. Unblocks W7, R21, C16.
4. **Wave 1, cluster D:** V4, V8, V11, V14, N3, N4, X3, X4 offline contracts and fixtures.
5. **Wave 2:** the milestones those clusters unblock.
6. **Wave 3:** runtime milestones, only after the H0 evidence and an owner decision on the deployment model.

Each cluster is one pull request with tests and a roadmap update made through `tools/task_ledger.py`'s rule, so status comes from the registry and merged PRs, not from hand edits.

## Cluster A definition of done

| Milestone | Deliverable | Source of truth |
|---|---|---|
| U1 | `schemas/autonomy-policy.schema.json`, `tools/platform_policy.py` (capability decisions, scope-chain intersection, mode and preset rules, session snapshot), example profiles | `docs/autonomy-policy-and-execution.md` |
| E6 | `schemas/approval-request.schema.json`, `tools/approval_binding.py` (canonical JSON, SHA-256, self-approval refusal, invalidation on payload, base revision, expiry or policy change) | same, "Approval semantics" |
| E5 | `schemas/verification-evidence.schema.json`, `tools/verification_gate.py` (done only when tests, review and approval evidence pass; failed and cancelled stay in the denominator) | `docs/engineering-os-dashboard.md` section 3 |
| E4 | `schemas/plan-approval.schema.json`, `tools/plan_approval.py` (plan states, advisor review, approval bound to the plan hash, mode-dependent automatic approval) | autonomy presets |
| E7 | `registry/progress-weights.json`, `tools/derive_progress.py` (size-weighted progress; blocked keeps its last valid weight) | dashboard section 3 |

Every tool is offline, reads no credential and runs without network. Tests live in `tests/platform/test_platform_contracts.py` and run in CI.

## Not claimed

Runtime enforcement, an approval inbox UI, a dashboard and live metrics stay in the platform runtime. After merge the roadmap marks only the milestones whose deliverables above exist.
