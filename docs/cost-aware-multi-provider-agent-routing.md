# Cost-Aware Multi-Provider Agent Orchestration

**Status:** implementation-agent design guidance; documentation only  
**Snapshot:** 2026-12-02  
**Audience:** AI Coding Hub, Engineering OS, provider/runtime adapter owners and implementation agents

## 1. Purpose

Define how the AI-native engineering platform should use existing consumer subscriptions and separately billed API models to deliver more accepted engineering work at lower cost.

The immediate operator context for this design is:

- Claude Pro subscription: USD 20/month.
- Grok subscription: USD 30/month.
- Combined fixed subscription spend: USD 50/month.
- The operator supplied weekly coding-agent usage records covering 2026-07-06 through 2026-11-23, with a displayed aggregate of 10,270,645,412 tokens and USD 1,826.55.
- The operator supplied an API price comparison for GPT-6 Luna, Claude Haiku 5.5, Grok 4.3, Qwen3.8-27B, GPT-6.1 Terra, Grok 4.7, Claude Sonnet 5.5 and Claude Opus 5.5.
- The operator supplied a model benchmark screenshot showing overall scores and estimated cost per successful task.

These are operator-provided planning inputs, not independently verified provider invoices, current price quotes, subscription entitlements or reproducible benchmark results. Keep them as dated, provenance-labelled observations. Do not hardcode them as provider truth.

## 2. Reuse existing platform ownership

This design extends existing architecture. It does not create another orchestrator, scheduler, provider router, usage ledger, account inventory, agent registry or task database.

| Concern | Canonical owner | Required behavior |
|---|---|---|
| Product task state, dependencies and ownership | Engineering OS | Owns task lifecycle and file/workspace ownership |
| Run orchestration, provider routing, budgets and audit | AI Coding Hub | Owns execution attempts and policy-enforced dispatch |
| Provider identity, subscription and feature entitlement | P8 account/entitlement contracts | Separates plan, authentication and feature evidence |
| Runtime compatibility and tested concurrency | P6 / P13 evidence | Records tested runtime capabilities and effective capacity |
| Usage allowance and pause/continue | P7 and provider-neutral Q5 | Uses fresh, run/task/attempt-scoped evidence |
| Dispatch authorization | P9 and existing Hub policy | Makes the final deterministic decision |
| Agent roles, context and workflow definitions | Agent Intelligence | Defines provider-neutral roles, anti-jobs and typed outputs |
| Evaluation and quality evidence | Existing golden-task/evaluation system | Compares equivalent tasks and records acceptance outcomes |

Read the canonical documents and PRs #48, #105, #134, #148, #153, #154, #156, #163, #164 and #165 before implementation. Check their current GitHub state and exact ownership before changing code.

## 3. Billing and access model: never conflate subscriptions with API

A provider integration must declare one explicit billing mode:

- `subscription`: execution through a supported first-party consumer product/runtime, within that product's native allowance.
- `api_metered`: provider API key and per-token or other metered billing.
- `managed_workspace`: organization-managed access and billing.
- `local`: local model inference with measured host cost.
- `unknown`: billing/access cannot be established; dispatch is blocked or requires operator review.

Claude Pro and Grok subscriptions are not general API credits. Do not assume a subscription login can be reused as a generic API endpoint, that a subscription provides unlimited usage, or that it authorizes third-party clients. Use only documented, supported product integrations and respect their terms.

Keep subscription consumption and API costs separate in telemetry and reporting. Do not silently fall back from a subscription runtime to a paid API. Any API dispatch requires an explicit API billing mode, an enabled provider/model, a budget reservation, and the applicable approval policy.

A plan name is not proof of current authentication, model access, tool availability, remaining allowance, reset time, concurrency or cloud execution entitlement. Reuse P8/Q5/P13/P9 evidence and fail closed on unknown or stale facts.

## 4. Two-level execution strategy

### 4.1 Subscription-backed supervisory lane

The current operator's intended allocation is:

- **Claude Pro / Claude Code:** primary planner and supervisor for requirements clarification, architecture, task decomposition, high-risk decisions, final integration review and escalation. Select the strongest model actually exposed by the authenticated Claude runtime for the specific task; do not assume a named model is included in Pro or available at all times.
- **Grok subscription:** optional independent research, alternative reasoning and review lane when the supported Grok product/runtime is available. Do not assume consumer Grok access is a callable API or that Grok and Cursor allowances are independent.
- **Human:** owns product intent, policy exceptions, approvals for risky actions, merge and deployment.

The subscriptions are fixed-cost access channels, not unlimited worker pools. Their usage should be budgeted using each product's own usage windows and current evidence.

### 4.2 API-backed specialist lane

Use API models only for bounded work where a supported API integration is configured and its measured value justifies the cost.

The operator-provided price table suggests the following candidate tiers, but all prices must be verified before activation:

| Candidate | Supplied input / 1M | Supplied output / 1M | Initial role |
|---|---:|---:|---|
| GPT-6 Luna | $0.05 | $0.25 | Routine low-risk worker |
| Claude Haiku 5.5 | $0.10 | $0.50 | Routine worker / second-pass checks |
| Grok 4.3 | $1.25 | $2.50 | Mid-tier coding/reasoning |
| Qwen3.8-27B | $0.50 | $3.00 | Candidate coding specialist |
| GPT-6.1 Terra | $0.50 | $2.50 | Mid-tier implementation |
| Grok 4.7 | $2.00 | $6.00 | High-capability escalation |
| Claude Sonnet 5.5 | $2.00 | $10.00 | High-capability implementation/review |
| Claude Opus 5.5 | $4.00 | $20.00 | Exceptional architecture/review |

The registry must store provider, exact model ID, billing mode, source URL, observed_at, currency, input/output rates, cache rates where applicable, reasoning/tool capabilities, context constraints, rate limits, status and verification state. Prices are time-sensitive and must not be inferred from a model name or benchmark screenshot.

