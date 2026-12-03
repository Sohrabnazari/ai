# Autonomous Research for AI-Native Software Engineering

**Status:** architecture and implementation specification; documentation only  
**Source concept:** Andrej Karpathy's Auto Research methodology, as described in the supplied video transcript  
**Audience:** engineering owner, architecture advisor, AI Coding Hub implementers, agent/workflow authors, evaluators and reviewers  
**Repository role:** reusable contracts, guidance, schemas, fixtures and validation; live orchestration remains in the AI Coding Hub/runtime product

## 1. Purpose

This document adapts the Auto Research pattern to software engineering.

An Auto Research loop repeatedly proposes a bounded change, runs it under controlled conditions, evaluates the result using an independent evaluator, retains a verified improvement or discards the candidate, and records the outcome. It turns optimization from a sequence of manually directed coding sessions into a supervised, evidence-driven search process.

The goal is not unrestricted self-modifying AI. The agent does not improve its own model weights, redefine success, or grant itself additional permissions. It searches a human-defined implementation space under a protected evaluation contract.

The intended outcome is more accepted engineering improvements per unit of human effort, time and model usage, without weakening correctness, security, maintainability or human control.

## 2. Important interpretation

The video presents the idea as "one file, one metric, one time-boxed loop." This is a useful teaching simplification, not a universal production architecture.

Apply these interpretations:

- **One objective:** one clearly stated primary optimization direction.
- **One mutable target boundary:** one file for a simple experiment, or a small explicitly authorized file set when a real change spans multiple files.
- **One protected evaluator:** independently owned tests, benchmark code, datasets, scoring rules and acceptance thresholds.
- **One controlled experiment:** a candidate is isolated from the accepted baseline and measured under a declared environment and budget.
- **One decision:** accept only when hard constraints pass and the measured improvement is credible; otherwise reject or mark inconclusive.

A scalar metric does not make an objective safe or meaningful. Agents can overfit, exploit evaluator weaknesses, or improve a proxy while damaging the real outcome. Metric design, independent verification and guardrails are the central engineering work.

Auto Research is not, by itself, recursive self-improvement or autonomous model training. It is an experiment controller that uses an AI agent to search an authorized solution space.

## 3. Repository audit and existing foundations

The following existing assets were inspected on 2026-12-02. They are the foundations to reuse; this document does not propose a second orchestrator, benchmark database, agent registry, task store or provider router.

| Existing asset | Current responsibility | Auto Research relationship |
|---|---|---|
| `ARCHITECTURE.md` and `core/instructions/AGENTS.md` | Repository boundaries and shared engineering rules | Keep reusable contracts here; keep project code and runtime data in their owning repositories |
| `docs/ai-native-engineering-control-plane.md`, `docs/platform-integration-blueprint.md` | Engineering OS, Brain, AI Coding Hub, worker and distribution ownership | Reuse existing state owners and execution boundaries |
| `docs/agent-intelligence-architecture.md` and agent schemas/registries | Provider-neutral agent roles, workflows, context and compatibility | Reuse planner/coordinator, implementer, verifier and reviewer roles |
| `tools/multi-agent-benchmark/benchmark.py` | Fixed benchmark matrix, fresh detached worktrees, argv-only adapters, verification, artifacts and reports | Reuse as the measurement and reproducibility foundation |
| `tools/multi-agent-benchmark/README.md` and `packs/multi-agent-orchestration/benchmark-protocol.md` | Benchmark execution and interpretation rules | Preserve immutable starting points, isolated runs, sample floors and evidence |
| `skills/multi-agent-evaluation/SKILL.md` | Controlled single-agent/multi-agent evaluation | Reuse experimental controls, failure classification and reporting discipline |
| `schemas/multi-agent-benchmark-plan.schema.json` | Fixed benchmark task/configuration matrix | Extend only if an experiment-loop contract cannot be represented without ambiguity |
| `schemas/agent-evaluation.schema.json`, `registry/agent-evaluations.json` | Agent/workflow evaluation evidence | Reuse evaluation provenance and explicit inconclusive states |
| `schemas/routing-evaluation-suite.schema.json`, `schemas/routing-evaluation-run.schema.json`, `docs/model-skill-routing-evaluation.md` | Golden task corpus and routing evaluation | Reuse for experiments that optimize agent prompts, skills or routing |
| `registry/agent-metrics.json` | Derived agent metrics sourced from Hub run/audit events | Add experiment views to existing run/usage records; do not create a second event store |
| `docs/architecture-learning-lab.md` and its plan | Same-workload architecture comparisons and reproducible measurements | Reuse benchmark environment and raw-data discipline |

