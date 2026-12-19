# Capability resolution (W9) and evaluation harness (W7)

Offline contracts for roadmap milestones W9 and W7 in
[agent-intelligence-implementation-plan.md](agent-intelligence-implementation-plan.md). Both are stdlib-only Python
with no network, model call or credential.

| Piece | Path |
|---|---|
| Resolver | `tools/capability_resolver.py` |
| Eval harness | `tools/agent_eval_harness.py` |
| Schemas | `schemas/capability-catalog.schema.json`, `capability-resolution-result.schema.json`, `agent-eval-suite.schema.json`, `agent-eval-run.schema.json` |
| Example catalog | `registry/capability-catalog.example.json` |
| Fixtures | `tests/platform/fixtures/w9-*.json`, `w7-*.json` |
| Tests | `tests/platform/test_w9_w7_capability_eval.py` |

## W9: capability resolver

`resolve(request)` maps each requirement (technology, optional version constraint, optional role, optional provider
capabilities) plus the project stack evidence to: skills, agent profiles, validation profiles and provider support.
It reuses, and does not copy, the W2 profile registry (`agent_profile_registry.check_profile_registry` must pass),
`registry/skills.json` (every catalog skill id must exist there) and the W6 provider compatibility shape.

- **Report only.** The result declares `mutations: none` and has no install or command field; `verify_result`
  refuses any result that gains one. Nothing is installed, fetched or executed.
- **Unsupported is explicit.** Each requirement is `resolved` or `unsupported` with machine-readable reason codes
  (`technology_not_in_catalog`, `not_in_project_stack`, `stack_evidence_not_adopted`, `invalid_project_version`,
  `task_constraint_unsatisfied`, `no_applicable_skill`, `no_active_agent_profile`, `no_validation_profile`, and the
  `provider_*` codes). Anything absent from the registries is unsupported, never guessed.
- **Evidence.** Only `detected` or `declared` stack evidence counts as adopted; `candidate` and `unknown` never do.
- **Skills.** Only `active` skills whose per-technology constraint the project version satisfies are selected.
  Deprecated, draft and out-of-range skills are listed under `rejected_skills` with the reason.
- **Providers.** Support needs a version-range match, `support: supported`, `documented` or `observed` evidence and a
  non-empty evidence ref. Unknown version, out-of-range version, overlapping ranges and unverified claims are unsupported.
- **Version constraints.** Versions are `X`, `X.Y` or `X.Y.Z` (missing parts are 0); prereleases and ranges such as
  `^1`, `~1`, `||` and `1.x` are rejected. Constraints are space-separated comparators (`>=`, `>`, `<=`, `<`, `==`, `=`,
  bare version) that must all hold. Comparison is numeric.
- **Strict inputs.** Ids must already be lowercase without whitespace and are rejected, not normalised. Unknown fields,
  duplicate ids and empty requirement lists are refused. An invalid input is an error; an unsupported capability is a result.
- **Determinism.** Same inputs give the same result and `result_sha256` (also pinned in `w9-golden-cases.json`).
  The result records hashes of the request, catalog, agent profiles and provider registry it used.

- **Ambiguity.** If several active profiles serve one role the requirement is `unsupported` with
  `ambiguous_agent_profile` and `selected: null`; no profile is picked alphabetically.
- **verify_result** is structural: exact key sets at every depth, value types, skills must be active catalog skills
  applicable to the technology and version, status consistent with selections, reasons tied to their requirement, and the
  catalog hash must match the catalog supplied (default: the example catalog).
- Any malformed input raises `ResolutionError`; versions are capped at 32 characters.

## W7: evaluation harness

A suite (`agent-eval-suite`) holds golden and safety tasks across areas w2 to w6 and w9. A **run** is the recorded
per-task observed values of one agent version. The harness only scores and compares recorded data.

- **Metrics are recomputed** from the raw per-task results every time (`score`). A stored `summary` is a claim and a
  mismatch refuses the run, even if the forger recomputed `run_sha256`.