## 5. Task routing policy

Route by task complexity, risk, uncertainty, tool requirements, context needs and measured acceptance—not by model prestige or raw parameter count.

| Task class | Default lane | Escalation condition |
|---|---|---|
| Repository exploration, summaries, symbol lookup | Cheapest verified subscription/API worker | Ambiguous architecture or incomplete context |
| Documentation, comments, changelog, simple tests | Lowest-cost capable worker | Requires domain judgment or substantial synthesis |
| Small isolated UI/component change | Low-cost coding worker | Complex state, accessibility, performance or cross-package impact |
| Type fixes, formatting, mechanical refactor | Low-cost worker plus deterministic checks | Public API or broad dependency changes |
| API integration and business rules | Mid-tier coding/reasoning worker | Security, data integrity or cross-service implications |
| Multi-module feature | Mid/high-tier worker after approved task contract | Uncertain design, migration or broad blast radius |
| Independent review | Different provider/model from builder where practical | High risk or reviewer disagreement |
| Architecture, threat model, irreversible changes | Claude supervisor; strongest eligible reasoning model | Human architecture/security review required |
| Final acceptance | Independent verifier + Claude supervisor | Human approval for merge/release/deploy |

Rules:

1. One primary implementation worker per task by default.
2. Add a second agent only for a distinct role: test generation, independent review or a genuinely independent alternative.
3. Builder and reviewer should not share the same model session or write scope.
4. Escalate only the unresolved portion; do not resend the entire task history unnecessarily.
5. Retry at most twice automatically, with failure classification and a changed strategy.
6. Never let a worker self-authorize a more expensive model, raise its budget or change task permissions.
7. The Hub's deterministic policy makes dispatch decisions; model-generated routing suggestions are advisory.

## 6. Evidence-based model selection

The supplied benchmark screenshot reports an overall score and a cost-per-successful-task metric. This is a better decision direction than token price alone, but it cannot be adopted as verified truth without the benchmark definition, task set, sample count, scoring rubric, model versions, provider settings, context, tools, retry policy and cost accounting.

The supplied LocalScore leaderboard is also a candidate discovery source, not a production routing authority. Scores, Elo, context windows and throughput must be tied to the exact model version, quantization, runtime and evaluation date. A model's advertised context is not proof that the selected endpoint/runtime supports that context economically.

Create a local golden-task evaluation set from representative repository work:

- React/Next.js/TypeScript feature implementation.
- Nx workspace and package-boundary changes.
- REST integration, validation and error handling.
- Unit/integration test authoring and repair.
- Bug diagnosis from logs and failing tests.
- Read-only code review and security-sensitive diff review.
- Documentation grounded in the actual codebase.

For every candidate, hold task packet, repository snapshot, tool permissions, test commands and acceptance rubric constant. Record:

- task accepted or rejected by independent review;
- correctness and escaped defects;
- rework, retries and human correction time;
- input/output/cache tokens and actual billed cost;
- latency and time-to-accepted-change;
- tool failures, context truncation and policy denials;
- cost per accepted task and cost per accepted PR.

Do not compare a subscription's fixed monthly price to API token cost without allocating subscription usage consistently. Report marginal API cost, fixed subscription cost and fully allocated cost separately.

## 7. Usage data: interpret the operator report carefully

The supplied report displays 10,270,645,412 aggregate tokens and USD 1,826.55 across the listed weekly records. It includes unusually large cache-read volumes and weekly cost changes. The report's aggregation may be based on provider-specific accounting or a CLI usage estimator; it is not necessarily equivalent to invoices.

Before optimizing from it, reconcile:

1. Provider invoice/usage dashboard totals against the CLI report.
2. Whether cache-read tokens are counted as billable, discounted or informational for each provider.
3. Whether the weekly rows represent complete, non-overlapping periods.
4. Whether subscription usage is assigned an estimated cost by the reporting tool.
5. Whether model aliases changed during the report window.
6. Whether the displayed total includes retries, tool calls or duplicate accounting.

Store raw private usage exports only in the operator's private local state. Public repository fixtures must be synthetic. Keep a sanitized aggregate only when it cannot identify an account or expose private activity.

## 8. Initial cost policy for this operator

The current fixed subscriptions total USD 50/month. Start with no new hardware purchase and no automatic Qwen API commitment. Validate the subscription-backed workflow first.

Suggested initial API policy (operator-adjustable):

| Guardrail | Initial value |
|---|---:|
| Monthly API budget | USD 30 |
| Per-task default API budget | USD 0.50 |
| Exceptional escalation ceiling | USD 2.00/task |
| Automatic retries | 2 |
| Concurrent implementation workers | 2 initially; a third only after Phase 13 capacity evidence and explicit approval |
| Concurrent high-cost workers | 1 |
| API auto-top-up | Disabled |
| Silent subscription-to-API fallback | Forbidden |
| Merge / release / deployment | Human approval |

These are proposed policy defaults, not usage guarantees. A budget must be reserved before dispatch and reconciled against actual provider usage after completion. Unknown pricing, unknown billing mode or unavailable budget means no API dispatch.

Subscription limits are tracked separately using native provider windows. If no supported authoritative usage source exists, preserve the state as unknown/manual-review; do not scrape private pages or invent remaining quota. A usage observation must be scoped to the provider, product, account alias, run, task and attempt.

## 9. Dashboard requirements

Extend the existing AI Hub dashboard and UsageEvent/AuditEvent contracts. Do not create another dashboard backend or telemetry ledger.

Required views:

1. **Overview:** accepted tasks/PRs, success rate, rework, active runs, latency, spend and policy denials.
2. **Model comparison:** task-class quality, cost per accepted task, latency and evaluation sample count.
3. **Provider accounts:** subscription/API/local billing mode, verified capabilities, entitlement evidence, usage freshness and native reset window.
4. **Live orchestration:** workflow DAG, worker role/model, run state, worktree, dependencies, retries and cancellation.
5. **Cost explorer:** subscription fixed cost, API metered spend, local operating cost, cached tokens and task-level budget reservations.
6. **Evidence:** task contract, exact diff, command/test exit codes, reviewer findings and acceptance decision.
7. **Policy controls:** supervised/semi-autonomous/highly-autonomous mode, allowed models, per-task budget, concurrency and approval requirements.

The supplied screenshot is a useful visual reference for a model benchmark table, but the platform should show sample count, evaluation date, model/version and provenance alongside scores. Never display a synthetic estimate as measured production performance.

## 10. Autonomy modes

Expose autonomy as an explicit per-project or per-session policy profile. It must change enforceable permissions, not merely the prompt.

| Mode | Agent authority | Human responsibility |
|---|---|---|
| Supervised | Agents plan/execute/test/review within task scope; risky actions require approval | Approve important changes, PR publication, merge and deployment |
| Semi-autonomous | Agents plan, execute, test, review and open PRs within budgets and policy; exceptions pause | Handle exceptions and approve merge/deployment |
| Highly autonomous | Agents may progress through approved lifecycle steps and bounded retries; all external/irreversible actions remain constrained by explicit policy | Set policy, inspect audit/evidence, approve high-impact actions |

The Hub/worker host enforces file scope, process/network access, secrets boundary, budget, concurrency, action approvals and cancellation. A prompt or Claude settings file is not a security boundary.

For the initial rollout, use supervised mode. Promote a task class to semi-autonomous only after golden-task evidence. Highly autonomous mode requires a separate risk review and a proven rollback/recovery path.

## 11. Claude Code configuration guidance

Treat Claude Code settings as one runtime projection of the canonical policy, not the policy database.

- Keep user-global defaults conservative and project-specific permissions in the project scope.
- Use supported permission modes and sandbox settings verified against the installed Claude Code version.
- Keep secrets and credential paths denied; require approval for push, merge, deployment, destructive commands and external side effects.
- Use hooks for deterministic lifecycle checks and lightweight feedback; keep final acceptance at the task boundary.
- Do not set `bypassPermissions` to achieve autonomy.
- Do not copy unverified community keys or environment variables into settings.
- Validate settings against the official schema and installed CLI behavior.
- Use Claude subagents for Claude-native roles only. External GPT/Grok/Qwen workers require separate supported adapters; Claude Code's subagent model field is not a universal provider router.
- Keep subscription authentication and API credentials separate. Never export or copy OAuth/session credentials between providers or machines.

## 12. Implementation sequence for a future agent

### Stage 0 — Audit and evidence

- Read the control-plane, Agent Intelligence, Phase 11–13, provider execution, P7/P8/P9/P13, and local-worker documents.
- Audit open PRs and branches, especially #153, #154, #156, #163, #164 and #165.
- Identify which parts are already specified, implemented, draft-only, runtime-unverified or missing.
- Verify current subscription product names and actual supported integrations locally with operator consent; do not inspect credentials.
- Reconcile the operator usage report against provider dashboards/invoices outside the public repository.

### Stage 1 — Registry and policy contracts

- Extend the existing model/provider registry with verified model IDs, billing mode, dated prices, capabilities and source provenance.
- Extend existing routing policy with task class, risk, quality threshold, cost ceiling and escalation rule.
- Reuse existing budget and usage contracts; do not add a second ledger.
- Add synthetic fixtures for subscription, API-metered, local, unknown and stale states.

### Stage 2 — Shadow routing and cost accounting

- Implement routing recommendations in shadow mode only.
- Do not dispatch automatically.
- Compare predicted route and estimated cost with actual human-selected model and actual provider cost.
- Test fail-closed behavior for missing price, unknown billing mode, stale usage and unavailable entitlement.

### Stage 3 — Bounded worker execution

- Integrate only supported subscription runtimes and explicitly configured API adapters.
- Begin with one cheap worker and one independent reviewer.
- Use existing Hub task DAGs, Workspace Manager worktrees and action-bound approvals.
- Keep all API dispatch behind a monthly budget and per-task reservation.

### Stage 4 — Dashboard and golden-task evaluation

- Extend the existing dashboard and event contracts.
- Run the same golden tasks across candidates.
- Promote a model/task route only when quality and safety thresholds are met and cost per accepted task improves.

### Stage 5 — Supervised pilot and mode promotion

- Pilot on one non-production repository slice.
- Require independent review, deterministic tests and owner approval.
- Measure accepted outcomes, rework, latency, cost and policy violations.
- Promote only proven task classes to semi-autonomous operation.

## 13. Acceptance criteria

- [ ] Subscription and API billing are distinct in configuration, dispatch, telemetry and reporting.
- [ ] Claude Pro and Grok consumer subscriptions are not treated as API credits or unlimited endpoints.
- [ ] Model prices and benchmark results have source, timestamp, version and verification state.
- [ ] Unknown entitlement, billing mode, quota or pricing fails closed.
- [ ] No silent API fallback, account rotation, quota pooling or automatic top-up exists.
- [ ] Routing is deterministic and explainable; model suggestions cannot grant permissions or raise budgets.
- [ ] Builder/reviewer separation and worktree/file ownership are enforced.
- [ ] Usage and cost are attributed to exact run/task/attempt and reconciled with provider evidence.
- [ ] The dashboard distinguishes measured, estimated, synthetic and operator-attested data.
- [ ] Golden-task evaluation measures cost per accepted outcome, quality, rework and latency.
- [ ] Autonomy modes enforce different permissions in the Hub/worker host.
- [ ] Claude settings are validated against the installed version and do not bypass security.
- [ ] No real account usage export, credential, personal identifier or private repository content is committed.
- [ ] Runtime completion is not claimed until tests, provider smoke tests and a supervised pilot produce evidence.