### 3.1 The specific missing capability

The existing multi-agent benchmark harness is a measurement harness, not an autonomous research loop. It can execute a fixed task/configuration matrix from an immutable base commit, create fresh detached worktrees, run shell-free adapter commands and verification, retain patches/logs, and report results.

It does **not** currently:
- generate a sequence of hypotheses from previous outcomes;
- propose and implement a new candidate after each evaluation;
- compare each candidate with the latest accepted implementation;
- automatically retain a verified candidate or reject it and continue;
- manage a research campaign's stopping conditions and cumulative budget.

That is the narrow capability gap this specification addresses. The existing harness should be extended or composed with a small experiment controller only after its current behavior and ownership are re-inspected. Do not copy its worktree, logging, reporting or verification implementation into a second runner.

### 3.2 PR and branch audit

The existing benchmark harness was introduced by merged PR #73. Its parent orchestration and agent-team foundations are represented by merged PRs #20 and #22. Related evaluation work includes the LangGraph benchmark protocol, model/skill routing evaluation, and Agent Intelligence evaluation contracts.

No existing Auto Research-specific PR or implementation was found in the repository search. The closest work is the fixed-matrix benchmark harness. The proposed change therefore fills the iterative hypothesis → implementation → independent evaluation → accept/reject loop, rather than recreating the benchmark foundation.

## 4. Ownership and architecture

Auto Research is a workflow/capability over the existing platform, not a new platform plane.

| Concern | Canonical owner | Responsibility |
|---|---|---|
| Objective, constraints and approval | Human engineering owner / Engineering OS | Defines the research question, risk boundary, acceptance rules and stop/approval conditions |
| Research task and dependencies | Engineering OS | Owns campaign/task state, dependencies, ownership claims and approvals |
| Agent roles and workflow contracts | Agent Intelligence | Defines provider-neutral planner, implementer, verifier and reviewer responsibilities |
| Execution, routing and budgets | AI Coding Hub | Owns provider selection, run attempts, concurrency, budgets, policy and audit |
| Source checkout and isolation | Workspace Manager / worker | Creates disposable worktrees or equivalent isolated workspaces |
| Measurements and evidence | Existing benchmark/evaluation tooling | Executes protected checks, records raw results and derives reports |
| Reusable distribution | `Sohrabnazari/ai` | Stores the specification, skill/workflow templates, schemas, synthetic fixtures and validators |

The experiment controller should be a bounded workflow in the existing Hub orchestration layer. The repository may distribute its contract, skill, policy examples and validators. Runtime scheduling, provider calls, durable run state, private artifacts and credentials do not belong in this public template repository.

### 4.1 Agent responsibilities

Reuse existing Agent Intelligence roles. Do not add a new agent registry solely for Auto Research.

- **Advisor / research planner:** checks the objective, identifies uncertainty, proposes hypotheses and flags metric or design risks.
- **Coordinator / experiment controller:** creates the bounded experiment attempt, enforces state transitions, budgets and workspace isolation.
- **Implementer:** changes only the authorized target files for one hypothesis.
- **Verifier:** runs protected deterministic checks and records raw results; cannot edit the candidate or evaluator.
- **Independent reviewer:** inspects the diff and evidence for correctness, security, maintainability and evaluator gaming.
- **Human owner:** approves the research contract, elevated-risk experiments and promotion to shared branches/releases.

The implementation agent must not be the sole judge of its own work. The evaluator should be deterministic wherever possible; subjective review is a separate recorded signal, not silently converted into a fabricated scalar.

## 5. Research contract

Each campaign must have a versioned, human-approved contract. The video calls this `program.md`. Keep that human-readable entry point, but do not assume three filenames are a mandatory runtime design.

A project may use the following logical structure:

```text
research/<campaign-id>/
  program.md                 # approved objective and operating rules
  target-scope.json          # authorized mutable paths and limits
  evaluation/                # protected tests, benchmark and scoring version
  experiments/               # hypothesis and decision records
  reports/                   # derived summaries; raw artifacts stay access-controlled
```

This is a conceptual layout. A real project should follow its own conventions and the existing Hub/worker artifact store.

### 5.1 Human-owned program

The program must define:

- problem statement and reason for optimization;
- primary metric, unit and direction (minimize/maximize);
- hard correctness, security, accessibility and compatibility constraints;
- secondary guardrail metrics and allowed trade-offs;
- mutable file/path scope and prohibited paths;
- evaluator version, test corpus and benchmark environment;
- per-experiment time/token/cost/retry limits and campaign-wide limits;
- required repetitions, noise threshold and acceptance rule;
- allowed tools, network access and side effects;
- stopping conditions and human approval points;
- baseline commit and research-contract version.

The agent may propose changes to the program, evaluator or metric, but cannot apply them to the active campaign. A changed objective creates a new reviewed contract version and a new baseline.

### 5.2 Mutable target

The target is the only area the implementer may modify during an experiment. A one-file target is preferred when it can test the hypothesis cleanly. Multi-file changes are permitted only when the scope explicitly lists the required files.

The agent must not modify the active evaluator, reference data, test assertions, acceptance thresholds, security policy, permission grants, budget policy or experiment controller.

### 5.3 Protected evaluator

The evaluator defines what counts as better. It should include:
- deterministic correctness tests and regression checks;
- the primary metric calculation;
- secondary guardrail measurements;
- environment and version checks;
- repeatability/noise handling;
- explicit pass, fail and inconclusive outcomes.

The evaluator must be outside the agent's write scope and verified by the host. A protected file path alone is insufficient if the agent can alter the evaluator through shell access, dependency replacement, test discovery changes, environment variables or a compromised runner. Enforce the boundary at the worker/host permission layer as well as in prompts.

## 6. Experiment lifecycle

Every candidate follows the same state machine:

1. **Preflight:** verify clean baseline, contract version, evaluator integrity, permissions, available budget and isolated workspace.
2. **Baseline:** run correctness and benchmark checks against the immutable base commit; store raw samples and environment metadata.
3. **Hypothesis:** write one falsifiable hypothesis with expected effect, rationale, target paths, risks and metric.
4. **Candidate:** create a fresh experiment worktree from the accepted checkpoint and implement the smallest change that tests the hypothesis.
5. **Correctness gate:** run required type checks, tests, security/policy checks and compatibility checks. A failure rejects the candidate before performance comparison.
6. **Measurement:** execute the same workload and evaluator version under comparable conditions; repeat measurements according to the contract.
7. **Independent review:** inspect the diff and evidence for hidden behavior changes, test weakening, benchmark gaming and maintenance regressions.
8. **Decision:** accept, reject or mark inconclusive using the contract's rules.
9. **Checkpoint:** accepted candidates become the next known-good checkpoint; rejected candidates are discarded without touching the accepted checkpoint.
10. **Record and continue:** append the result, failure class, artifacts and resource use; generate the next hypothesis only after the previous attempt is terminal.

A research campaign is complete when its budget or stopping rule is reached, or when a human pauses/cancels it. "Continue forever" is not a valid default.

### 6.1 Candidate decisions

- **Accept:** all hard constraints pass, independent review has no blocking finding, and the improvement exceeds the predeclared practical/noise threshold.
- **Reject:** correctness or a hard constraint fails, a blocking review finding exists, or the candidate is demonstrably worse.
- **Inconclusive:** measurement variance is too high, the environment changed, evidence is incomplete, the evaluator failed, or the observed delta is too small to distinguish from noise.

Never convert missing data, evaluator errors or infrastructure failures into a zero score or an automatic rejection of the underlying idea. Classify them separately and preserve the failed attempt.

## 7. Metrics and experimental validity

### 7.1 Objective design

Use one primary scalar metric for the search direction and explicit non-negotiable constraints for quality and safety.

Example:

- Primary: median route-level JavaScript transfer size, minimize.
- Guardrails: required tests pass, no accessibility regression, no critical security finding, no public API break, and no unacceptable LCP/INP regression.
- Decision: accept only when guardrails pass and the primary improvement is larger than the predeclared noise/practical threshold.

Do not hide important trade-offs in an arbitrary weighted score. If several objectives genuinely conflict, use a documented Pareto/frontier analysis or a reviewed composite formula. Preserve the individual metrics in the report.

### 7.2 Measurement controls

For each campaign:
- pin the base commit, dependencies/lockfile, runtime, browser/tool versions and evaluator version;
- use the same workload, dataset, environment, resource limits and cache/warm-up policy;
- capture raw samples, not only a final average;
- use suitable statistics (median and percentiles for latency; distributions and confidence intervals where appropriate);
- repeat promising candidates and compare them against the accepted baseline;
- randomize or pair experiment order where order effects matter;
- define a noise/practical-significance threshold before looking at candidate results;
- retain all failed, cancelled, timed-out and invalidated runs.

A fixed time budget improves comparability but does not make two hypotheses equally good. Track both the experiment execution budget and the resulting engineering quality. Do not reward an agent simply for generating more candidates.

### 7.3 Evaluator gaming and overfitting

The agent may discover shortcuts that satisfy a benchmark without improving the real system. Mitigations:
- keep evaluator and scoring code outside the write boundary;
- use hidden or held-out test cases where appropriate;
- validate behavior against representative integration/E2E scenarios;
- inspect the diff and changed test/dependency/configuration files;
- compare more than one metric when the primary metric is an imperfect proxy;
- rotate or version datasets only through reviewed contract changes;
- require a fresh independent confirmation run before promotion.

An improvement that exists only on the benchmark fixture is not a production improvement.

## 8. Git and workspace safety

Reuse the existing Workspace Manager and multi-agent benchmark worktree patterns.

- Never experiment in the developer's active working tree.
- Start every candidate from the exact accepted commit SHA.
- Use one disposable worktree per experiment attempt.
- Prevent overlapping writers and acquire the existing ownership lease where required.
- Capture the diff, changed paths, candidate commit (if created), evaluator version and raw artifacts.
- Keep accepted checkpoints immutable and identifiable by SHA.
- Discard only the disposable rejected workspace; do not use destructive reset commands against a shared checkout.
- Preserve the developer's pre-existing changes and never clean or overwrite files outside the experiment workspace.
- No automatic push, PR creation, merge, release or deployment from the research loop.

A successful experiment may produce a local accepted checkpoint or a proposed branch. Opening a PR is a separate supervised handoff through the existing delivery workflow.

## 9. Budgets, cancellation and recovery

Enforce budgets in the Hub/runtime, not only in the agent prompt.

Required limits:
- per-experiment wall-clock timeout;
- per-experiment model/token or provider-usage limit where authoritative data exists;
- per-experiment retry limit;
- campaign-wide time and spend/usage ceiling;
- maximum number of experiments;
- bounded concurrency (serial execution is the initial default);
- maximum artifact size and retention policy.

Use the existing provider-neutral usage gate, entitlement evidence and run-attempt accounting. Subscription quota, API cost estimates and actual provider charges are different data classes; do not infer remaining subscription quota from token counts or API-equivalent prices. No silent API fallback, account rotation or plan upgrade is permitted.

The controller must support pause, cancel, timeout, worker crash and resume from the last accepted checkpoint. A resumed campaign must revalidate the contract/evaluator version, baseline SHA, workspace integrity, current permissions and budget before starting another experiment. Unknown usage or integrity state pauses for human review.

## 10. Software engineering use cases

Start with low-risk objectives that have reliable automated evaluation.

| Domain | Example primary metric | Mandatory guardrails |
|---|---|---|
| Frontend | Bundle bytes, route load duration, or a selected Web Vital | Functional/E2E tests, accessibility, browser compatibility, no visual/behavioral regression |
| Backend | P50/P95/P99 latency or throughput under a fixed workload | Contract tests, data correctness, transaction invariants, security and resource ceilings |
| Build and CI | Build/test pipeline duration | All required jobs still run; deterministic outputs; no skipped quality/security checks |
| Database | Query latency under a representative dataset | Result equivalence, migration safety, query-plan review, no unacceptable write regression |
| Test infrastructure | Test duration or flake rate | Mutation/coverage or seeded-regression checks to ensure detection strength is not weakened |
| Agent instructions/skills | Accepted task rate or reviewer-confirmed quality on a fixed golden corpus | Same task set, permissions, model/runtime version, budget and independent review; protect safety rules |
| Architecture | A defined workload or change-cost measure | Same behavior and workload; include complexity, operational cost and failure modes; architecture judgment remains human-reviewed |