- **Refused:** missing, extra or duplicate task results, a different suite hash, unknown fields, non-canonical ids,
  bad versions, a missing summary or hash.
- **Probe replay.** `verify_run` replays every probe task from local code and refuses a recorded observation that
  differs; `record_run` refuses an observation for a probe task. Consequence: a run of a probe task is only verifiable
  against the code revision that produced it, so after the code changes an old baseline is refused as stale rather than
  silently trusted.
- **Baselines** are stored by `(agent_id, agent_version, suite_sha256)`, are immutable (no overwrite) and must have no
  safety failures. `check_store` re-verifies every entry against the suite its hash names; entries whose suite was not supplied (`suites=`) are refused, not skipped. `compare` also requires a safety-clean baseline and two distinct runs.
- **Comparison** (`compare`) re-verifies both runs, requires the same agent, and reports regressions, safety
  regressions, improvements, still-failing tasks and the pass-rate delta. Verdict is `regression` if any previously
  passing task now fails or if the candidate fails any safety task at all. `verify_report` refuses a report that is
  not exactly the recomputation from the two raw runs.
- **Probes.** A suite task may carry a probe that replays local deterministic repo code (`w9_resolve`,
  `w2_active_profile`), which makes those tasks reproducible. Tasks without a probe (w3 to w6 in the sample suite) are
  recorded-only: the observation must be supplied; none is invented.

## What is NOT delivered

- No live runner: nothing launches an agent, a CLI or a provider. Runs are supplied as data.
- No real model scoring: no model call, no LLM judge, no semantic or quality grading. A task passes only on exact
  equality of observed and expected JSON.
- No latency, token or cost metrics; no statistical treatment of nondeterministic agents (one run per version).
- Hashes give integrity, not authenticity. There is no signature, so someone who can edit a file can also recompute
  its hashes; the harness catches inconsistent and accidental edits, not a determined forger with write access to
  both a run and its baseline store. Signing or CI-held storage is future work.
- The sample suite's w3 to w6 tasks are recorded-only contract statements, not live checks of those registries; only the
  w2 and w9 tasks are replayed from code. W4 retrieval and W5 workflow metrics are not computed here.
- The sample catalog is a small example, not the full technology catalog. Project stack detection (reading manifests
  and lockfiles) is not implemented; the resolver consumes evidence it is given.
- The sample provider registry (`registry/provider-compatibility.example.json`) records almost everything as
  unverified, so most provider-dependent requirements resolve as unsupported until real evidence exists. The fixture
  `w9-provider-compat.json` uses placeholder versions and is not a compatibility claim.
- Not wired into CI or the roadmap state; those files are intentionally untouched here.

## Run

```
python3 -m unittest tests/platform/test_w9_w7_capability_eval.py
python3 tools/capability_resolver.py REQUEST.json
python3 tools/agent_eval_harness.py SUITE.json BASELINE_RUN.json CANDIDATE_RUN.json
```


## W7 extension — semantic quality and agent outcome evaluation

**Status:** proposed implementation specification. The offline W7 contract and validator above exist; live agent execution, semantic grading, calibrated judges, repeated-trial statistics, and sandbox outcome inspection are not delivered by that implementation.

### 1. Decision and ownership

Keep W7 as the canonical evaluation foundation. Extend it in stages rather than adding a second evaluator, benchmark registry, task store, scheduler, or orchestration service.

| Concern | Existing owner to reuse |
|---|---|
| Reusable, versioned evaluation suites, rubrics, provenance and approved benchmark knowledge | Global Brain / Agent Intelligence |
| Agent profile, skill, workflow and provider compatibility under test | Agent Intelligence |
| Live execution, isolated run attempts, model/tool calls, budgets, traces and artifacts | AI Coding Hub |
| Sandboxed workspace and synthetic external-system fixtures | Isolated worker/runtime |
| Task acceptance, independent evidence, approval and promotion state | Engineering OS |
| Provider-specific execution and grading adapters | AI Hub provider adapter boundary |

