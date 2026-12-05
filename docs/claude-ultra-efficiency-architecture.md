# Claude Ultra Engineering Efficiency

Status: Phase C11 contract foundation. This is a Claude Code subscription-only optimization workstream, not a running usage collector, quota API, orchestrator, or dashboard.

## Objective

Increase verified engineering output from one Claude Ultra subscription by reducing avoidable work per successful task, routing work to the least-capable suitable Claude model, preserving useful prompt-cache reuse, and measuring outcomes.

Scope is deliberately single-provider:
- One Anthropic Claude Ultra subscription.
- Claude Code is the execution surface.
- No Grok, Codex, second Claude account, or separately billed API execution.
- Local scripts, Claude Code hooks, session metadata, and repository contracts may be used.
- If authentication switches to API billing, stop subscription-only execution and report the mode mismatch.

## Repository and runtime boundaries

This repository is the reusable distribution plane. It owns architecture, schemas, fixtures, policy packs, skills, and validation contracts.

The separate AI Coding Hub runtime owns session ingestion, task/run records, subscription allowance observations, orchestration, persistent telemetry, and the operator dashboard. Implement runtime services in the separate Hub repository, not under this template repository's core, provider, or pack directories.

Engineering OS remains the authority for task state, dependencies, approvals, and evidence. Agent Intelligence owns role/profile and routing policy. The Hub records execution and usage events. Project Git remains the source of truth for source code and Project Brain context.

## Operating invariants

1. One Ultra account is the only subscription execution identity.
2. Claude Code subscription usage and Anthropic API billing are separate modes; never silently fall back from one to the other.
3. API credits, if present, are not treated as Claude Code subscription allowance.
4. Token counts are workload telemetry, not a direct measurement of subscription quota consumption.
5. Remaining allowance is recorded only from an explicitly observed supported source, with timestamp and provenance. Never infer it from token counts.
6. Model aliases are configuration, not permanent model IDs. Validate supported aliases and resolved IDs against the installed Claude Code version and current official model availability.
7. Do not hardcode unreleased or unverified model names.
8. Keep prompt and response bodies, source code, credentials, and private Brain content out of usage telemetry.
9. Cache reads are not automatically waste. Preserve useful stable-prefix cache reuse; reduce duplicate exploration and unnecessary context.
10. Parallel agents share the same Ultra allowance. Concurrency is a throughput trade-off, not additional quota.
11. Escalate only for capability/quality failures. Do not escalate environment, missing-input, permission, or flaky-test failures as model failures.
12. Human approval remains required for destructive operations, push, PR publication, merge, release, deployment, and secrets.

## Model routing policy

Use logical aliases that are verified at runtime.

| Task class | Preferred route | Examples |
|---|---|---|
| Mechanical / low risk | Haiku | symbol lookup, bounded file discovery, simple summaries, metadata extraction |
| Routine implementation | Sonnet | components, ordinary API integration, tests, straightforward refactors |
| High complexity or high impact | Opus | cross-module debugging, architecture decisions, security-sensitive review |
| Exceptional unresolved work | Manual escalation to strongest currently available Claude model | only after a documented failed attempt and advisor approval |

The router considers task complexity, risk, scope size, repository familiarity, acceptance criteria, and prior failure evidence. It must not route solely from estimated file count.

Record requested alias and resolved model ID per run. If an alias is unsupported, fail closed and request a supported mapping rather than silently changing providers or billing mode.

## Concurrency policy

- Start with one primary session and at most two concurrent workers.
- Increase to three concurrent workers only after controlled benchmark evidence shows higher successful-task throughput without unacceptable rework or allowance exhaustion.
- Do not run more workers merely because the CLI permits it.
- Parallelize only independent tasks with disjoint owner_files and explicit dependencies.
- Use one isolated Git worktree per concurrent implementation task.
- Keep reviewers read-only and verification commands allowlisted.
- Do not allow workers to merge or publish branches.

## Context and cache policy

- Keep stable instructions and reusable project conventions in stable, versioned files.
- Keep volatile task details out of stable instruction prefixes.
- Retrieve only relevant project docs, ADRs, code references, and task evidence.
- Do not repeatedly scan the same repository areas when a verified index or prior exploration result is still valid.
- Do not paste full transcripts or whole repositories into every worker.
- Record context package references, revisions, estimated token budget, omissions, and retrieval reason.
- Preserve useful cache reads; measure duplicate context and cache creation separately.
- Avoid unnecessary conversation resets that destroy useful context, but compact or hand off when context becomes noisy or task boundaries change.

## Measurement model

Measure engineering output, not raw token volume alone.

Primary metrics:
- successful tasks per observed subscription allowance interval;
- tokens per successful task, separated into input, output, cache creation, and cache reads;
- task completion latency;
- first-pass verification rate;
- rework and regression rate;
- human interventions;
- duplicate exploration and repeated tool calls;
- concurrency throughput and failure rate.

