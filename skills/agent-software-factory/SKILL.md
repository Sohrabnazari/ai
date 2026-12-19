---
name: agent-software-factory
description: Run backlog tickets through a sandboxed spec, build, parallel review, rework and approve/merge pipeline with AFK agents in isolated worktrees, using markdown job state and risk-based human escalation.
---

# Agent software factory

Read `docs/afk-agents-and-software-factory.md` first. This skill is a recipe, not a new orchestrator: Engineering OS owns task state, approvals and evidence.

## Preconditions (fail closed)
- Run inside a sandbox (container or equivalent). Never bypass permissions on a bare host.
- Clean working tree, a dedicated branch or git worktree per job, one writer per file.
- Secrets only in an untracked env file; token scoped to the repository.
- Owner approval recorded for paid API use and for any auto-merge.

## Pipeline
1. **Intake:** pick only tickets carrying the factory label and not blocked. A planner emits a JSON plan of unblocked tickets.
2. **Spec:** a spec writer produces acceptance criteria and risks into the job file.
3. **Build:** one builder per ticket, test-first, in its own worktree.
4. **Review:** parallel narrow reviewers (security, UX, UI, code, project standards), ideally including a different model. At most two rework rounds, then escalate.
5. **Approve:** an approver merges only when reviews pass, the diff matches the spec and no escalation rule fires. Otherwise status is `needs-human` with the reasons.
6. **Merge:** a merger agent combines branches, resolves conflicts, runs checks, links and closes the ticket.

## Job state (markdown, one folder per job, untracked or backed up)
`backlog.md`, `<job>/spec.md`, `<job>/build.md`, `<job>/reviews/<role>.md`, `<job>/decision.md`. Status values: `queued`, `spec`, `building`, `review`, `rework`, `approved`, `merged`, `needs-human`. Bookkeeping files must never block a merge.

## Escalate to a human always
Auth and access control, billing, data migrations, cache or index invalidation, dependency or CI changes, reviewer disagreement, failing or missing tests.

## Measure
Accepted tasks, rework rounds, escalation rate and reasons, cost per accepted task, escaped defects. Compare against a single-agent baseline before expanding concurrency.

Orchestrator should be the strongest available model; sub-agents may use cheaper models. Check current provider terms before using a subscription for unattended automation.


## Cloud factory engineering

For a centrally managed or cloud-hosted factory, also follow section 8 of `docs/afk-agents-and-software-factory.md`.

- Treat the factory definition as versioned, reviewable code. Pin its revision for each run.
- Route all intake sources through Engineering OS and AI Coding Hub; do not create a second task or run ledger.
- Record privacy-controlled run traces, configuration versions, usage, artifacts, verification and audit evidence.
- Use deterministic checks, calibrated LLM scoring and human sampling. Scores never grant permissions or authorize merges.
- Replay sanitized representative tasks to compare model/harness/factory combinations on quality, cost and latency.
- Turn recurring failures into proposed factory PRs; require offline regression, independent review and human approval before canary or promotion.
- Verify user-facing behavior with deterministic browser tests and isolated computer-use checks. A screenshot alone is insufficient.
- Keep provider subscriptions separate from API billing, and enforce budgets, concurrency and permissions outside the agent prompt.

- Preserve the full authorized evidence bundle for each run: conversation segments, failed and successful tool calls, workspace operations, diff/PR, verification, configuration revisions and human corrections. The evaluator reads redacted references; it does not receive secrets or unrestricted project data.
- Score terminal runs with versioned, evidence-backed rubrics. Start with acceptance coverage, engineering quality, test relevance, verification integrity, execution efficiency, communication, skill adherence and safety/scope. Keep hard safety and verification gates separate from subjective quality scores.
- Trigger scoring from run completion; run a scheduled cohort analysis (daily is a reasonable pilot default) to find repeated failures. Sample across task types and outcomes, including failed/cancelled/reworked runs; record the sampling method.
- Calibrate LLM judges against human-reviewed examples. Preserve scorer/rubric versions, confidence, unknown/inconclusive outcomes and disagreement. A missing trace is never a pass.
- The improvement agent is read-only while diagnosing. It may create a proposed Engineering OS task/PR with recurrence, representative evidence, counterexamples, root-cause hypothesis, affected skill/configuration, regression fixture and rollback plan. It must not directly rewrite shared skills or permissions.
- Validate a proposed change on frozen golden tasks and a bounded canary. Compare quality, safety, cost, latency and human correction effort; retain the previous known-good revision and revert regressions.
- A one-time Skill Doctor-style archive review is an offline bootstrap mode of this same pipeline, not a second conversation archive or evaluation engine.