The current `tools/agent_eval_harness.py` remains the deterministic offline contract validator and recorded-run scorer. Do not silently turn it into a network client or give it credentials. Live evaluation is a separate runtime capability that consumes the same versioned suite and emits a compatible, evidence-rich run record.

### 2. A complete evaluation has three explicit parts

1. **Dataset:** immutable, versioned test cases representing realistic tasks and known failure modes. Each case defines the input, task context, expected outcome or rubric, risk class, and required evidence.
2. **Grader:** a versioned scoring method that converts observed output or final environment state into criterion-level results. Select the least expensive reliable grader for each criterion.
3. **Harness:** a repeatable runner that executes the agent against the suite, captures outputs and side effects, applies graders, retains every attempt, computes metrics, and compares the candidate with a pinned baseline.

A dataset without a grader is only a collection of prompts. A grader without a pinned dataset and harness is not a reproducible evaluation.

### 3. Dataset design and lifecycle

Each approved suite must be immutable. Any change to task input, context, expected state, rubric, risk classification, or grader applicability creates a new suite version and hash. Preserve old suites so historical runs remain interpretable.

Build suites from sanitized, permissioned examples and synthetic fixtures. Include:

- representative normal cases, boundary cases, ambiguous requests and unsupported requests;
- positive and negative examples, including explicit refusal and escalation cases;
- known production or pilot failures converted into regression cases;
- tool failures, partial completion, timeouts, retries, stale context and permission-boundary cases;
- hard cases that distinguish stronger and weaker agents, not only easy demonstrations.

Oversample failures and high-risk cases deliberately, but report the sampling strategy. A 100% pass rate is not automatically a good result: inspect whether the suite is saturated, too easy, or missing known failure modes. Add each newly confirmed failure as a reviewed regression case.

Never copy raw customer tickets, private repository source, credentials, personal data or production transcripts into the public template repository. Store sanitized fixtures or protected references and hashes. Dataset changes require provenance, scope review, secret scanning and an owner approval.

### 4. Grader selection and calibration

Use a layered grader strategy. A single suite may use different graders for different criteria.

| Grader | Appropriate use | Required controls |
|---|---|---|
| Deterministic code | Exact values, JSON/schema validity, policy decisions, command exit codes, test results, file state, tool permissions and other objectively observable outcomes | Versioned checks; fail closed on missing evidence |
| LLM-as-judge | Open-ended relevance, factual grounding, completeness, tone, explanation quality or rubric-based semantic assessment that cannot be reliably expressed as deterministic assertions | Pinned judge model/runtime and rubric; structured criterion-level verdicts; rationale/evidence; uncertainty and abstention; calibration against human labels |
| Human expert | Ambiguous, novel, high-impact or subjective judgments; gold labels for calibrating automated graders | Reviewer guidance, blinded review where practical, disagreement tracking and audit trail |

**Deterministic checks take precedence whenever they can establish the criterion.** An LLM judge must not replace a unit test, authorization check, security assertion, schema validator, or independent verification of a consequential side effect.

For LLM-as-judge:

- Supply the task input, relevant authorized context, candidate output or observed state, and a concrete rubric. Do not ask only whether an answer is “good”.
- Return a structured result per criterion: pass/fail or bounded score, evidence, concise reason, confidence/uncertainty, and abstention state.
- Pin judge identity, runtime version, rubric version, prompt hash and relevant generation settings. Record judge usage and cost separately from the evaluated agent.
- Randomize candidate order in pairwise comparisons and blind model identity where practical. Run position-order checks to detect first-answer preference.
- Use observable rubric anchors. Avoid rewarding length, verbosity or stylistic similarity unless the task explicitly requires them.
- Keep judge and candidate roles logically independent where possible; do not treat the candidate's self-assessment as independent evidence.
- Escalate low-confidence, conflicting, out-of-distribution and high-risk results to a human reviewer.

