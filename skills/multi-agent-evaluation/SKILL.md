---
name: multi-agent-evaluation
description: Plan, run, and interpret controlled evaluations of single-agent versus multi-agent software engineering workflows. Use when evaluating an AI coding team, an agent orchestration product, a provider or model combination, or a parallel implementation workflow.
---

# Multi-agent evaluation

Use this skill when evaluating an AI coding team, agent orchestration product, provider/model combination, or parallel implementation workflow.

## Required workflow

1. Read the project's acceptance criteria, task contract, evidence contract, and the multi-agent orchestration pack if installed.
2. State the research question and define configurations before execution. At minimum compare one single-agent baseline with one coordinated multi-agent configuration.
3. Fix the base commit, task statement, acceptance criteria, environment, tool versions, model IDs, permissions, and budget.
4. Verify that each parallel task has one owner and disjoint write scopes. Use isolated worktrees.
5. Run at least five repetitions per configuration for an initial pilot. Keep each run isolated and record failures, retries, cancellations, and human intervention.
6. Capture raw run data: task/configuration IDs, base commit, provider/model/runtime versions, start/end times, token usage, cost, acceptance, verification, interventions, rework, integration failures, defects, failure class, and artifact references.
7. Classify failures as model/agent, provider/runtime, harness, environment/repository, coordination/integration, or human/process. Never attribute infrastructure failures to model quality.
8. Report sample count, medians, p90, range, and run-level data. Do not publish only averages or a composite score without an explicit weighting rationale.
9. Mark the result inconclusive when inputs are not equivalent, sample size is too small, instrumentation is defective, or important cost data is missing.
10. Make a go/no-go recommendation based on accepted outcomes, quality, cost, latency, human effort, reliability, and security—not agent count.

## Safety and approval

- Do not expose credentials or private project data in benchmark reports.
- Do not permit uncontrolled writes across shared files or worktrees.
- Do not push, merge, release, deploy, or expand permissions/budgets without explicit operator approval.
- Keep reviewer and verifier contexts separate from implementation by default.

## Output

Produce:
- experiment plan and fixed configuration matrix;
- raw run-level CSV/JSON;
- failure log and artifact references;
- summary with distributions and limitations;
- go/no-go recommendation with unresolved risks.
