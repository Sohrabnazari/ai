# Multi-agent coding benchmark protocol

## Research question

For a fixed engineering task, does a coordinated multi-agent workflow improve accepted delivery outcomes enough to justify its additional token/API cost, elapsed time, review effort, and integration risk?

Do not assume the answer is yes.

## Configurations

- **A — Single agent:** one coding agent performs exploration, planning, implementation, and self-checking under the same acceptance criteria.
- **B — Coordinated team:** one coordinator/advisor plus two bounded implementers, with a separate reviewer and verifier. Use isolated worktrees and disjoint owner files.
- Optional **C — Sequential specialists:** explorer, implementer, reviewer, and verifier run sequentially. This helps distinguish the value of specialization from parallelism.

Keep the coding model and tool versions equivalent where possible. If a configuration necessarily changes the model or runtime, record that as a confounder rather than attributing the difference to team structure.

## Experimental controls

For every task/configuration pair:

- Start from the same immutable base commit and identical task statement, acceptance criteria, and repository state.
- Pin and record provider, exact model ID/version, runtime version, agent instructions, MCP/tool versions, and relevant settings.
- Keep network access, credentials, test data, and environment variables equivalent.
- Randomize configuration order where practical. Record cold-start versus warm-context conditions.
- Run at least five repetitions per configuration for an initial pilot; use more repetitions before making a high-confidence adoption decision.
- Do not let one run's artifacts, context, or code leak into another run.
- Record all failures, retries, cancellations, and human interventions. Do not silently discard outliers.

## Metrics

| Metric | Definition |
|---|---|
| Acceptance rate | Runs meeting every required acceptance criterion / total runs |
| First-pass verification rate | Runs passing all required checks without a fix/retry / total runs |
| Wall-clock time | Start of task execution to accepted result; report median and p90 |
| Total cost | Provider/API cost across all agents, retries, and review; report per accepted result |
| Token usage | Input/output tokens by provider and role, where available |
| Human intervention | Count and time spent on clarification, conflict resolution, edits, and recovery |
| Rework | Reopened tasks, corrective commits, and repeated checks |
| Integration failures | Conflicts, broken builds, lost changes, and failed merges |
| Defect escape | Confirmed defects found after the workflow's own verification |
| Coverage/evidence | Required tests and acceptance criteria with recorded evidence |

Report raw run-level data and distributions (median, p90, range, and sample count). Averages alone are insufficient. Report missing cost/token data explicitly.

## Failure classification

Every failed or blocked run receives one primary classification and optional secondary labels:

- **Model/agent:** incorrect reasoning, incomplete implementation, tool misuse, poor handoff.
- **Provider/runtime:** API outage, rate limit, auth failure, unsupported capability, runtime crash.
- **Harness:** benchmark orchestration, fixture, instrumentation, or evaluator defect.
- **Environment/repository:** flaky tests, dependency outage, inconsistent fixture, unrelated baseline failure.
- **Coordination/integration:** conflicting writes, stale assumptions, dependency race, failed integration.
- **Human/process:** unclear task, changed requirements, missing approval, operator intervention.

Do not score infrastructure or harness failures as model-quality failures. Keep them in the reliability report and rerun only under a documented policy.

## Decision rules

- A benchmark is invalid if configurations do not start from equivalent inputs or the harness has an unresolved defect.
- No winner is declared from fewer than five completed repetitions in the initial pilot.
- Do not adopt multi-agent execution solely because it reduces elapsed time; inspect acceptance, defects, rework, human effort, and total cost together.
- Report a result as **inconclusive** when confidence is low, cost data is missing, or trade-offs are mixed.
- Define task-specific minimum acceptance and maximum cost/time thresholds before running the benchmark.
- Keep a single-agent fallback for tasks with tightly coupled files, small scope, urgent latency, or poor parallel decomposition.

## Run record

Capture one JSON/CSV row per run with at least:

```text
run_id,task_id,configuration,base_commit,provider,model_id,runtime_version,
started_at,finished_at,wall_clock_seconds,input_tokens,output_tokens,cost_usd,
acceptance_pass,verification_pass,human_interventions,rework_count,
integration_failures,defect_count,failure_class,notes,artifact_uri
```

Do not fabricate unavailable metrics. Store raw outputs and evaluator decisions alongside the summary.

## Initial pilot recommendation

Use one isolated, representative feature in a non-production project. Run A and B five times each against the same base commit. Include a task with a cleanly separable frontend/API or module boundary, but do not choose an artificially parallel task that guarantees B wins. Publish the run-level dataset before interpreting the result.


## Hermes configuration and instrumentation

Add a Hermes configuration **D — Hermes parent/child team** to the baseline configurations above: one Hermes parent delegates to two or three bounded children. Record whether routing uses built-in delegation settings, an approved delegation backend, or the optional Teammates plugin. Keep the same Hub-owned task worktree and policy.

For every Hermes run, additionally record:

- Hermes release/commit, delegation backend, plugin IDs/versions.
- Parent provider/model and every resolved child provider/model.
- Maximum child count, nesting depth, and whether child delegation was enabled.
- Worker backend and whether Hub task-worktree isolation was verified.
- Whether Hermes child worktree isolation was enabled and whether a distinct child branch/worktree was actually observed.
- Parent/child start and completion times, cancellation propagation, and partial artifacts after failures.

Additional metrics:

| Metric | Definition |
|---|---|
| Isolation conformance | Concurrent-writer runs with verified distinct worktrees / concurrent-writer runs |
| Delegation overhead | Parent/child setup, coordination time, and token usage |

Classify Hermes worktree fallback to a shared checkout as a coordination/integration failure, not as successful isolation. Do not infer isolation from a config flag; inspect the resulting worktree/branch metadata.

Extend the run record with:

~~~text
orchestrator_runtime,orchestrator_version,delegation_backend,plugin_versions,
parent_model,child_models,max_children,max_spawn_depth,worktree_backend,
worktree_isolation_verified
~~~

For the first Hermes comparison, run configuration A (single agent) against configuration D (Hermes parent/child team) at least five times each from the same immutable base commit. Do not claim productivity gains before those runs complete.

## Executable harness

A standard-library-only runner lives under tools/multi-agent-benchmark/. It creates a fresh detached Git worktree per run, executes configured argv adapters without a shell, captures raw logs and patches, records allowlisted adapter metadata, supports separate human evaluations, and emits Markdown/CSV summaries.

See the harness README, example plan, and JSON Schema. The harness does not bundle an agent runtime, start paid runs automatically, or claim measured improvements. Use at least five valid repetitions per configuration for the initial pilot. CI uses a local fake adapter only; those tests are not benchmark evidence.
