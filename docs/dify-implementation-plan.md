# Dify integration implementation plan

Status: five-phase workstream. Phase 1 is represented by draft PR #39. Phase 2 prototypes and deterministic local tests are represented by the current stacked draft PR; target-instance import validation remains pending.

## Phase overview

| Phase | Scope | Deliverables | Exit gate | State |
|---|---|---|---|---|
| 1 | Fit assessment and integration contract | Architecture decision, ownership rules, workflow/MCP contracts, reusable pack and skill, roadmap entry | Contract reviewed and validators pass | Complete in PR #39; awaiting review/merge |
| 2 | Workflow prototypes | Four Dify App DSL 0.7.0 prototypes, versioned registry, pack mappings, deterministic fixtures and CI validator | Local contract tests pass and all four apps import/check on the selected pinned Dify instance | In review; Dify instance import gate pending |
| 3 | Hub integration | Hub-side Dify adapter, project-scoped credentials, task/run correlation, MCP grants, timeout/retry/cancel | Correlated workflow run recorded by Hub without duplicate task state | Planned |
| 4 | Evaluation and cost observability | Golden datasets, quality checks, latency/cost traces, redaction, budgets, fallback tests | Measured quality/cost/latency against native-agent/API baseline | Planned |
| 5 | Controlled pilot and adoption decision | Private deployment, security/license review, runbook, pilot report, go/no-go | At least five representative runs per accepted workflow plus failure/recovery checks | Planned |

**Accepted phase progress: 1/5 (20%).** Phase 2 is in review, not complete. Its repository artifacts and local deterministic test cases are implemented; the target Dify server's import/check gate has not been run. This distinction prevents a local structural test from being reported as a live Dify integration.

## Phase 1 — Fit assessment and contract

PR #39 defines Dify ownership boundaries; routing comparison with LiteLLM/native agents; MCP tool candidates; Brain retrieval/provenance rules; subscription/API billing distinction; privacy, license, and deployment gates; the installable dify-workflows pack and dify-workflow-design skill; and roadmap milestones D1–D5.

## Phase 2 — Workflow prototypes

The current PR adds four Dify App DSL artifacts pinned to DSL version `0.7.0`:

1. **Engineering task router:** deterministic risk/domain/context routing under a caller-supplied alias allowlist. The Hub still resolves the provider/model and enforces budget.
2. **PR review aggregator:** validates findings from an independent reviewer. It distinguishes review-not-run from a completed review with no findings and never claims a clean review.
3. **Brain retrieval result filter:** defense-in-depth filtering of Hub-supplied retrieval records by authorized scopes, project ID, source ID, and provenance. Hub authorization and retrieval remain mandatory.
4. **Verified-change summary:** derives status from supplied command exit codes; absent evidence remains not-run and deployment remains unknown.

The prototypes deliberately use only Start → Code → End nodes. They make no model calls, network calls, tool calls, or credential reads. This keeps the first import candidates deterministic and avoids API spend while the Dify runtime and model policy are not yet selected.

The registry and pack manifest pin the DSL version and install all four artifacts. The standard-library validator checks graph shape, node wiring, Python Code-node safety, and behavior fixtures for routing, missing review evidence, invalid findings, scope leakage, missing provenance, and verifier pass/fail/not-run states.

**Remaining Phase 2 gate:** run Dify's own DSL check/import against a disposable instance whose server version is explicitly pinned. Do not publish or update production apps until that check passes. Workspace-specific model credentials, knowledge bases, MCP endpoints, and provider configuration remain outside Git.

## Phase 3 — Hub integration

Implement the adapter in the separate AI Coding Hub runtime repository, not this template repository. Authenticate Hub-to-Dify calls with scoped service credentials. Pass task/run correlation IDs, project ID, allowed scope, budget ceiling, and approved artifact references. Persist workflow version, resolved model/provider, metadata, latency, usage, and terminal status. Apply Hub timeouts, idempotency, concurrency, retries, cancellation, and policy checks. Keep Engineering OS task state authoritative and Git side effects approval-gated.

## Phase 4 — Evaluation and cost observability

Compare Dify workflows against native coding-agent subagents and direct API calls on the same task set. Measure output correctness/schema validity, seeded-review precision/recall, retrieval relevance and cross-project leakage, latency, usage/cost, retries, failure rate, human correction rate, and time saved. Verify trace redaction and retention.

Report sample count, median/p95 latency, cost per successful task, quality score, and limitations. Do not adopt based on a single cheap run.

## Phase 5 — Controlled pilot and adoption decision

Run a private single-user pilot with at least five representative runs per workflow that survives Phase 2. Exercise provider outage, timeout, malformed output, prompt injection, stale credentials, cancellation, and restart/recovery. Review license, provider terms, Agent sandbox exposure, egress, data retention, backup, and operating cost.

The decision must be adopt for selected workflows, keep as an optional developer tool, or reject in favor of native Hub orchestration. No default deployment or automatic project-wide MCP enablement is authorized.

## Progress chart

```mermaid
xychart-beta
  title "Dify integration phase state"
  x-axis ["Complete", "In review", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [1, 1, 3]
```

Phase counts are status counts, not effort-weighted completion. The accepted progress remains 1/5 (20%) until the Dify server import gate passes.
