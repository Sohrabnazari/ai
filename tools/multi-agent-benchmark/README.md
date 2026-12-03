# Multi-agent benchmark harness

Standard-library-only runner for the multi-agent orchestration workstream. It compares single-agent, coordinated-team, and optional Hermes parent/child configurations using identical task inputs and immutable Git starting points.

**This is a measurement harness, not an agent runtime.** You supply an adapter command for each configuration. It does not install Hermes, launch paid agents automatically, or invent usage/cost/acceptance data.

## Safety and reproducibility

- Every run receives a fresh detached Git worktree at the same resolved base commit.
- Commands are argv arrays executed without a shell. Shell command strings are rejected.
- Only PATH, HOME, TMPDIR, TEMP, TMP, LANG, LC_ALL, TERM, and CI are inherited by default. Extra credential variable names must be explicitly listed in pass_env; values are never written to run records.
- CLI tools may still read credentials from HOME. Use a dedicated provider profile or sandbox account.
- Runs are sequential to avoid hidden concurrency confounders.
- Raw stdout/stderr, adapter result, verification logs, patch, and Git status are retained under the output directory.
- No push, PR, merge, deployment, or changes to the benchmark source checkout.
- Treat logs and patches as potentially sensitive. Keep output directories private and outside Git.

## Plan

Start from examples/multi-agent-benchmark/plan.example.json. Replace the task prompt, acceptance criteria, verification commands, and adapter paths. A plan contains task fixtures, at least two configurations, argv arrays, explicit pass_env names, and five repetitions by default. Fewer than five are for harness smoke tests only.

Supported argv placeholders: {task_id}, {config_id}, {run_id}, {base_commit}, {worktree}, {run_dir}, {task_file}, {result_file}.

The adapter receives BENCHMARK_* environment variables and writes measured metadata to BENCHMARK_RESULT_FILE. Supported fields are allowlisted: provider, model_id, runtime_version, orchestrator_runtime, orchestrator_version, delegation_backend, plugin_versions, parent_model, child_models, max_children, max_spawn_depth, worktree_backend, worktree_isolation_verified, input_tokens, output_tokens, cost_usd, acceptance_pass, human_interventions, rework_count, integration_failures, defect_count, failure_class, notes. Unknown fields are rejected. Missing metrics remain null.

## Commands

~~~bash
python3 tools/multi-agent-benchmark/benchmark.py validate examples/multi-agent-benchmark/plan.example.json
~~~

Preview without launching agents:

~~~bash
python3 tools/multi-agent-benchmark/benchmark.py run --repo /path/to/project --plan /path/to/plan.json --base-commit <immutable-sha> --output-dir /private/path/to/results --dry-run
~~~

Execute only after checking provider profiles, task equivalence, and cost limits:

~~~bash
python3 tools/multi-agent-benchmark/benchmark.py run --repo /path/to/project --plan /path/to/plan.json --base-commit <immutable-sha> --output-dir /private/path/to/results
~~~

Attach independent human evaluation:

~~~bash
python3 tools/multi-agent-benchmark/benchmark.py evaluate --output-dir /private/path/to/results --run-id <run-id> --acceptance-pass false --failure-class model/agent --human-interventions 1 --rework-count 1 --integration-failures 0 --defect-count 1 --notes "Reviewer rationale"
~~~

Generate Markdown and CSV summaries:

~~~bash
python3 tools/multi-agent-benchmark/benchmark.py report --output-dir /private/path/to/results
~~~

## Output

~~~text
results/
  runs.jsonl
  evaluations.jsonl
  summary.csv
  report.md
  runs/<run-id>/
    task.json
    adapter-result.json
    stdout.log
    stderr.log
    verification-*.stdout.log
    verification-*.stderr.log
    result.patch
    git-status.txt
    run.json
~~~

The patch/logs are evidence, not proof of correctness. An independent reviewer must inspect the patch and acceptance criteria.

## Metrics and limits

The runner records immutable base, task/configuration, provider/model/runtime, Hermes delegation/plugin/worktree metadata, elapsed time, token/cost where available, process outcome, verification, and artifact references. Acceptance, human interventions, rework, integration failures, and escaped defects can be attached with evaluate. Missing metrics are not zero.

The report includes sample counts, median/p90 wall time, assessed/passed counts, and cost sample counts. Do not declare a winner with fewer than five valid repetitions per configuration. Compare acceptance, verification, defects, rework, human effort, elapsed time, and total cost together.

No automatic provider adapter is included; CLI flags and billing vary. The harness cannot independently verify adapter-reported usage. Successful verification is not human acceptance. Runs are serialized. Agent commands can still perform side effects within their worktree and accessible credentials; use least-privilege profiles and a disposable project clone.

## Loop harness scenario

`examples/multi-agent-benchmark/loop-vs-single-session.plan.json` compares one long session (config A, your own adapter) with the fresh-context loop (config B, `loop_adapter.py`). The adapter copies `examples/multi-agent-benchmark/loop-fixture/loop/` into the worktree, runs `tools/loop_runner.py` with your `--agent-cmd`, and reports the stop reason, tasks done and total attempts in `notes`. Use absolute paths in `argv` (adapters run inside the benchmark worktree).

Judge the comparison on the harness's independent verification (`verification_pass`), not the adapter's `acceptance_pass`. Compare per configuration: verified-complete rate, false-completion rate (adapter or agent claims done while verification fails; target zero), human interventions and cost per verified task. Tokens and cost are null unless provider metering supplies them; do not invent them. Use the task's full requirement list for both configurations: the loop fixture's `tasks.json` and the single-session prompt must cover identical work.