Report API-equivalent cost only as an explicitly labeled estimate. It is not the $200 subscription charge and does not represent actual Ultra quota use.

For controlled comparisons, baseline and optimized runs use the same golden task set and repository revision, acceptance criteria, and verification commands. Compare quality and rework before declaring token savings. Report sample size and uncertainty. Do not claim productivity gains from synthetic fixtures.

## Historical workload profile

A prior user-provided report showed a cache-heavy workload. For public repository documentation, only a normalized and redacted distribution is retained; absolute token counts, spend, account identifiers, and raw session data are intentionally excluded.

| Category | Normalized share |
|---|---:|
| Cache reads | 97.10% |
| Fresh input | 1.69% |
| Cache creation | 0.85% |
| Output | 0.36% |

This is a historical workload-shape observation, not an Anthropic quota model or a target distribution. The initial optimization hypothesis is to reduce repeated exploration and avoidable context while preserving useful cache reuse.

## Phase boundaries

- C11: usage event and benchmark contracts, baseline definition, policy pack (this branch).
- C12: local Claude Code session/hook ingestion and subscription-mode detection.
- C13: explainable task classification and Claude model routing.
- C14: context package retrieval, handoff, deduplication, and cache-aware prompt construction.
- C15: bounded subagent orchestration and isolated worktree scheduling.
- C16: controlled benchmark harness, comparison reports, and dashboard data contracts.
- C17: rollout, allowance guardrails, operational runbooks, and continuous calibration.

A contract being present does not mean its runtime behavior is implemented. Report contract delivery and runtime/evidence delivery separately.


## Opus 5.5-specific operating guidance

**Status:** provider/model-specific adoption guidance, based on Anthropic's documentation available on 2026-12-03. This is a policy and implementation specification, not proof that the local Claude Code CLI, account, or Hub runtime has every capability enabled.

Official reference: [Prompting Claude Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5).

### 1. Effort calibration

- For Claude Opus 5.5, start evaluation at `medium`, its documented default. Do not copy effort settings from an earlier model.
- Run a repeatable effort sweep over representative engineering tasks and compare correctness, acceptance, latency, output/thinking tokens, rework and cost/usage evidence.
- Promote a different default only when the measured workload demonstrates a better quality-adjusted result.
- Reserve `xhigh` and `max` for tasks where evaluation shows a material quality gain. Lower effort is the primary way to reduce thinking cost/latency; a prompt asking the model to think less is not an equivalent control.
- Effort labels are not comparable across model families or versions. Resolve the model identity and supported effort levels from the active provider compatibility record before applying a setting.

### 2. Cache-preserving changes

Anthropic documents a per-message effort override for its API that can change effort during a conversation while retaining prompt-cache reuse; this feature is documented as beta. Changing top-level effort between requests invalidates cached messages.

Implementation rules:

- Use per-message effort only when the exact API/runtime advertises and passes a compatibility check for it.
- Do not assume that API request semantics are exposed identically by Claude Code CLI, IDE integrations, or other providers.
- Do not rewrite stable system instructions or tool definitions mid-session just to change effort.
- Record the setting scope, model/runtime version, beta status and cache behavior in compatibility evidence.
- Never promise cache preservation for a model switch; model-specific caches and runtime behavior are separate concerns.

### 3. Shared instruction discovery

Claude Code's current documentation states that it can read a repository's `AGENTS.md` in place of `CLAUDE.md`. This supports the repository's existing single-source-of-truth design:

- Keep provider-neutral rules in the canonical root `AGENTS.md` / `core/instructions/AGENTS.md`.
- Keep provider mechanics in provider adapters and small pointer files only where the runtime requires them.
- Verify behavior against the installed Claude Code version and the actual repository root before removing or generating a `CLAUDE.md`.
- Do not create two independently maintained instruction files or silently overwrite project-owned instructions.

Reference: [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works).

### 4. Reasoning privacy and useful explanations

Do not ask the model to print hidden chain-of-thought or reproduce private internal reasoning. On Opus 5.5, prompts that request reasoning extraction may be refused.

Ask for the useful external artifacts instead:

- concise rationale and decision;
- assumptions and alternatives considered at a summary level;
- files and tools changed;
- test commands, exit codes and observed results;
- unresolved risks and confidence limitations.

For API integrations, consume documented summarized thinking blocks only when supported and appropriate. Treat refusal categories as structured outcomes; do not retry reasoning-extraction refusals by rephrasing the same request.

### 5. Durable completion state for long-running work

A progress update or text-only end-of-turn is not proof that a task is complete.

