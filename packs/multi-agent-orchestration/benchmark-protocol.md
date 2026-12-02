# Multi-agent coding benchmark protocol

## Research question

Does a coordinated multi-agent workflow improve accepted delivery outcomes enough to justify additional token/API cost, elapsed time, review effort, and integration risk? Do not assume the answer is yes.

## Configurations

- **A — Single agent:** one coding agent performs exploration, planning, implementation, and self-checking.
- **B — Coordinated team:** coordinator/advisor plus two bounded implementers, separate reviewer and verifier, isolated worktrees, disjoint owner files.
- **C — Sequential specialists (optional):** explorer, implementer, reviewer, verifier in sequence to distinguish specialization from parallelism.

Keep model/tool versions equivalent where possible. Record model/runtime changes as confounders.

## Experimental controls

- Same immutable base commit, task statement, acceptance criteria, repository state, network access, credentials, and test data.
- Pin provider, model ID/version, runtime version, agent instructions, MCP/tool versions, and settings.
- Randomize configuration order where practical; record cold/warm context.
- Run at least five repetitions per configuration for an initial pilot.
- Prevent artifact/context/code leakage between runs.
- Record failures, retries, cancellations, and human interventions; do not silently discard outliers.

## Metrics

| Metric | Definition |
|---|---|
| Acceptance rate | Runs meeting every required criterion / total runs |
| First-pass verification | Runs passing all checks without fix/retry / total runs |
| Wall-clock time | Start to accepted result; median and p90 |
| Total cost | Provider/API cost across agents, retries, review; cost per accepted result |
| Token usage | Input/output tokens by provider and role where available |
| Human intervention | Count and time for clarification, conflict resolution, edits, recovery |
| Rework | Reopened tasks, corrective commits, repeated checks |
| Integration failures | Conflicts, broken builds, lost changes, failed merges |
| Defect escape | Defects found after the workflow's own verification |
| Evidence coverage | Required tests and criteria with recorded evidence |

Report raw run-level data and distributions (median, p90, range, sample count). Averages alone are insufficient. Explicitly report missing cost/token data.

## Failure classification

Classify each failure as model/agent, provider/runtime, harness, environment/repository, coordination/integration, or human/process. Do not score infrastructure/harness failures as model-quality failures.

## Decision rules

- Benchmark is invalid if configurations do not start from equivalent inputs or the harness has unresolved defects.
- No winner from fewer than five completed repetitions in the initial pilot.
- Do not adopt based on elapsed time alone; inspect acceptance, defects, rework, human effort, and total cost together.
- Report inconclusive when confidence is low, cost data is missing, or trade-offs are mixed.
- Define task-specific acceptance and maximum cost/time thresholds before running.
- Keep a single-agent fallback for tightly coupled files, small scope, urgent latency, or poor parallel decomposition.

## Run record

Capture one row per run:

```text
run_id,task_id,configuration,base_commit,provider,model_id,runtime_version,
started_at,finished_at,wall_clock_seconds,input_tokens,output_tokens,cost_usd,
acceptance_pass,verification_pass,human_interventions,rework_count,
integration_failures,defect_count,failure_class,notes,artifact_uri
```

Store raw outputs and evaluator decisions alongside summaries. Do not fabricate unavailable metrics.