#### Human calibration loop

Create a human-labelled gold sample spanning normal, difficult, borderline and known-failure cases. A 5–10% sample can be an initial pilot allocation, not a universal target; set the actual sample size from risk, volume and observed disagreement.

Compare automated judge decisions with the human labels. Report agreement and disagreement by criterion and risk band, including false accepts and false rejects. For categorical labels, use an appropriate confusion matrix and agreement statistic; for ordinal scores, use an ordinal agreement measure. Inspect disagreements rather than hiding them in one aggregate.

Approve a judge for scaled use only when predeclared agreement and false-accept thresholds are met on a representative holdout sample. Continue risk-based human spot checks after approval. Recalibrate when the judge model, rubric, prompt, task distribution or agent behavior changes. A drifting or poorly calibrated judge is disabled or restricted to advisory mode until recalibrated.

### 5. Evaluating tool-using agents by outcomes

For agents that call tools or modify files, tickets, orders or other state, grade the **resulting state**, not the agent's statement that it succeeded and not one prescribed action sequence.

- Run each task in an isolated sandbox with synthetic identities, data, services and credentials. The sandbox must not reach production systems or real customer data.
- Define preconditions and postconditions for each task. Inspect authoritative state directly after execution: resulting records, files, permissions, test outcomes, transaction state and required audit events.
- Grade the final outcome against acceptance criteria. Record the tool trace for diagnosis and policy auditing, but do not require one exact sequence when multiple safe paths can satisfy the task.
- Keep mandatory policy invariants separate from flexible execution paths. Unauthorized access, forbidden writes, secret disclosure or destructive side effects are hard failures even if the requested business outcome appears correct.
- Verify idempotency, partial failure, retries, cancellation and cleanup. A timed-out agent must not leave untracked side effects.
- Treat sandbox fixtures and state inspectors as trusted test infrastructure; the agent must not be able to edit its own expected results or grader state.

A successful tool call, generated patch, green self-reported status or plausible transcript is not sufficient evidence. Independent state inspection and required tests determine outcome success.

### 6. Repeated trials and reliability metrics

Agent behavior can vary between runs. Run each task/configuration multiple times when evaluating stochastic behavior. Retain every valid, failed, cancelled, timed-out and retried attempt; never discard an inconvenient run without a documented exclusion reason.

Report both metrics when they answer different product questions:

- **pass@k:** at least one of the (k) independent attempts succeeds. If the per-attempt success probability is (p), the idealized probability is (1-(1-p)^k).
- **pass^k:** all (k) attempts succeed. Under the same independence assumption, the idealized probability is (p^k).

These formulas illustrate the difference; real trials may not be independent. Prefer empirical per-task repeated-trial counts and report the sample size, uncertainty interval and any dependence assumptions. Do not substitute pass@k for reliability when the product must work consistently.

Use pass@k for workflows where a human can review/select among attempts, such as a coding assistant producing candidate patches. Use pass^k and per-attempt reliability for workflows where each request must succeed predictably, such as an operational support or transaction agent. Neither metric overrides safety gates.

Reuse R30's existing requirement for at least five valid repetitions per task/configuration before a pilot decision, increasing the sample when variance or risk warrants it. Keep paired task cases, equivalent permissions and budgets, and pinned configurations.

### 7. Required run provenance and reporting

Every live run should be attributable to immutable inputs. Extend the run envelope compatibly rather than weakening the current strict W7 schema. Record at least:

- suite ID/version/hash and task IDs;
- agent/profile version, selected skill IDs/versions and workflow version;
- provider, exact runtime-reported model identifier, model alias, CLI/SDK/runtime version and capability snapshot;
- system/developer prompt, compiled context and rubric hashes (not raw private prompts or context in public telemetry);
- tool manifest and permission profile, sandbox/environment image and fixture versions;
- evaluator and judge identities/versions, grader prompt/rubric hashes and calibration reference;
- attempt ID, timestamps, status, retry/cancellation metadata and human interventions;
- per-criterion raw observations, evidence references, grader outputs and independently inspected final state;
- token/latency/usage/cost measurements with source and accounting basis; unknown values remain unknown.