**Current status:** design guidance only. This document does not implement provider adapters, access subscription APIs, verify current prices/entitlements, run model benchmarks, change Claude settings, or authorize paid execution.

## 14. IDE subscription efficiency: measure equivalent work, not message counts

This section defines a reproducible comparison for IDE-centric workflows such as VS Code and PhpStorm. It does not assert current Copilot, Cursor, Claude or other plan prices, message allowances, premium-request multipliers, context limits or model availability. Those values change and must be verified from current first-party product documentation and the authenticated runtime.

### 14.1 Normalize the workload

A fair comparison must hold the engineering task constant rather than compare raw chat counts. Record a workload profile for each evaluation:

- IDE and exact extension/plugin version (for example, VS Code or PhpStorm).
- Provider product, plan tier, billing mode and exact selected model/runtime identifier.
- Repository snapshot/commit, language and framework mix, package manager and test commands.
- Task class, risk, acceptance criteria and permitted tools/actions.
- Context packet: selected files, symbol/repository retrieval, instructions, history policy, exclusions and measured input tokens where exposed.
- Work shape: single-file edit, multi-file change, codebase question, test repair, refactor or review.
- Active work duration and number of distinct tasks; do not equate idle IDE time with model usage.

Lines of code are not a context-size metric. A 10,000-line selection may tokenize very differently depending on language, comments, generated content and repetition. Record the actual selected/context token count when the product exposes it; otherwise mark it unavailable rather than estimate it from LOC.

### 14.2 Capture the product capability matrix

For each IDE/provider combination, probe and record evidence for:

| Capability | Evidence to capture |
|---|---|
| IDE availability | Officially supported IDE, extension/plugin version and installation status |
| Chat and agent modes | Available modes, tool permissions, edit/apply behavior and limitations |
| Multi-file context | How files are selected, indexed, retrieved and excluded; maximum observed context under the tested workflow |
| Language support | Actual project languages, framework-aware features, LSP/compiler integration and known gaps |
| Terminal and test loop | Whether the agent can run commands, inspect output and iterate; approval behavior |
| Repository awareness | Symbol search, workspace indexing, monorepo/package graph support and freshness behavior |
| Context controls | Ignore files, include/exclude rules, context visibility and history compaction behavior |
| Quota and throttling | Native usage unit, window, reset evidence, warning behavior and observed cooldowns |
| Reliability | Tool errors, interrupted runs, context truncation, latency and recovery behavior |

A feature listed on a marketing page is a candidate capability, not runtime evidence. Keep the states documented, configured, observed, tested and verified separate.

### 14.3 Compare at the same context and task size

1. Select a representative golden task and freeze the repository commit, prompt, context files, tool permissions and acceptance rubric.
2. Run each candidate with the same relevant context. If a product cannot expose or reproduce the same context, record the difference and do not claim a strict same-token comparison.
3. Repeat enough times to expose variance; record sample count and failed/interrupted attempts.
4. Use an independent reviewer and deterministic project checks to decide whether the result is accepted.
5. Capture input/output/cache tokens when available, native quota units consumed, latency, retries, human correction time and accepted outcome.
6. Repeat across short and long context, single-file and multi-file tasks, and each relevant language/framework family.
7. Keep subscription usage separate from API-metered token cost. Do not convert a premium request, chat turn or provider-native quota unit into tokens unless the provider publishes a defensible conversion.

### 14.4 Report the decision metrics

Report at least:

- accepted tasks and accepted changes per active engineering hour;
- accepted tasks per dollar of fixed subscription cost, using an explicitly stated allocation method;
- native quota consumption per accepted task, separately for each provider and window;
- API cost per accepted task for metered execution;
- rework, retries, escaped defects and human correction time;
- p50/p95 latency, interruption rate and time-to-accepted-change;
- context/token coverage and the proportion of runs where usage details were unavailable.

Do not publish a single cross-provider messages-per-dollar score unless the native units, workload, context and acceptance outcomes are demonstrably comparable. Prefer a range with sample count and uncertainty over a false-precision point estimate.

### 14.5 Agent implementation contract

A future implementation agent must:

1. Reuse P8 entitlement, P7/Q5 usage, P6/P13 runtime-capability, P9 dispatch and existing Hub UsageEvent/AuditEvent contracts.
2. Inspect current IDE/provider adapters and open PRs before adding integration code; do not create another provider registry, quota ledger or dashboard backend.
3. Add synthetic fixtures for documented-only, configured, runtime-observed, verified, stale, unknown and throttled states.
4. Keep private account identity, session data, raw usage exports and repository source out of this public template.
5. Implement read-only inventory and shadow measurement before any automated routing.
6. Test missing/stale quota evidence, unavailable context metrics, context mismatch, throttling, cancellation and provider errors.
7. Require explicit approval before paid API fallback, account changes, quota-sensitive concurrency changes or external side effects.

**Status:** reusable measurement guidance only. No current vendor quota, price, IDE integration, model context, account entitlement or live benchmark is verified by this document.


## 15. Operator-selected execution profile — quality-first throughput (2026-12-19)

**Decision status:** selected operating policy; runtime implementation and provider compatibility remain unverified.  
**Selected gateway:** LiteLLM, subject to H0 provider/runtime validation.  
**Additional API budget:** USD 30/month hard ceiling.  
**Primary objective:** maximize accepted engineering throughput while preserving quality.  
**Execution strategy:** quality-first; use Claude for high-value reasoning and supervision, and capable API workers for bounded work.

### 15.1 Decision and ownership boundaries

The operator selected the following profile:

