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
- Corpus coverage: 10 synthetic tasks across 6 domains, multiple difficulty levels, and low/medium/high risk (suite v1.1.0 adds responsive visual implementation FE-004 and chart data integrity/readability DV-001).
- Executed benchmark runs: **0**.
- Measured model quality, latency, usage, and cost: **none**.
- Runtime evaluator / A63 integration: not implemented in this repository.

R30 remains in progress until the generic A63 evaluation foundation is available, repeatable benchmark runs produce evidence, and the exit gates are reviewed. Contract presence is not benchmark completion.


## Frontend, visual-design, and data-visualization evaluation

The general engineering corpus must not treat a successful build or a reviewer preference as sufficient evidence for frontend quality. When a task produces a user-visible interface, add a versioned UI evaluation profile to the task's acceptance criteria. This is an evaluation profile within R30, not a separate model leaderboard or frontend runtime.

### Evaluation dimensions

Score each applicable dimension independently. Use a task-specific rubric with observable anchors (for example, 1 = materially deficient, 3 = acceptable with notable gaps, 5 = meets the stated target); retain the written evidence behind each score.

| Dimension | Evidence and acceptance focus |
|---|---|
| Visual hierarchy and composition | Information priority, spacing, alignment, typography, contrast, density, and consistency with the supplied design system/reference |
| Responsive behavior | Required viewport coverage, reflow, overflow, touch targets, and usable layouts at narrow and wide sizes |
| Interaction correctness | Every specified control works; state transitions, keyboard operation, loading, empty, error, and success states behave correctly |
| Accessibility | Semantic structure, accessible names, focus order/visibility, keyboard access, contrast, reduced motion, and automated plus manual checks |
| Data visualization | Correct mapping from data to marks, truthful scales, units, labels, legends, uncertainty, readable axes, color-independent interpretation, and clear takeaways |
| Performance | Measured load/render behavior, unnecessary work, asset size, animation cost, and responsiveness under the defined test conditions |
| Maintainability | Component boundaries, reuse of existing design tokens/components, readable implementation, type safety, and absence of unnecessary dependencies |
| Content and localization | Content accuracy, truncation/wrapping, locale formatting, RTL behavior where required, and consistency with product terminology |

A dimension may be marked not applicable only with a recorded reason. Do not collapse all dimensions into a single subjective “looks good” score. Define hard acceptance gates for functional correctness, accessibility, data integrity, and security; a high visual score cannot compensate for a failed hard gate.

### Controlled frontend comparison

For model-to-model comparisons (including design-generation tasks):

1. Pin the same repository snapshot, task prompt, design-system references, assets, data fixture, target viewport set, browser/runtime, tool permissions, and acceptance rubric.
2. Record the exact provider, model identifier as reported by the runtime, model alias, runtime/CLI version, configuration, context window actually used, reasoning/tool settings where exposed, and evaluation date. A marketing name or plan tier is not proof of model availability.
3. Give candidates equivalent execution budgets and verification opportunities. Record retries and human interventions; do not silently repair one candidate more than another.
4. Evaluate the resulting implementation, not just screenshots. Run the same build, type, lint, unit, accessibility, and browser interaction checks where applicable.
5. Capture deterministic screenshots at declared viewport sizes and states. Store screenshot references/hashes and environment metadata in the private evaluation run; do not commit private application screenshots or source material to the public template repository.
6. Use blinded, rubric-based human review for visual judgment where practical. Keep objective test results separate from subjective reviewer scores and report reviewer count and disagreement.
7. Repeat enough times to expose generation variance; retain every valid, failed, cancelled, or retried run. Compare paired task outcomes and report uncertainty rather than declaring a winner from one landing-page sample.

For chart-heavy tasks, additionally validate the underlying values, transformations, aggregation, units, and scales against a known fixture. A visually polished chart that misrepresents data is a failed result. Prefer chart-specific acceptance tests and a short human interpretation check (can a reviewer correctly identify the intended comparison and caveats?).

### Reporting

Report results per task class and dimension, not only as one aggregate model rank. At minimum include:

- hard-gate pass/fail and the exact failed checks;
- rubric score distributions and supporting evidence;
- responsive viewport and interaction coverage;
- accessibility findings and unresolved severity;
- chart/data correctness findings where applicable;
- median and p90 completion latency;
- retries, human intervention, and rework;
- measured provider charge, subscription usage/allowance, or local compute cost with its source and accounting basis;
- cost per independently accepted implementation and cost per accepted PR.

