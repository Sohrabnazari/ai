# Dify integration implementation plan

Status: five-phase workstream. Phase 1 is included in this PR. Phases 2–5 remain planned and require implementation evidence.

## Phase overview

| Phase | Scope | Deliverables | Exit gate | State |
|---|---|---|---|---|
| 1 | Fit assessment and integration contract | Architecture decision, ownership rules, workflow/MCP contracts, reusable pack and skill, roadmap entry | Contract reviewed and validators pass | Complete in this PR |
| 2 | Workflow prototypes | Version-pinned Dify apps for task routing, PR review, Brain retrieval, verified-change summaries; local smoke tests | Schema-valid outputs, scope enforcement, failure fixtures | Planned |
| 3 | Hub integration | Hub-side Dify adapter, project-scoped credentials, task/run correlation, MCP grants, timeout/retry/cancel | Correlated workflow run recorded by Hub without duplicate task state | Planned |
| 4 | Evaluation and cost observability | Golden datasets, quality checks, latency/cost traces, redaction, budgets, fallback tests | Measured quality/cost/latency against native-agent/API baseline | Planned |
| 5 | Controlled pilot and adoption decision | Private deployment, security/license review, runbook, pilot report, go/no-go | At least five representative runs per accepted workflow plus failure/recovery checks | Planned |

**Progress: 1/5 phases complete (20%).** This is phase-state accounting, not an estimate of engineering effort. Phase 1 establishes contracts; Dify is not deployed or integrated with a live Hub.

## Phase 1 — Fit assessment and contract

This PR adds Dify role and ownership boundaries; routing comparison with LiteLLM/native agents; MCP tool candidates; Brain retrieval/provenance rules; subscription/API billing distinction; privacy, license, and deployment gates; an installable dify-workflows pack and dify-workflow-design skill; and roadmap milestones D1–D5.

## Phase 2 — Workflow prototypes

Build in a private Dify development instance:
1. Task router: classify domain/risk/context and select a policy alias, never a raw unbounded provider key.
2. PR review: accept PR metadata and a diff artifact reference; return structured findings.
3. Brain retrieval: use a scope-filtered retriever with source IDs and provenance.
4. Verified change summary: require changed-file and test-evidence inputs; preserve unknown/not-run states.

Pin Dify version, workflow export version, prompt revision, model/provider, and output schema. Test malformed input, empty retrieval, prompt injection, provider timeout, budget exhaustion, and partial failure. No workflow may push, merge, deploy, or edit source code.

## Phase 3 — Hub integration

Implement the adapter in the separate AI Coding Hub runtime repository, not this template repository. Authenticate Hub-to-Dify calls with scoped service credentials. Pass task/run correlation IDs, project ID, allowed scope, budget ceiling, and approved artifact references. Persist workflow version, resolved model/provider, metadata, latency, usage, and terminal status. Apply Hub timeouts, idempotency, concurrency, retries, cancellation, and policy checks. Keep Engineering OS task state authoritative and Git side effects approval-gated.

## Phase 4 — Evaluation and cost observability

Compare Dify workflows against native coding-agent subagents and direct API calls on the same task set. Measure output correctness/schema validity, seeded-review precision/recall, retrieval relevance and cross-project leakage, latency, usage/cost, retries, failure rate, human correction rate, and time saved. Verify trace redaction and retention.

Report sample count, median/p95 latency, cost per successful task, quality score, and limitations. Do not adopt based on a single cheap run.

## Phase 5 — Controlled pilot and adoption decision

Run a private single-user pilot with at least five representative runs per workflow that survives Phase 2. Exercise provider outage, timeout, malformed output, prompt injection, stale credentials, cancellation, and restart/recovery. Review license, provider terms, Agent sandbox exposure, egress, data retention, backup, and operating cost.

The decision must be adopt for selected workflows, keep as an optional developer tool, or reject in favor of native Hub orchestration. No default deployment or automatic project-wide MCP enablement is authorized.

## Progress chart

    xychart-beta
      title "Dify integration phases"
      x-axis ["Complete", "Planned"]
      y-axis "Phases" 0 --> 5
      bar [1, 4]