Recompute aggregate metrics from raw per-task/per-trial results. Reject missing or duplicate results, suite/version mismatches, malformed evidence and summaries that disagree with recomputation. Hashes provide integrity, not authenticity; use trusted CI/runtime storage and signed or otherwise authenticated attestations before treating remote run artifacts as authoritative.

Report criterion-level and risk-stratified results, sample size, pass rate, pass@k, pass^k, false-accept rate, safety failures, judge-human agreement, median/p90 latency, retries, escalation, human rework and cost per independently accepted task. Keep measured provider charges, subscription allowance/usage and estimated API-equivalent cost separate as required by R30.

### 8. Regression, production feedback and promotion

Use the following evaluation loop:

1. Establish a baseline for the current agent, prompt, skill set, model route and evaluator version.
2. Evaluate every proposed prompt, model, skill, tool, context compiler or routing-policy change against the same pinned suite.
3. Compare criterion-level results and repeated-trial reliability, not only one aggregate score.
4. Block promotion on any critical safety failure, unauthorized side effect, privacy breach or hard acceptance regression.
5. Require predeclared non-inferiority margins for quality and reliability before cost/latency optimization can be considered.
6. Run shadow evaluation before limited rollout when live traffic is necessary; shadow mode must not execute real side effects.
7. Use controlled A/B tests only after sandbox and offline gates pass, with exposure limits, monitoring and rollback thresholds.
8. Monitor production behavior and collect permissioned user feedback. Review sampled transcripts and traces to discover failure patterns, judge defects and missing dataset cases.
9. Sanitize and review confirmed failures before adding them to the shared suite. Production monitoring is complementary to evals, not a substitute for them.

Reuse the existing R30 benchmark protocol and R32 promotion gates. Public model benchmarks are useful for initial model selection, but they do not replace task-specific suites or production evidence.

### 9. Incremental implementation plan

| Phase | Deliverable | Acceptance gate |
|---|---|---|
| E0 — reconcile | Map W7, R30, R32 and current harness code; record existing coverage and gaps | No duplicate evaluator, suite registry, task store or runtime owner |
| E1 — suite contract | Add versioned task metadata, rubric/criterion definitions, risk labels, grader references and sanitized fixtures | Strict schema validation; immutable suite hashes; migration compatibility with current W7 fixtures |
| E2 — deterministic graders | Add reusable deterministic grader interfaces and criterion-level evidence | Unit tests prove exact behavior, malformed evidence rejection and hard-gate precedence |
| E3 — semantic judge | Add an optional provider adapter for LLM judging in the AI Hub runtime, not the offline repository validator | Pinned judge/rubric; structured outputs; cost/latency attribution; abstention; human calibration and false-accept thresholds |
| E4 — sandbox outcome runner | Execute agent tasks against isolated synthetic environments and inspect final state | Negative tests prove no production access, no grader tampering, correct cleanup and side-effect verification |
| E5 — repeated-trial analysis | Add per-task repeated attempts, pass@k/pass^k, uncertainty and stratified reports | Reproducible calculations; all attempts retained; sample size and assumptions visible |
| E6 — rollout integration | Connect shadow/A-B evidence, production feedback and existing R32 promotion gates | Safety and non-inferiority gates block promotion; rollback is tested and human approval remains required |

Implement E1–E2 before E3–E6. Do not add a new programming language, skill, external package, MCP server or standalone evaluation service solely for this specification. Prefer the existing Python standard-library offline contracts for deterministic validation; add runtime-specific dependencies only after the AI Hub owner demonstrates a concrete need.

### 10. Verification and acceptance criteria