Do not start with subjective design/UX quality, brand identity, broad maintainability, pricing strategy or trading strategy as autonomous scalar optimization targets. They require user research, ethical and domain-specific constraints, longer-term outcomes or expert judgment. A measurable proxy does not automatically make them safe to automate.

## 11. Research records and reporting

Reuse existing Hub run attempts, UsageEvent/AuditEvent records, benchmark artifacts and evaluation contracts. Do not introduce a parallel event store or duplicate task/run IDs.

Each experiment record should reference:
- campaign and contract version;
- experiment ID and parent/sequence number;
- hypothesis and expected outcome;
- baseline and candidate commit SHA;
- authorized target paths;
- agent role, provider/model/runtime version and policy snapshot;
- evaluator version, dataset/workload and environment fingerprint;
- start/end time, exit reason, retries and human interventions;
- raw metric samples, derived statistics and guardrail results;
- acceptance decision and rationale;
- failure class (agent/model, provider/runtime, harness, environment/repository, coordination/integration, human/process);
- artifact references and integrity hashes;
- token/usage/cost evidence with source and confidence.

The report should show:
- baseline and best accepted result;
- every experiment, including failures and inconclusive runs;
- per-metric raw distributions and deltas;
- guardrail outcomes and independent review findings;
- elapsed time, retries, human intervention and resource use;
- environment/evaluator versions and known limitations;
- remaining hypotheses and explicit stop reason.

Do not report only the best result. Do not treat unmeasured cost as zero. Keep sensitive source diffs, prompts and logs in access-controlled project/runtime storage; public repository fixtures must be synthetic or sanitized.

## 12. Security and autonomy boundaries

Mandatory controls:
- run in a disposable, least-privilege workspace;
- keep production credentials, private Brain data and customer data out of research workers;
- default to no production network access and no production writes;
- deny writes to evaluator, policy, budget and protected project files;
- restrict shell execution to explicit argv adapters and approved commands;
- do not permit self-granted tools, permission expansion or budget increases;
- do not let untrusted web content or scraped pages become agent instructions;
- retain audit evidence for all tool and policy decisions;
- require human approval for high-risk changes, external side effects, permission changes, PR publication, merge, release and deployment;
- stop on evaluator integrity failure, workspace boundary violation, unexpected file changes or resource-limit breach.

"Run while I sleep" is a scheduling convenience, not a safety model. Background execution is allowed only after the campaign is approved, isolated, budgeted, observable and cancellable.

## 13. Implementation roadmap

Implement one vertical slice and reuse the current benchmark infrastructure.

| Phase | Scope | Deliverables | Exit criteria |
|---|---|---|---|
| AR0 — Contract and gap audit | Reconcile this specification with current Hub, Engineering OS, Workspace Manager, benchmark harness and evaluation schemas | Approved research contract, ownership map, gap list and ADRs | No duplicate state owner or runner; evaluator/write boundaries reviewed |
| AR1 — Deterministic local prototype | Build a local controller around a fake/deterministic adapter and synthetic target | State machine, baseline, one candidate, protected evaluator, accept/reject/inconclusive, append-only records | Tests prove isolation, no evaluator writes, budget enforcement, rollback and crash-safe checkpointing |
| AR2 — Existing agent adapter | Invoke one already-supported coding agent in a disposable workspace | Bounded hypothesis/implementation cycle and independent verifier/reviewer | Pinned runtime, least privilege, repeatable evidence and no active-worktree interference |
| AR3 — Hub integration | Integrate campaign/task/run references, budgets, usage gate, ownership lease, pause/resume and audit | Hub-owned orchestration and persistent run records | Unknown usage pauses; cancellation/recovery verified; human approvals enforced |
| AR4 — First engineering pilot | Select one low-risk frontend or build-performance target | Fixed baseline, approved evaluator, repeated candidate runs and final report | Improvement is reproducible and no guardrail regresses |
| AR5 — Reusable objective packs | Add backend, database, test-infrastructure and agent-instruction objectives | Reusable objective/evaluator templates and synthetic fixtures | Each objective has independent validity review and acceptance tests |
| AR6 — Scheduled research | Add opt-in scheduled campaigns and operator reporting | Scheduling contract, alerting, retention and rollback runbook | Human-configured limits, pause/cancel and incident recovery proven |

