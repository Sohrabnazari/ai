# LangGraph.js benchmark protocol

## Comparison

| Candidate | Orchestration | Coding executor | Persistence |
|---|---|---|---|
| Baseline | Existing custom workflow engine | Existing Claude Code CLI adapter | Current SQLite workflow state |
| Candidate | LangGraph.js adapter | Same Claude Code CLI adapter | Candidate checkpoint adapter; canonical task/run state remains in existing owners |

The benchmark evaluates orchestration, not model quality. Keep the executor, resolved model, prompt/task specification, repository snapshot, tool permissions, budget, timeout, and verification commands identical.

## Workload fixtures

1. **API integration:** implement a bounded REST integration, schema validation, error states, and tests.
2. **Frontend feature:** implement a bounded React/TypeScript feature with loading/error/empty states, accessibility, and tests.
3. **Complex debugging:** reproduce a multi-module defect, identify root cause, implement a minimal fix, and add a regression test.

Use fixed fixture repositories and pinned base commits. Define acceptance criteria before running either engine.

## Sample size and execution order

- 5 valid runs per workload per engine.
- 3 workloads × 2 engines × 5 runs = 30 valid runs.
- Randomize paired execution order.
- Start serially; do not run both engines concurrently against the same subscription or machine.
- Record all failed, cancelled, timed-out, and invalidated runs with reasons.
- A replacement run does not erase the failed run from the report.

## Required run record

Capture: run ID, attempt ID, engine version, LangGraph version if applicable, Claude Code version, resolved model, OS/runtime versions, base commit, task fixture ID, policy snapshot hash, start/end times, exit reason, changed paths, test exit codes, reviewer findings, retries, checkpoint recovery result, duplicate side effects, available token/usage data, and artifact references.

Do not record credentials, secret environment values, or private source in a benchmark registry. Store detailed logs in access-controlled project artifacts.

## Metrics

- Task success and acceptance-criteria pass rate.
- Test/type-check/lint pass rates where applicable.
- Independent review findings and severity.
- Wall-clock duration and time spent waiting for approval.
- Failed nodes, retry count, and invalidated runs.
- Restart/resume success and recovery duration.
- Duplicate or repeated external side effects.
- Usage/limit consumption exposed by Claude Code; separate API spend only if an API path is explicitly approved.
- Implementation and maintenance effort, checkpoint-store operations, and debugging time.

## Validity controls

- Same base SHA and acceptance criteria for each paired run.
- Same Claude Code CLI version and model-routing policy.
- Same allowlisted tools, permissions, workspace resources, and network policy.
- Same hard time and usage budgets.
- No manual code edits between the paired runs.
- Blind the independent reviewer to the orchestration engine where practical.
- Report median, range, and all failures; do not report only the best run.

## Decision

Before the first run, agree on numeric acceptance thresholds. The candidate must preserve all security and approval invariants, show no material quality regression, prove restart/resume and idempotency, and demonstrate a material reliability or maintenance advantage. Otherwise retain the SQLite engine.