- Keep Claude Code on its supported Claude subscription authentication for supervisory work: architecture, planning, difficult debugging, high-risk decisions, final integration review and escalation.
- Use separately billed API models for bounded implementation, test generation, documentation, repository analysis and independent review when the selected model passes the task's quality and capability gates.
- Use LiteLLM as the preferred self-hosted API gateway for API-metered model calls. This is a gateway selection, not evidence that LiteLLM is deployed, that a provider is compatible, or that a model has been benchmarked.
- Keep Claude subscription execution and API-metered execution as distinct billing and authentication lanes. LiteLLM must not proxy, impersonate, export, or silently replace Claude Code subscription authentication.
- Optimize accepted work per unit of elapsed time, not raw agent count or token count. A cheaper model is eligible only when its measured quality is sufficient for the task class.
- Preserve Engineering OS as task/ownership/approval authority, Agent Intelligence and Brain as role/context authority, and AI Coding Hub as routing/budget/dispatch/audit authority. Do not introduce another router, scheduler, task store, context compiler or usage ledger.

### 15.2 Initial budget and concurrency guardrails

Reuse the existing cost policy; do not create a second budget ledger.

| Guardrail | Selected initial policy |
|---|---:|
| Monthly API spend | USD 30 hard ceiling |
| Default per-task API reservation | USD 0.50 |
| Exceptional task ceiling | USD 2.00; explicit approval required |
| Automatic retries | At most 2, each a separately recorded attempt |
| Concurrent code writers | 2 initially; 3 only after Phase 13 capacity evidence and approval |
| Concurrent high-cost API workers | 1 |
| API auto-top-up | Disabled |
| Silent subscription-to-API fallback | Forbidden |
| Merge, release and deployment | Human approval |

Reserve budget before dispatch and reconcile actual provider charges after each attempt. Stop new API dispatch when the monthly ceiling is reached or usage/pricing cannot be established. Do not assume unused subscription allowance can pay API charges. The USD 30 ceiling is additional API spend, not a change to any subscription plan or entitlement.

### 15.3 Quality-first routing and throughput policy

Apply hard eligibility filters before ranking candidates: billing mode, exact model/version, task capability, context/tool support, project policy, security risk, budget, provider availability and runtime evidence.

Rank eligible candidates in this order:

1. Expected accepted-result quality and task-class evaluation evidence.
2. Safety, correctness and defect/rework history.
3. Time to accepted result, including retries and human correction.
4. Total cost per accepted result.
5. Token efficiency as a diagnostic, not the optimization target by itself.

Initial role allocation:

| Work | Preferred lane | Required gate |
|---|---|---|
| Architecture, ambiguous requirements, high-risk debugging | Claude subscription supervisor | Human approval for consequential decisions |
| Bounded coding task with clear owner files | Best quality-qualified API worker or supported coding CLI | Isolated worktree, tests and budget reservation |
| Documentation and repository summaries | Lowest-cost verified API worker | Source-grounded output and review |
| Test generation/repair | API worker | Deterministic test execution; builder cannot self-certify |
| Independent code/security review | Different provider/model/session where practical | Read-only scope; escalate high-risk findings |
| Final integration and acceptance | Claude supervisor plus deterministic verifier | Evidence-backed review; human controls merge/release/deploy |

Default to one implementation writer per task. Parallelize only independent tasks with disjoint ownership scopes. Use small read-only fan-out for independent discovery questions when it reduces critical-path time. Follow the context-efficient parallel execution plan: two concurrent writers initially; raise to three only after capacity is measured and approved. Agent teams/swarm remain opt-in and require a matched benchmark proving improved accepted throughput.

Escalate only the unresolved portion of a task. A model cannot raise its own budget, change permissions, select an unapproved provider, or authorize a higher-cost retry.

### 15.4 LiteLLM gateway boundary and rollout gate

LiteLLM is the selected gateway preference for the API lane, subject to the following validation sequence:

1. Verify the current LiteLLM release, license, deployment requirements, security advisories, provider adapters and supported model parameters from first-party documentation.
2. Define a provider-independent internal gateway interface and keep LiteLLM behind that interface so it can be replaced without changing Engineering OS or agent contracts.
3. Configure explicit provider/model allowlists, exact model IDs, API-only credentials, per-model spend/rate limits, timeouts, retries, request correlation and usage attribution.
4. Keep secrets in the runtime secret store; never place API keys in this public repository, project workspaces, task payloads, logs or fixtures.
5. Add fake-provider contract tests for routing, malformed responses, timeout, cancellation, provider errors, budget exhaustion and usage reconciliation before using live credentials.
6. Run H0-01 provider execution scenarios in a disposable environment. Do not infer CLI/API compatibility from a model listing or a successful gateway health check.
7. Enable one low-risk API worker in shadow mode, then a supervised pilot with a hard USD 30 monthly cap and the USD 0.50 default task reservation.
8. Expand provider/model allowlists only when golden-task results show acceptable quality, lower cost per accepted task, and improved or neutral time to accepted result.

The gateway is for API-metered calls. Native Claude Code subscription execution remains a separate provider adapter/runtime. Any future direct Anthropic API integration must use an explicit API billing mode and its own budget reservation.

### 15.5 Context efficiency and parallel execution

Reuse the existing context compiler, context-capsule contract, scope-safe retrieval and C14/C15 implementation plans:

- Build revision-bound task capsules containing only authorized instructions, relevant files/symbols, decisions, acceptance criteria and verification commands.
- Preserve source references, provenance, omission records and stable context digests; retrieve exact evidence on demand rather than copying entire repository history.
- Keep stable prompt prefixes where the provider/runtime supports caching; verify cache behavior per adapter and version.
- Filter repetitive CLI output while preserving exit codes, stderr, error details and a raw-output recovery path.
- Send compact worker handoffs: changed files, diff references, commands and exit codes, unresolved risks and next action. Do not forward full worker transcripts by default.
- Aggregate usage across the supervisor and every child run. Context savings count only when quality and acceptance remain comparable.

Do not add a new context database, memory store, task scheduler or token ledger. RTK, Context Mode, Caveman, Serena and Headroom remain separate opt-in experiments governed by the existing context-parallel adoption plan; do not install or combine them as part of this decision.