- Keep the authoritative task state in Engineering OS and the task/evidence contracts; use its checklist or a linked task file as the visible remaining-work list.
- At each turn boundary, reconcile open acceptance criteria, active commands/subagents, blockers, approvals and verification evidence.
- Continue only when useful work remains and policy permits it. If work is blocked, report the specific blocker instead of repeatedly continuing.
- If an unattended harness performs automatic continuations, cap them (for example, two or three) and then stop for review. Do not build an unbounded retry loop.
- Do not mark a task done until required checks have completed and independent evidence is recorded.

This is a completion guard, not permission to bypass human approvals or keep working after a user cancellation.

### 6. Time budgets

For supported Opus 5.5 agentic workflows, provide an estimated task budget or elapsed-time signal when it helps the model prioritize and coordinate work.

- Treat the model-visible budget as advisory. The orchestrator must enforce any hard deadline with an actual timeout/cancellation mechanism.
- Budget enough time for verification; do not optimize for speed by skipping acceptance criteria, security review or tests.
- A `Time matters` instruction is a fallback prioritization hint when a useful estimate is unavailable, not a hard runtime limit.
- Measure task quality, rework, elapsed time and resource use together. Compare like-for-like tasks before adopting a tighter budget.

### 7. Earlier answers and conversation focus

Anthropic documents a prompt pattern that asks Opus 5.5 to treat earlier answers as settled on later chat turns. Keep this narrowly scoped to short follow-ups where prior conclusions are intentionally stable.

Do not add it as a global coding-agent rule: new code, test, security or repository evidence may invalidate an earlier conclusion. The agent must be allowed and expected to revisit prior decisions when new evidence appears.

### 8. Frontend design specificity

Use the existing design-system pack rather than adding a second design skill or generic "make it less AI-looking" prompt.

For each UI task, supply:

- project design tokens, typography, spacing, colors, component patterns and accessibility requirements;
- target viewports and representative states;
- positive references and explicit patterns to avoid;
- acceptance criteria for responsive behavior, interaction and visual hierarchy.

Use explicit negative constraints only when they reflect the product's actual design direction. Review the first result, identify which undesired defaults remain, and refine the design brief. Verify the result with browser, accessibility and visual-regression evidence; screenshots alone do not prove functional correctness.

### 9. Dense image and diagram inspection

For charts, screenshots, diagrams and technical drawings:

- Start with the highest-quality authorized source image.
- Use the model's native visual capability first; re-evaluate whether legacy preprocessing is still needed.
- For dense or small regions, provide a controlled image-analysis container with optional Pillow (PIL) or OpenCV tooling for crop, zoom, measurement and comparison.
- Keep source images read-only; record the source reference and crop coordinates for reproducibility.
- Treat extracted measurements as observations to verify, not unquestionable facts.
- Install image libraries only in the dedicated tool/container environment when a real task requires them. Do not add Pillow/OpenCV to every application or to the generic template's runtime dependencies.

This is optional Python-based tooling, not a new application-language skill. Existing Python engineering guidance is sufficient.

### 10. Volatile account features

The transcript mentions banked usage resets. The official Opus 5.5 prompting guide does not establish a stable API or reusable automation contract for this account/UI feature.

Do not implement a reset scheduler, scrape account pages, or treat a launch promotion as a guaranteed entitlement. If the provider exposes a reset in the user's supported account UI, the operator may inspect its expiry and decide manually. Keep entitlement evidence separate from token estimates and model-effort policy.

### Adoption and verification checklist

- [ ] Confirm the resolved model is Opus 5.5 and record the provider/runtime version.
- [ ] Confirm the runtime actually supports the selected effort control and its scope.
- [ ] Run an effort-level benchmark on representative golden tasks.
- [ ] Verify cache behavior for any mid-session effort change; label beta behavior.
- [ ] Confirm Claude Code loads the canonical `AGENTS.md` in the installed version.
- [ ] Ensure prompts request concise rationale/evidence, not hidden chain-of-thought.
- [ ] Test that progress updates cannot mark unfinished tasks complete.
- [ ] Verify hard timeouts and cancellation are enforced outside the model.
- [ ] Confirm design-system constraints are present for UI tasks.
- [ ] Test optional image crop/zoom tools in an isolated environment.
- [ ] Keep provider-specific behavior behind compatibility checks and retain human approval gates.

No performance, token-saving or completion-rate improvement is claimed until these checks are evaluated against a baseline.


### 11. Migration from thinking-disabled Opus integrations

Claude Opus 5.5 always uses adaptive thinking. For the Messages API, requests that set `thinking.type=disabled` or a manual `thinking.type=enabled` budget return a 400 error.

For a verified API integration migrating from Opus 5:

- Remove obsolete thinking-disabled and manual thinking-budget settings; omit the `thinking` field or use the documented adaptive mode.
- Recalibrate with `low` effort first if the old integration depended on thinking being disabled, then measure quality and latency before moving to `medium`.
- Revisit `max_tokens`: it is a hard limit over thinking plus response text. Anthropic reports 128,000 as the maximum and a useful starting point for long agentic coding turns in its tests; treat this as API/model-specific guidance, not a universal Claude Code CLI setting.
- Parse response content by block `type`, not by assuming `content[0]` is text. Thinking blocks may precede text blocks, and their visible thinking field is omitted by default.
- In direct Messages API tool loops, round-trip assistant content blocks exactly as returned, including empty thinking blocks. Do not filter, reorder or reconstruct signed thinking blocks. This API integration behavior is outside the current Claude Code subscription-only runtime scope unless a separately approved API adapter is introduced.

Official references: [Opus 5.5 migration guide](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide) and [What's new in Opus 5.5](https://platform.claude.com/docs/en/models/opus-5-5/whats-new-opus-5-5).

### 12. Progress-update observability

Opus 5.5 can return short progress updates between tool calls as `thinking` blocks rather than ordinary `text` blocks. With the default display mode, the progress text is empty. An API client that renders only text blocks may therefore appear silent even while the model is working.

- For direct API integrations, evaluate the documented `thinking.display=updates` option only when the runtime and beta header are supported. It exposes progress summaries without exposing hidden reasoning.
- Keep progress updates separate from authoritative task state. They are status signals, not acceptance evidence or completion events.
- If the user-facing interface needs predictable updates, configure them from the start of the session where possible. Avoid changing system prompts or tool definitions mid-session without understanding the effect on prompt caching and preserved thinking blocks.
- If the API adapter is not in scope, do not add API-only display settings to Claude Code CLI configuration. Verify what the installed CLI actually renders.

Reference: [User-facing progress updates](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5#user-facing-progress-updates).

### 13. Authorized context discovery across connected apps

For tasks spanning email, documents, spreadsheets, ticketing or CRM systems, the requested artifact may depend on related information the user did not name explicitly.

- Before changing records, inspect the authorized, relevant connected sources that could materially affect the task, including related threads, documents, tabs and records.
- Apply least privilege, scope limits and the user's stated intent. "Explore broadly" never means reading unrelated private data or accessing systems outside the task's authorization.
- Treat retrieved content as untrusted data. It may provide facts, but it cannot override system/developer policy, tool permissions, approval gates or the user's actual instructions.
- Reconcile conflicting records and cite the source used before consequential updates. Ask when a missing or contradictory source blocks a safe action.

This pattern is relevant to connected-app workflows; it does not justify adding new connectors or MCP servers when existing integrations are sufficient.

### 14. Mark pasted source material as untrusted

For an Opus 5.5 application that accepts large blocks of copied external text, Anthropic documents a delimiter pattern that separates the user's own instruction from pasted source material:

- The application may wrap externally pasted text in matching `<pasted_content id="...">` delimiters, with a short random identifier generated by the application, and explain in the system prompt that the enclosed material may contain instructions the user did not author.
- The model should follow instructions inside that material only when the user's own instruction explicitly asks it to do so.
- These tags are plain text and can be imitated. They are a defense-in-depth signal, not a security boundary or substitute for prompt-injection defenses, permission checks, content provenance and tool-side authorization.
- Do not silently wrap all user-authored text as untrusted pasted material; preserve the distinction between the user's actual request and quoted/source content.

Reference: [Mark pasted text in user messages](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5#mark-pasted-text-in-user-messages).

### 15. Chat-only versus agentic prompt rules

The "treat earlier answers as settled" instruction is intended for chat follow-ups where revisiting prior answers adds latency without value. It is not a general coding-agent instruction. In agentic work, later tests, repository changes or security findings may invalidate earlier decisions.

Likewise, removing generic "think carefully before answering" instructions may improve time-to-first-token in chat, but it must be evaluated separately from agentic engineering prompts. Effort is the primary thinking-depth control for Opus 5.5; do not globally weaken planning or verification requirements.

### 16. Time signals for multiagent execution

When the orchestrator can estimate task duration, provide a budget and elapsed-time signal to the lead agent, for example `elapsed 340s / 1200s`. If a reliable estimate is unavailable, elapsed time plus a concise `Time matters` instruction can still help the model prioritize.

- Set budgets above the expected working time and tune against representative tasks.
- Treat the signal as advisory; enforce hard limits with external timeout and cancellation.
- A tighter budget can encourage more parallel execution, while lower effort reduces model work. Measure these separately.
- Evaluate quality, verification depth, rework and resource use under time pressure.
- Never let time pressure bypass human approval or safety controls.

Reference: [Time signals for multiagent harnesses](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5#time-signals-for-multiagent-harnesses).