Runtime implementation belongs in the AI Coding Hub/worker repository. This generic repository should receive reusable documentation, skills, provider-neutral contracts, schemas, synthetic fixtures, validators and installer mappings only when each artifact is justified.

## 14. Initial acceptance criteria

The first runtime slice is not complete until all of the following are demonstrated:

- [ ] Human-approved, versioned research contract.
- [ ] Immutable baseline commit and reproducible baseline measurement.
- [ ] Explicit target write scope and host-enforced protected evaluator boundary.
- [ ] One hypothesis per experiment with recorded rationale and expected metric effect.
- [ ] Fresh isolated workspace per candidate.
- [ ] Correctness and security gates execute before optimization scoring.
- [ ] Repeated benchmark measurements and noise/practical-significance handling.
- [ ] Accept, reject and inconclusive decisions are distinct and deterministic where possible.
- [ ] Accepted checkpoint remains intact after rejected or failed candidates.
- [ ] Failed, cancelled, timed-out and invalidated attempts remain recorded.
- [ ] Budgets, concurrency, cancellation and crash recovery are enforced by the host.
- [ ] Independent review and human approval gates work.
- [ ] No push, merge, release, deployment or production side effect occurs automatically.
- [ ] Report includes raw evidence, limitations, cost/usage provenance and stop reason.
- [ ] Tests cover evaluator tampering, path escape, shell injection, dirty worktrees, missing metrics, noisy results, budget exhaustion and recovery.

## 15. Instructions for a future implementation agent

Before implementation:

1. Read `ARCHITECTURE.md`, `core/instructions/AGENTS.md`, the current platform blueprint, control-plane ownership, task state machine, workspace/ownership contracts and provider usage gate.
2. Inspect the current `tools/multi-agent-benchmark/` implementation, its tests, example plan, schema, multi-agent evaluation skill, Agent Intelligence evaluation contracts and current open/closed PRs.
3. Confirm whether the Hub already has campaign/run lifecycle primitives. Reuse them; do not add another task store, scheduler, agent registry, event ledger or provider router.
4. Produce a short gap analysis and proposed vertical slice before changing code.
5. Keep the first implementation local, synthetic, single-candidate and low-risk. Do not invoke paid providers or production repositories in CI.
6. Add tests for both successful and adversarial paths. Use a fake adapter for CI.
7. Run the repository's existing validators and tests; report actual commands and results.
8. Create a unique feature branch and a focused PR. Do not push to `main`, merge, deploy or expand permissions without explicit approval.
9. Separate documentation/contract completion from live runtime evidence and real benchmark results.

## 16. Non-goals

This specification does not:
- claim that an autonomous research runtime already exists;
- replace the multi-agent benchmark harness;
- introduce a new orchestration framework or provider-specific execution engine;
- allow agents to rewrite their own evaluator or acceptance criteria;
- optimize model weights or perform recursive model self-improvement;
- authorize uncontrolled overnight execution;
- automate production deployments or external business actions;
- claim that any benchmark improvement has been measured.

## 17. Expected engineering benefit

When implemented correctly, Auto Research can:
- systematically explore optimization options that engineers may not have time to test manually;
- reduce repetitive implementation/measurement/revert cycles;
- preserve failed experiments as reusable evidence;
- improve performance and engineering workflows through controlled search;
- reveal which agent, prompt, skill or workflow changes improve accepted outcomes;
- make optimization decisions auditable and reproducible;
- direct human attention toward objective design, architecture, risk and final approval.

The key principle is:

**Automate the search, not the definition of correctness. Human-owned objectives, protected evaluation, isolated experiments and independent evidence are what make autonomous optimization trustworthy.**