### 15.6 Implementation phases and dependencies

| Phase | Deliverables | Exit criteria / dependency |
|---|---|---|
| Q0 — Reconcile contracts | Audit merged routing, usage, entitlement, capacity, context and benchmark contracts; resolve policy/schema overlap | No duplicate router, ledger, context compiler or account inventory; H0 issues and Phase 11–13 owners reconciled |
| Q1 — Gateway compatibility spike | Pin LiteLLM candidate version; test one fake provider and one API provider in a disposable environment | H0-01 evidence records exact versions, billing mode, tools, structured output, cancellation, timeouts and credential isolation |
| Q2 — API budget enforcement | Reuse canonical budget/usage contracts; implement reservations, hard stop, per-task cap and actual-charge reconciliation in the Hub runtime | Offline tests prove no dispatch above budget, no silent fallback and correct handling of unknown price/usage |
| Q3 — Quality-first shadow routing | Evaluate model candidates on fixed golden tasks; record predicted route without dispatch | Quality, latency, rework and cost-per-accepted-task metrics are reproducible; model versions/prices are provenance-labelled |
| Q4 — Supervised bounded pilot | One low-risk API worker, isolated worktree, independent reviewer and deterministic verifier | API spend stays within USD 30/month; task cap/retry/concurrency controls pass; human approval remains enforced |
| Q5 — Throughput expansion | Add independent task parallelism and optional second provider/model | Two-writer operation is evidenced; three writers require Phase 13 capacity approval; accepted throughput improves without quality regression |
| Q6 — Operationalization | Usage dashboard projection, alerts, provider health, rollback and monthly model calibration | Runbooks, audit evidence, budget exhaustion and provider outage recovery are tested |

**Dependency rule:** Q1 is a disposable compatibility spike and does not authorize full Hub implementation. H0-01/H0-02 evidence, H1–H3 runtime prerequisites and the relevant Phase 11–13 contracts remain authoritative. Do not deploy a gateway on an unverified host or treat documentation as runtime evidence.

### 15.7 Evaluation and acceptance criteria

Compare candidates on the same repository snapshot, task packet, context, tool permissions and acceptance rubric. Report sample size and exact model/version. Measure:

- accepted tasks and accepted PRs per active hour;
- first-pass acceptance, escaped defects and rework;
- time to accepted result, including human correction;
- input/output/cache usage and actual billed API cost where available;
- cost per accepted task and per accepted PR;
- critical-path time and concurrency utilization;
- provider/tool failures, retries, timeouts, cancellations and policy denials.

The profile is accepted for rollout only when:

- subscription and API billing/authentication are distinct end to end;
- LiteLLM compatibility and exact provider/model IDs are runtime-tested;
- the USD 30 monthly ceiling and USD 0.50 default task reservation are enforced before dispatch;
- unknown price, billing mode, usage or entitlement fails closed;
- no API auto-top-up, silent fallback, quota pooling or identity rotation exists;
- Claude remains available for supervisory and high-value work without being forced into every routine operation;
- independent review and deterministic verification show no unacceptable quality regression;
- parallelism respects disjoint ownership, worktrees and Phase 13 capacity evidence;
- measured accepted throughput improves or remains neutral while cost per accepted task is controlled;
- merge, release, deployment and other consequential actions remain human-approved.

**Status:** selected policy and implementation plan only. No LiteLLM service, API key, provider adapter, live model call, benchmark, local configuration, subscription setting or deployment has been changed by this document.


### 15.8 Hermes Agent as the optional execution runtime

Use the already-defined Hermes integration contract in `packs/multi-agent-orchestration/hermes-runtime-integration.md`; do not create a second Hermes adapter specification or make Hermes a control plane.

- Hermes is an optional agent runtime for parent/child execution, delegated tasks, tools, sessions and runtime-local skills/memory.
- Engineering OS remains authoritative for task graph, dependencies, owner files, approvals and evidence state.
- AI Coding Hub remains authoritative for provider/model selection, API budget reservation, run records, concurrency admission, workspace assignment, cancellation and audit.
- LiteLLM is the API model gateway. Hermes connects as a named custom provider using a LiteLLM virtual key and the `/v1/chat/completions` transport. Keep the LiteLLM key in Hermes' private `~/.hermes/.env`, never in repository config or task prompts. Use a model alias explicitly allowed by that key.
- This Hermes-to-LiteLLM connection uses separately billed API credentials. It does not consume Claude Code subscription quota. Claude Code remains a separate supported subscription execution lane; do not assume its subscription credentials can be passed through Hermes or LiteLLM.
- Require a tool-calling-capable model and test tool calls, streaming, structured output, cancellation, timeout, usage reporting and child attribution against the pinned versions before coding tasks.
- Hermes built-in children inherit parent tools/credentials and the default delegation route is batch-wide. Keep delegation depth at 1, use the minimum parent toolset, and use an optional routing plugin or separate parent/profile only after review if child-specific model routes are required.
- Hub-owned task worktrees are mandatory. Hermes-local worktree isolation is supplementary only; never trust a configuration flag as proof of isolation.
- Hermes memory and self-created skills are runtime-local candidate knowledge. Global Brain / Project Brain remain canonical. Any promotion requires provenance, secret/data sanitization, evaluation, regression checks and human approval.
- Disable public messaging gateways, cron, autonomous PR/push/merge/deploy, and broad external side effects for the initial coding pilot.

The first integration slice is: Hub admits a bounded task and reserves budget → Hub provisions a task worktree → Hermes adapter starts a parent session against an allowlisted LiteLLM model alias → Hermes delegates at most two bounded children → Hub collects normalized events/artifacts → independent Hub reviewer and deterministic verifier inspect the diff → Engineering OS records evidence → human approval controls publication.

