# Multi-agent coding benchmark protocol

## Research question

For a fixed engineering task, does a coordinated multi-agent workflow improve accepted delivery outcomes enough to justify additional token/API cost, elapsed time, review effort, and integration risk?

Do not assume the answer is yes.

## Configurations

- **A — Single agent:** one coding agent performs exploration, planning, implementation, and self-checking under the same acceptance criteria.
- **B — Coordinated team:** one coordinator/advisor plus two bounded implementers, with separate reviewer and verifier. Use isolated worktrees and disjoint owner files.
- **C — Sequential specialists:** explorer, implementer, reviewer, and verifier run sequentially. This distinguishes specialization from parallelism.
- **D — Hermes parent/child team:** one Hermes parent delegates to two or three bounded children. Record built-in global delegation, approved delegation backend, or optional Teammates plugin. Use the same Hub-owned task worktree and policy.

Keep coding model/tool versions equivalent where possible. Record model/runtime differences as confounders.

## Experimental controls

- Start every task/configuration from the same immutable base commit and identical task statement, acceptance criteria, and repository state.
- Pin provider, exact model ID/version, runtime version, agent instructions, MCP/tool versions, and relevant settings.
- For Hermes, record Hermes release/commit, delegation backend, plugin IDs/versions, parent route, child routes, max child count, nesting depth, worktree backend, and whether child worktree isolation was verified at runtime.
- Keep network access, credentials, test data, and environment variables equivalent.
- Randomize configuration order where practical; record cold-start versus warm-context conditions.
- Run at least five repetitions per configuration for an initial pilot.
- Do not leak artifacts, context, or code between runs.
- Record failures, retries, cancellations, and human interventions; do not silently discard outliers.

## Metrics

| Metric | Definition |
|---|---|
| Acceptance rate | Runs meeting every required acceptance criterion / total runs |
| First-pass verification | Runs passing all required checks without fix/retry / total runs |
| Wall-clock time | Start to accepted result; report median and p90 |
| Total cost | Provider/API cost across agents, retries, review; report per accepted result |
| Token usage | Input/output tokens by provider and role, where available |
| Human intervention | Count and time spent on clarification, conflict resolution, edits, recovery |
| Rework | Reopened tasks, corrective commits, repeated checks |
| Integration failures | Conflicts, broken builds, lost changes, failed merges |
| Defect escape | Confirmed defects found after workflow verification |
| Coverage/evidence | Required tests and acceptance criteria with evidence |
| Isolation conformance | Concurrent-writer runs with verified distinct worktrees / concurrent-writer runs |
| Delegation overhead | Parent/child setup, coordination time, and token usage |

Report raw run-level data and distributions (median, p90, range, sample count). Averages alone are insufficient. Report missing cost/token data explicitly.

## Failure classification

- **Model/agent:** incorrect reasoning, incomplete implementation, tool misuse, poor handoff.
- **Provider/runtime:** API outage, rate limit, auth failure, unsupported capability, runtime crash.
- **Harness:** orchestration, fixture, instrumentation, or evaluator defect.
- **Environment/repository:** flaky tests, dependency outage, inconsistent fixture, unrelated baseline failure.
- **Coordination/integration:** conflicting writes, stale assumptions, dependency race, failed integration, worktree isolation fallback.
- **Human/process:** unclear task, changed requirements, missing approval, operator intervention, policy violation.

Do not score infrastructure or harness failures as model-quality failures. Keep them in reliability reporting and rerun only under a documented policy.

## Decision rules

- A benchmark is invalid if configurations do not start from equivalent inputs or the harness has an unresolved defect.
- No winner is declared from fewer than five completed repetitions in the initial pilot.
- Do not adopt multi-agent execution solely because it reduces elapsed time; inspect acceptance, defects, rework, human effort, and total cost together.
- Report **inconclusive** when confidence is low, cost data is missing, or trade-offs are mixed.
- Define task-specific minimum acceptance and maximum cost/time thresholds before running the benchmark.
- Keep a single-agent fallback for tightly coupled files, small scope, urgent latency, or poor decomposition.
- Do not treat Hermes worktree isolation as successful unless child worktree/branch metadata is observed and validated; Hub-level worktree isolation is the baseline.

## Run record

Capture one JSON/CSV row per run with at least:

~~~text
run_id,task_id,configuration,base_commit,provider,model_id,runtime_version,
orchestrator_runtime,orchestrator_version,delegation_backend,plugin_versions,
parent_model,child_models,max_children,max_spawn_depth,worktree_backend,
worktree_isolation_verified,started_at,finished_at,wall_clock_seconds,
input_tokens,output_tokens,cost_usd,acceptance_pass,verification_pass,
human_interventions,rework_count,integration_failures,defect_count,
failure_class,notes,artifact_uri
~~~

Do not fabricate unavailable metrics. Store raw outputs and evaluator decisions alongside the summary.

## Initial pilot recommendation

Use one isolated, representative feature in a non-production project. Run A and D five times each against the same base commit. Include a task with a separable frontend/API or module boundary, but do not choose an artificially parallel task that guarantees D wins. Publish the run-level dataset before interpreting results.