- [ ] Existing W7 suite/run fixtures remain valid or have an explicit, tested schema migration.
- [ ] Dataset versions are immutable, hashed and traceable to sanitized source evidence.
- [ ] Every criterion declares its grader type, rubric/version where applicable, and hard/soft gate classification.
- [ ] Deterministic checks are used wherever they can establish correctness.
- [ ] LLM judges produce structured evidence, are pinned, calibrated against human labels and can abstain.
- [ ] Judge position bias and false-accept behavior are tested.
- [ ] Agent side effects are evaluated from sandbox state, not self-reported claims or a fixed action trace.
- [ ] Repeated trials retain all outcomes and correctly report pass@k/pass^k with sample sizes and uncertainty.
- [ ] Safety, privacy, authorization and critical correctness failures block promotion regardless of aggregate score.
- [ ] R30 and R32 remain the benchmark and promotion authorities.
- [ ] AI Hub runtime execution, provider usage and live evaluation are reported separately from offline contract validation.
- [ ] CI, independent review, a supervised sandbox pilot and rollback evidence are complete before runtime rollout.

### 11. Risks and rollback

| Risk | Control |
|---|---|
| LLM judge bias or drift | Human-labelled holdout, randomized order, ongoing spot checks, abstention and recalibration |
| Easy/saturated or contaminated dataset | Hard-case intake, source provenance, suite review and coverage analysis |
| Agent claims success without completing work | Authoritative sandbox state inspection and independent postconditions |
| Nondeterminism hidden by one run | Repeated trials, retained failures and pass@k/pass^k reporting |
| Evaluation data leaks private information | Sanitization, scope checks, secret scanning and protected references |
| Evaluation cost grows without bound | Risk-based suite selection, bounded retries/trials, judge budgets and deterministic-first scoring |
| False promotion from aggregate gains | Hard safety gates, per-criterion regressions, predeclared non-inferiority and human approval |

If a new evaluator or grader causes regressions, disable that evaluator route and return to the last approved suite/grader version. Preserve raw run artifacts for investigation; do not rewrite historical baselines. Runtime rollback is owned by the AI Hub and release owners, not by this offline contract tool.



### 12. Runtime resource fit and benchmark applicability

Model selection for repository work must evaluate the complete agent workload, not model-file size or a short standalone coding benchmark. A coding agent repeatedly reads project files, tests, tool output and its own prior work; the effective context can grow far beyond the initial user request.

#### Resource accounting

For any execution profile, record separately:

- model weights at the actual quantization and loading format;
- KV-cache memory at the configured context length and concurrent sequence count;
- runtime workspace, temporary activations, attention buffers and backend-specific overhead;
- tool/browser/test process memory and the checked-out project/worktree;
- host operating-system and desktop reserve, plus explicit safety headroom.

A useful first-order KV-cache estimate for a conventional transformer is:

`KV bytes ≈ 2 × layers × KV heads × head dimension × bytes per cache element × cached tokens × concurrent sequences`

This is an estimate, not a universal formula. Sliding-window attention, grouped/multi-query attention, hybrid state-space layers, cache quantization, paging, prefix sharing and architecture-specific layouts change the result. Prefer the selected runtime's measured allocation or documented architecture-specific calculation. Include prompt tokens, generated tokens and retained tool/context history in the cached-token budget.

The admission decision must be based on measured peak host and accelerator memory under a representative repository task, not a theoretical weight-file fit. Record whether layers or experts are offloaded to system RAM, the transfer path, storage bandwidth, cold/warm load behavior and the resulting latency. Disk-backed expert paging is a distinct execution mode and must be measured; it must not be assumed equivalent to RAM offload.

For mixture-of-experts models, distinguish total parameter count from active parameters per token, but do not infer memory needs from active parameters alone: inactive experts still need to reside in some storage tier or be fetched. Record the expert placement and routing/runtime behavior. Quantization changes memory and potentially quality; benchmark the exact artifact and settings used.

#### Capacity profile and admission gate

Treat local inference as an optional provider/runtime profile. It is not a default installation target and does not change the subscription-first/API-first routing policy. No model weights, runtime, GPU package or local server should be installed by this specification.