Do not infer model superiority from a single design prompt, a single generated screenshot, one benchmark provider, or a score without task-mix and uncertainty context. Use the existing R30 comparison and R32 promotion gates; do not introduce a new routing authority. A candidate may be evaluated in shadow mode only after reproducibility, safety and non-inferiority thresholds are pre-registered.

### Frontend evaluation status

This section defines an evaluation protocol only. It does not add UI benchmark cases to the current 8-task starter corpus, run browser tests, compare live model versions, or claim that any model is better at frontend design or chart generation. Add synthetic cases and schemas only when the evaluation owner can maintain deterministic fixtures and independent acceptance evidence.


## Frontend golden cases — suite 1.1.0

The starter corpus adds two synthetic cases that make the video-inspired visual-quality comparison executable as task contracts rather than subjective model claims:

- **FE-004 — responsive visual implementation:** a responsive analytics overview using existing design tokens/components, three fixed viewports, accessible keyboard interaction, reduced-motion support, loading/empty/error states, and no new UI framework. Acceptance includes deterministic browser checks and dependency-diff review.
- **DV-001 — chart data integrity and readability:** a six-month synthetic USD dataset with exact expected values, chronological order, explicit scale semantics, screen-reader-accessible values, responsive rendering, and fixture-to-rendered-value tests. It prohibits adding a charting dependency.

Both cases remain synthetic and are added to the draft suite as version 1.1.0. They define expected checks; they do not imply those checks have already run or that a browser harness has been integrated. The suite remains draft until the evaluation owner reviews and approves the version. Do not count these cases as benchmark runs.


## External benchmark quality and evidence intake

Public benchmark scores and benchmark-of-benchmarks reviews are useful discovery signals, not routing authority. Before relying on an external benchmark (including a meta-evaluation such as the Epoch Capabilities Index mentioned in a user-supplied video), evaluate the benchmark itself. Do not treat a leaderboard, social post, model-provider claim, or benchmark aggregator as ground truth.

Record and assess the following for each benchmark source considered:

| Quality dimension | Questions for the evaluator |
|---|---|
| Construct validity | Does the task measure the capability being claimed, or a proxy such as test familiarity, memorization, or presentation quality? |
| Task relevance and coverage | Do tasks represent the target engineering domains, languages, difficulty, tools, repository context, and risk profile? What important work is absent? |
| Sampling and representativeness | Who selected the tasks? Are task sources, inclusion criteria, sample sizes, and exclusions disclosed? |
| Contamination and leakage | Could tasks, solutions, rubrics, or evaluation data have appeared in model training or public tuning material? What controls or audits exist? |
| Scoring validity | Are rubrics, test harnesses, judge prompts, human-review procedures, and failure handling transparent and appropriate? |
| Reproducibility | Are benchmark version, model snapshot, runtime, dates, prompts, tool access, budgets, and execution artifacts available or independently repeatable? |
| Statistical strength | Are repetitions, variance, confidence intervals, missing results, and task-level distributions reported? Is the sample large enough for the claim? |
| Saturation and freshness | Are tasks too easy, solved, stale, or unable to distinguish current candidates? When was the suite last refreshed? |
| Independence and incentives | Who funds, operates, scores, and publishes the benchmark? Are conflicts, provider relationships, and evaluator independence disclosed? |
| Safety and practical outcomes | Does it measure security, reliability, verification, maintainability, and real task acceptance, or only answer accuracy and speed? |

For every external result retained as evidence, store a source URL, benchmark name/version, publisher, publication/evaluation date, model identifiers as reported, methodology summary, task coverage, scoring method, disclosed limitations, and the reason it is relevant. Mark unavailable facts as unknown; do not fill gaps by inference. Reassess sources when the benchmark, model, or evaluation method changes.

Use external benchmark results to form hypotheses and select candidate routes. Validate those hypotheses against the pinned R30 golden-task suite and, before a consequential routing change, representative repository tasks under equivalent permissions, context, budgets, and verification. Combine objective checks with independent, preferably blinded review. Keep task-level results and uncertainty visible. A high external score cannot override failed security, correctness, or acceptance gates.

A benchmark-of-benchmarks can help prioritize which public evaluations deserve attention, but its own selection criteria, coverage, methodology, and conflicts require the same scrutiny. The video mentions Epoch's ECI but supplies no version, methodology, or independently reproduced result; this protocol records the idea without endorsing or claiming to have validated that specific index.

This policy does not create another benchmark registry, leaderboard, evaluator, or model router. The R30 suite and AI Coding Hub evaluation runtime remain canonical. External benchmark references belong in the versioned evaluation run metadata or source notes; private task content and credentials must not be copied into the public repository.
