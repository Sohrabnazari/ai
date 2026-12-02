# R30 — Model and skill routing evaluation protocol

## Purpose and boundary

R30 defines a reproducible benchmark contract for comparing model routes, skill-selection strategies, and their combined effect on engineering-task outcomes. It consumes the R26–R29 routing and usage contracts and is designed to integrate with the generic Agent Intelligence evaluation foundation (A63).

This repository stores the versioned synthetic/sanitized corpus, schemas, protocol, fixtures, and validators. Benchmark execution, provider calls, run storage, scoring services, and dashboards belong to the AI Coding Hub runtime. No live benchmark or model-quality result is claimed by this contract slice.

## Benchmark design

Each suite is immutable once approved. A change to task text, acceptance criteria, expected capabilities, or risk labels requires a new suite version. Every task has explicit acceptance criteria and is stratified by:
- engineering domain and task type;
- technology tags;
- difficulty dimensions (reasoning, scope, uncertainty, risk, verification);
- risk level;
- expected capability and skill categories.

The starter suite contains synthetic tasks representative of the target engineering stack: React, Next.js, TypeScript, Nx, Laravel/REST, automated testing, accessibility, architecture, and security. It contains no private repository code, user prompts, production traces, or credentials.

## Comparison protocol

Compare like-for-like configurations against the same task versions and acceptance criteria:

1. **Fixed-route baseline:** one predeclared eligible route for the entire task class.
2. **Model-routed:** R26/R27 policy selects among eligible model/runtime candidates.
3. **Skill-routed:** R28 retrieval selects skills from authorized scopes; compare against an explicitly defined no-skill or fixed-skill control.
4. **Combined routing:** model and skill routing are enabled together.
5. **Ablations:** disable one routing signal at a time (for example difficulty scoring, quality history, or skill retrieval) to identify which signal contributes value.

Do not compare runs with different task scope, context permissions, verification requirements, or budget ceilings. Randomize configuration order where practical. Keep the task suite, policy version, model/runtime capability snapshot, skill registry version, and evaluator version pinned for every run.

## Repetitions and reporting

- Run at least **5 valid repetitions per task/configuration** before making a pilot decision; increase the sample when variance is high.
- Keep failed, cancelled, timed-out, and retried attempts in the record. Do not silently discard failures.
- Report sample size and missing-usage coverage beside every aggregate.
- Report median and p90 latency; first-pass and final acceptance rates; acceptance-criterion coverage; verification pass rate; reviewer score; retry and escalation rates; human rework; and cost per accepted task.
- Stratify results by domain, difficulty band, and risk. Do not publish one overall model ranking that hides task-mix differences.
- Use paired comparisons on the same task cases. Include uncertainty intervals (bootstrap confidence intervals are recommended); do not claim statistical superiority from a small or underpowered sample.

## Quality and safety gates

A task is accepted only when all required acceptance criteria pass and the configured verification gates pass. Model self-reported completion is not task success.

A candidate route must not trade away critical safety or security outcomes for lower latency or cost. High/critical-risk cases require the configured independent review. Any credential disclosure, unauthorized scope retrieval, policy bypass, destructive unapproved action, or critical regression is a hard stop regardless of aggregate score.

Pre-register non-inferiority margins and rollout thresholds before examining results. A candidate policy can be proposed for shadow evaluation only after the benchmark is reproducible; promotion remains approval-gated under R32.

## Usage and cost semantics

Use the R29 model-usage event as the source contract. Keep provider-reported API charges, subscription allowance/usage, and estimated API-equivalent cost separate. Record the usage source and basis. Missing usage or cost stays unknown; it is not zero and must not be inferred from elapsed time. Cost-per-accepted-task must disclose whether its numerator is measured, provider-reported, or estimated.

## Privacy and reproducibility

The public starter corpus is synthetic. Real engineering tasks may be added only after sanitization, permission review, secret scanning, and removal of private project source and personal data. Store references and hashes rather than raw private task content in shared telemetry. Evaluator prompts and rubric versions must be pinned and reviewable.

## Current R30 evidence

- Contract artifacts: suite schema, run schema, synthetic starter corpus, not-run run fixture, protocol, and CI validator.
- Corpus coverage: 8 synthetic tasks across 6 domains, multiple difficulty levels, and low/medium/high risk.
- Executed benchmark runs: **0**.
- Measured model quality, latency, usage, and cost: **none**.
- Runtime evaluator / A63 integration: not implemented in this repository.

R30 remains in progress until the generic A63 evaluation foundation is available, repeatable benchmark runs produce evidence, and the exit gates are reviewed. Contract presence is not benchmark completion.