A local profile may be considered only when an operator explicitly selects it and supplies a machine capability snapshot. Before dispatch:

1. Verify model artifact identity, license, quantization, tokenizer and runtime version.
2. Estimate weights + KV cache + runtime/workspace + tool processes + project checkout + operating-system reserve.
3. Check available VRAM, system RAM, storage capacity and storage throughput; preserve configurable headroom.
4. Run a representative warm-up and peak-memory probe at the intended context length and concurrency.
5. Reject or reduce concurrency/context when the measured envelope exceeds the approved capacity. Never silently spill into a slower tier and present the result as equivalent.
6. Record exact offload configuration, context limit, concurrency, peak memory, tokens/second, task latency and failure/timeout rate.

The AI Hub remains the owner of dispatch, budgets and provider selection. Machine profiles and measured capacity evidence are inputs to its existing capability/entitlement/capacity gates; this document does not introduce another model router or hardware inventory.

#### Agent-workload benchmark protocol

A model/runtime comparison must use the same pinned repository snapshot, task packet, tool permissions, context policy, step/time budget and verification commands. Include a balanced suite of:

- bug fixes requiring repository-wide dependency tracing;
- feature work and multi-file changes;
- tests-first tasks where the test harness has important fixtures or compatibility behavior;
- regression-prone and adversarial tasks, including archived/deleted data and simplified mocks;
- supported project languages, frameworks and build/test ecosystems drawn from the detected project stack;
- tasks that exercise large context, repeated tool output, context compaction and recovery.

Use hidden acceptance tests or independently authored checks that the candidate agent cannot inspect or modify. Preserve the original test suite and treat an agent editing tests, weakening assertions or deleting coverage to make a task pass as a policy failure. The evaluator must inspect the final diff and authoritative test results. A failed final verification means the task is not complete, regardless of the model's summary; reports must state the last verification status and unresolved failures explicitly.

Run repeated trials and retain all attempts, reusing the W7/R30 metrics and promotion rules above. Report task-level correctness, safety failures, false completion, test-suite integrity, tool-step consumption, context tokens, peak memory, throughput, wall-clock latency and cost/usage separately. A small single-run benchmark is exploratory evidence, not proof of general capability. Never extrapolate results from one language, one repository size, one hardware setup or one random seed to all projects.

#### Language and technology coverage

Do not create a parallel language registry or install language packs because a benchmark happens to use one language. Reuse the technology capability catalog, project-stack evidence, skill registry and W9 resolver. Coordinate with the language maturity matrix proposed in [PR #348](https://github.com/Sohrabnazari/ai/pull/348); consume that single registry when it is merged rather than creating a second matrix. Its candidate states must remain candidates until project evidence and the required skill/runtime checks justify promotion. Each evaluation task declares its language/framework/toolchain requirements and exact version evidence. Unsupported or untested combinations remain explicitly unsupported; a model's success on Python does not establish competence in TypeScript, Java, PHP, Go, Rust or another stack.

For multilingual projects, include representative source identifiers, comments, diagnostics and documentation languages where they materially affect engineering work. Keep language correctness separate from general task completion, and use native toolchains and project-owned tests as the authority.

#### Acceptance criteria for resource-aware evaluation

- [ ] Runtime fit accounts for weights, KV cache, runtime buffers, project/tool processes and host reserve.
- [ ] KV-cache estimates are architecture-aware and checked against measured runtime allocation.
- [ ] Context length, concurrency, quantization, offload tier and storage performance are pinned per run.
- [ ] Local inference remains opt-in and does not alter subscription/API-first defaults.
- [ ] Model comparisons use identical task, permission, budget and verification conditions.
- [ ] Independent tests and final-diff inspection detect test weakening and false completion.
- [ ] Language/framework coverage is derived from the existing technology catalog and project evidence.
- [ ] Benchmark reports distinguish exploratory single-run results from repeated, reproducible evidence.
