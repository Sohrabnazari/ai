# Model routing and cost-efficiency evaluation plan

Status: five-phase workstream under the existing Remote AI Hub roadmap. It does not create a new top-level release phase or move runtime code into this template repository.

## Phases and current progress

| Phase | Scope | Exit evidence | State |
|---|---|---|---|
| 1 | Baseline and operating constraints | Usage snapshot, provider/model routing goals, spend caveats, security and repository boundaries | Complete |
| 2 | Reusable contracts and initial policy | Versioned usage-event schema, model-routing policy registry, fixtures, validation, pricing snapshot and review | Implemented in this branch; pending CI and human review |
| 3 | Runtime router and append-only usage ledger | Hub API/DB implementation, provider adapters, budget reservation/reconciliation, idempotency and subagent attribution | Planned |
| 4 | Controlled evaluation and routing calibration | Reproducible task corpus, single-agent baseline vs routed workflow, quality/cost/latency/rework report | Planned |
| 5 | Operator reporting and guarded rollout | Per-task cost dashboard, alerts, policy versioning, rollback and limited release decision | Planned |

**Phase completion: 1/5 complete (20%).** Phase 2 artifacts are present in the review branch but are not counted complete until CI and review pass. Therefore 2/5 phases (40%) have either completed evidence or staged work. Runtime implementation progress is **0%**: this repository contains contracts and fixtures, not a running router or ledger.

```mermaid
xychart-beta
  title "Cost-aware routing workstream by phase state"
  x-axis ["Complete", "In PR", "Planned"]
  y-axis "Phases" 0 --> 3
  bar [1, 1, 3]
```

## Phase 1 — baseline

The baseline is documented in [usage-cost-baseline-2026-11.md](usage-cost-baseline-2026-11.md). It records aggregate provider-group spend and the recent weekly trend. It explicitly does not invent per-model costs because the export does not attribute usage to individual models.

## Phase 2 — contracts

- [cost-aware-model-routing.md](cost-aware-model-routing.md) defines role-based routing, Opus advisor cadence, escalation, budget limits, price snapshot references, and evaluation metrics.
- [usage-event.schema.json](../schemas/usage-event.schema.json) defines normalized append-only usage records.
- [model-routing-policy.schema.json](../schemas/model-routing-policy.schema.json) validates the provider-neutral routing policy.
- [model-routing-policy.json](../registry/model-routing-policy.json) provides an initial configuration candidate.
- [capability-routing-policy.json](../registry/capability-routing-policy.json) holds the capability-aware Claude routing configuration; [claude-routing-policy.schema.json](../schemas/claude-routing-policy.schema.json) and [provider-routing-policy.schema.json](../schemas/provider-routing-policy.schema.json) are separate contracts and must not share a filename.
- [usage-event.json](../tests/platform/fixtures/usage-event.json) is a synthetic contract fixture; it is not a real usage event.

## Phase 3 — runtime implementation (separate AI Coding Hub repository)

1. Implement a provider-neutral router that consumes the pinned policy registry.
2. Add immutable pricing snapshots and model/transport capability checks.
3. Reserve budgets before dispatch; enforce user/project/task/run limits.
4. Persist one usage event per provider request and per subagent when the provider exposes attribution.
5. Keep CLI subscription sessions separate from API calls and local inference.
6. Add provider-reported usage and invoice reconciliation; mark unavailable cost as unknown rather than zero.
7. Make retries immutable run attempts with parent references.
8. Add idempotency, cancellation, timeouts, and bounded concurrency.
9. Keep credentials in the server-side secret boundary, never in workers' project workspaces.

## Phase 4 — evaluation

Use a fixed, versioned corpus of real but sanitized engineering tasks. Compare single-agent baseline against the routed workflow; cheap-first against fixed-model routing; Opus at every step against Opus at plan/review gates; one worker against two or three disjoint workers; and full-context forwarding against compacted, evidence-only escalation.

For every task, record the exact commit/base, policy version, model/provider/transport, attempts, token categories, cost, latency, acceptance criteria, independent review result, human rework time, and regression outcome.

Report median and p90 cost/latency, first-pass success, final acceptance rate, escalation rate, retries, and cost per accepted task. Require a minimum of five valid runs per configuration before making a pilot decision; increase sample size when variance is high. Do not claim statistical superiority from a tiny sample.

## Phase 5 — operator reporting and rollout

The operator view must derive values from the usage ledger and task evidence, not from agent-written percentages. It should show spend by project/task/role/provider/model/transport; budget reserved/consumed/reconciled/remaining; cache-read/write volume and billing basis; cost per accepted task and human rework; retry/escalation rate, latency, failures, and policy version; unknown/unreconciled charges and invoice delta.

Roll out behind an explicit policy version and feature flag. Keep a known-good fixed-route fallback. Stop rollout on credential leakage, budget bypass, incorrect cost attribution, material regression, or an unapproved route change.

## Review checklist

- [ ] Confirm the Opus advisor invocation points.
- [ ] Confirm the initial role-to-model mapping and fallback order.
- [ ] Confirm the $200/month cap proposal and allocation.
- [ ] Confirm that the usage baseline may remain in this public repository.
- [ ] Confirm that API and subscription-CLI usage are reported separately.
- [ ] Confirm that runtime implementation belongs in the separate AI Coding Hub repository.