**Current evidence:** the Hermes runtime contract is already merged (PR #22); the benchmark harness includes a Hermes parent/child configuration (PR #73). The adoption roadmap still reports upstream runtime validation pending and controlled pilot/go-no-go work planned. The LiteLLM documentation now provides a direct Hermes virtual-key setup guide, but that is compatibility documentation, not evidence that this platform's adapter, worker isolation or budget enforcement has been tested. Complete H0 and the multi-agent benchmark/pilot gates before production adoption.


### 15.9 Selected Hermes + LiteLLM setup profile: hybrid deployment and web access

**Operator selections (2026-12-19):** hybrid deployment, web access, and both coding and general-agent pilots. These choices select the target architecture and pilot scope; they do not waive H0 evidence gates or authorize production exposure.

#### Deployment topology

Use a hybrid execution topology while preserving the existing platform ownership boundaries:

| Plane | Initial placement | Owner and rule |
|---|---|---|
| AI Coding Hub control plane | Self-hosted remote host | Canonical API, web UI, task admission, budgets, routing decisions, workspaces, run records, approvals, cancellation and audit |
| LiteLLM gateway | Same protected server environment, separately restartable | API model routing, virtual keys, provider credentials, secondary spend enforcement and usage logs |
| PostgreSQL / queue / artifact storage | Protected server-side services | Durable Hub and gateway state; separate service credentials and least-privilege database access |
| Hermes runtime | Disposable task-scoped runtime on a trusted local workstation or remote worker | Optional parent/child agent execution only; no control-plane authority |
| Worker execution | Hybrid: local trusted workstation for the first compatibility fixture; remote Docker/SSH workers only after H0-02 isolation evidence | Hub-owned persistent project checkout and per-task Git worktree; workers receive no Hub database or host-runtime credentials |
| Operator interface | AI Coding Hub web UI over authenticated HTTPS | Primary entry point for tasks, status, evidence, budget and approvals |

The exact remote host, OS, identity provider, storage, network and local-worker inventory remain H0-03 inputs. Do not assume that an existing host is suitable or deploy services before recording its inventory and approving the deployment ADR. Do not add local model weights or inference services; model inference remains API-backed.

#### Web access is not a shared Hermes identity

- The **Hub web UI is the primary operator interface**. It must use Hub authentication and project-scoped authorization and display task/run state from the canonical Hub APIs.
- The **Hermes Webapp is an optional direct runtime console**, not the Hub dashboard, task database or approval surface. Keep it private and admin-only during the pilot. Do not expose its port directly to the internet; use a private VPN/Tailscale path or an HTTPS reverse proxy/tunnel with an explicitly configured sign-in provider.
- Hermes Webapp sign-in controls who can open the interface; it does not create per-user Hermes identities. Users admitted to one Hermes profile share its sessions, memory, tools and terminal. Restrict the initial identity provider to the single operator. A future multi-user deployment requires separate OS users, containers, VMs or machines and a separate threat-model review.
- Keep the LiteLLM Admin UI private and administrator-only. Do not expose the LiteLLM master key to Hermes, workers, browsers or project repositories.
- Do not publish the worker manager, Docker API, database, queue or internal gateway administration endpoints.

#### Hermes-to-LiteLLM connection

Use the documented Hermes named custom provider and the LiteLLM `/v1/chat/completions` endpoint. A model alias must be explicitly available to the run's virtual key and support tool calls.

Illustrative non-secret Hermes configuration (merge with the existing profile; do not overwrite unrelated settings):

~~~yaml
providers:
  litellm:
    api: https://<private-gateway-host>/v1
    transport: chat_completions
    key_env: LITELLM_API_KEY
model:
  default: <hub-approved-model-alias>
  provider: custom:litellm
~~~

Inject `LITELLM_API_KEY` into the runtime's private `~/.hermes/.env` or the worker secret mount. Never put it in `config.yaml`, Git, task prompts, artifacts or logs. In the Hub-managed path, the Hub issues a short-lived, task/run-scoped virtual key and revokes it at run completion or cancellation. Hermes must not receive the LiteLLM master key or a broad shared operator key.

Claude Code remains on its separate supported subscription-authenticated lane. Do not copy Claude OAuth/session state into Hermes, do not route Claude subscription traffic through this API key, and do not silently fall back between subscription and API billing modes.

#### Budget enforcement and attribution

The USD 30/month ceiling is enforced first by the Hub's existing canonical budget/reservation contract and second by LiteLLM:

1. Before dispatch, Hub reserves the approved task amount against the monthly API ceiling. Available budget is calculated from reconciled spend plus active reservations; a missing or stale cost/usage state fails closed.
2. LiteLLM has PostgreSQL-backed spend tracking, a team-level USD 30 cap and a virtual-key cap matching the Hub-approved task reservation. Database-backed budget enforcement is mandatory; a DB-less LiteLLM deployment is not an acceptable pilot configuration.
3. Default reservation remains USD 0.50 per task. Exceptional tasks may reserve up to USD 2.00 only through the existing explicit approval path. No auto top-up, reservation increase, key rotation or silent fallback.
4. Hub reconciles LiteLLM request IDs, model, token usage, actual cost and Hermes run/child events into the existing UsageEvent/AuditEvent contracts. Built-in Hermes children inherit the parent key, so do not claim per-child dollar attribution unless a tested request-metadata or key-isolation mechanism proves it. Run-level attribution is the safe initial baseline.
5. On budget exhaustion, unknown price, missing usage, gateway/database failure or key-policy mismatch, stop new dispatches and preserve current artifacts. Do not retry through another billing lane.

LiteLLM's database-backed budget controls are a secondary guard, not a replacement for Hub admission. A virtual key and its model allowlist are scoped to one run; key expiry/revocation and cancellation behavior must be tested before the pilot.

#### Two distinct pilot tracks

Run the tracks against separate disposable fixtures and explicit tool profiles. They share the monthly API ceiling but must not share task permissions.

| Pilot | Allowed work | Required restrictions and evidence |
|---|---|---|
| Coding | Bounded issue-to-patch work, tests and documentation in an approved repository | Hub-created task worktree; max two delegated children; depth 1; minimum toolset; no push, PR publication, merge, release or deploy; independent read-only review and deterministic verification |
| General | Read-only research, summarization, planning and knowledge tasks that do not modify application repositories | No repository write access, no worker shell unless separately justified, allowlisted web/search tools only, source/evidence references, no external side effects |

Use separate Hub policy profiles and task-scoped runtime credentials for the two tracks. Hermes memory and generated skills remain runtime-local candidates; Brain is canonical. Promotion requires provenance, sanitization, evaluation, regression checks and human approval.

Initial concurrency is capped at two active Hub-admitted agent runs, with no more than two code-writing agents and no more than one general-agent run at a time. The general pilot may occupy one of the two active slots. Any third concurrent writer requires Phase 13 capacity evidence and explicit approval.

#### Implementation workflow

| Stage | Work | Exit gate |
|---|---|---|
| Q0 — Contract and environment reconciliation | Re-read H0-01/H0-02/H0-03, Hermes contract, Hub routing/budget/workspace contracts and PR #380; inventory the remote host and local worker; pin versions; decide private ingress, OIDC, secrets, storage, retention and recovery | Approved H0 decision record; no unknown host/security assumption is treated as verified |
| Q1 — LiteLLM staging | Deploy a pinned LiteLLM version behind the private gateway; provision PostgreSQL; configure one API provider and one tool-capable model alias; enable logs and database-backed budgets; create/revoke test virtual keys | Authentication, model allowlist, team cap, task cap, spend logs and denial-on-exhaustion tests pass |
| Q2 — Hermes compatibility spike | Run Hermes in a disposable local runtime and a remote worker fixture; connect with the named custom provider; test tool calls, streaming, structured outputs, timeout, cancellation, child behavior and usage reporting | Reproducible redacted evidence for each supported mode; no code-writing pilot until all required capabilities pass |
| Q3 — Hub adapter integration | Implement in the separate AI Coding Hub runtime repository; reuse the existing Hermes adapter contract; map Hub task/run IDs, provider alias, scoped key, worktree, events, artifacts, cancellation and recovery | Contract tests pass; Hub remains authoritative; Hermes cannot dispatch outside an admitted run |
| Q4 — Budget and security enforcement | Add Hub reservation before dispatch, LiteLLM secondary caps, key lifecycle, request correlation, worker isolation and web authentication checks | Over-budget, unknown-cost, key-expiry, cancellation, cross-workspace and unauthorized-web-access tests fail closed |
| Q5 — Supervised dual pilot | Execute coding and general tasks separately on frozen fixtures; preserve diffs, logs, test results, sources, cost and human correction records | Human-reviewed runs satisfy task acceptance and security policy; no publication side effects |
| Q6 — Benchmark and go/no-go | Reuse the merged benchmark harness; run at least five valid repetitions per selected configuration with equivalent task/context/permissions | Quality, accepted throughput, cost per accepted task, latency, rework, failure, cancellation and isolation evidence support a written go/no-go |
| Q7 — Operationalization | Add alerts, backup/restore, key rotation/revocation, service upgrades, incident and rollback runbooks; consider a third writer only after Phase 13 capacity evidence | Restore and budget-exhaustion rehearsals pass; owner approves any capacity increase |

The running Hub, gateway deployment files, credentials, worker images and application-specific code belong in the separate AI Coding Hub/runtime repository or its private infrastructure—not in this generic template repository.

#### Required verification

- LiteLLM: valid and invalid virtual keys, model allowlist, tool-call compatibility, PostgreSQL outage, monthly/team budget exhaustion, task-key cap, key expiry/revocation, usage reconciliation and no master-key exposure.
- Hermes: exact pinned version, custom-provider transport, tool calls, streaming, structured output, timeout, cancellation propagation, parent/child credential inheritance, child count/depth and runtime restart.
- Hub: reservation before dispatch, duplicate delivery/idempotency, immutable run attempts, exact provider/model resolution, usage correlation, cancellation, audit trail and approval-bound publication.
- Workers: non-root execution, task worktree/base SHA, no host Docker socket, no Hub database credentials, bounded filesystem/resources/egress, cross-task isolation and artifact preservation.
- Web: Hub OIDC/project authorization, single-owner Hermes Webapp restriction, HTTPS, WebSocket authentication, trusted proxy/host validation, no direct public service ports and private LiteLLM administration.
- Recovery: stop dispatch on gateway/database/provider failure; revoke run keys; retain worktrees/artifacts; resume only as a new immutable run attempt after reconciliation.

**Rollback:** disable the Hermes adapter route in Hub policy, stop Hermes workers, revoke all pilot virtual keys, disable the Hermes Webapp listener, and retain run records/artifacts/worktrees for inspection. Keep Claude subscription execution unaffected. Do not delete the Hub database or persistent project checkouts as part of rollback.

**Current status:** selected target architecture and implementation workflow only. No host inventory, identity provider, secret store, LiteLLM database, Hermes runtime, Hub adapter, web ingress, API credential, paid provider call, worker isolation test or benchmark has been configured or verified by this document.

Official implementation references:
- LiteLLM Hermes custom provider: https://docs.litellm.ai/docs/proxy/client_setup/hermes
- LiteLLM virtual keys and PostgreSQL: https://docs.litellm.ai/docs/proxy/virtual_keys
- LiteLLM budget enforcement: https://docs.litellm.ai/docs/proxy/users/
- Hermes Webapp authentication and remote access: https://hermesagent.com/docs/user-guide/features/webapp-auth
- Hermes Docker runtime: https://hermesagent.com/docs/user-guide/docker
