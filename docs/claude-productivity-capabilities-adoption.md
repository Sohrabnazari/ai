# Claude productivity capabilities: engineering adoption and support matrix

**Status:** source-derived capability assessment and future-agent implementation specification  
**Snapshot:** 2026-12-19  
**Source:** user-supplied walkthrough describing eight recent Claude product updates.  
**Evidence rule:** the walkthrough is a discovery source, not authoritative product documentation. Feature names, rollout, plan eligibility, language counts, platform behavior and connector availability must be checked against current official Anthropic documentation and the signed-in product before implementation. This document does not claim that any feature is enabled on an account.

## 1. Purpose

Assess the eight capabilities in the supplied walkthrough and map their useful engineering patterns into the existing AI-native Brain / Engineering OS / AI Coding Hub architecture.

The objective is not to clone Claude's consumer UI or add a Claude-only parallel orchestrator. It is to identify reusable capabilities, define provider-neutral contracts, preserve provider-specific adapters, and give future implementation agents a safe, testable sequence.

This is an additive companion to:
- `docs/claude-app-workspace-meetings-adoption.md` and PR #367 (Claude app/project packaging and meeting workflows).
- `docs/claude-code-2.1.321-release-adoption.md` (Claude Code release and runtime capability evidence).
- `docs/provider-compatibility.md` (provider-native instruction/configuration behavior).
- `docs/application-technology-support-matrix.md` and PR #348 (programming-language/framework support).
- `docs/skill-authoring-quality-and-portability-standard.md` and PR #376 (skill authoring and triggers).
- `docs/claude-code-memory-and-second-brain-integration.md` (memory ownership).
- `docs/agent-orchestration.md`, Engineering OS contracts and AI Coding Hub (tasks, threads, runs, approvals, routing and evidence).

Do not create a second skill registry, task store, project manager, memory store, scheduler, connector registry, model router or orchestration runtime.

## 2. Evidence and maturity labels

Use these labels independently; a product feature being available does not mean the Brain integration is implemented.

| Label | Meaning |
|---|---|
| Video-reported | Described in the supplied walkthrough; not independently verified |
| Officially documented | Confirmed by a current official provider document or release note, with URL and review date |
| Account-verified | Confirmed in the intended signed-in account, on the relevant device and plan |
| Contract-defined | A provider-neutral interface or policy exists in this repository |
| Implemented | Runtime/configuration code exists in the owning component |
| Tested | Automated tests or reproducible conformance checks pass |
| Operationally verified | A real, authorized workflow was exercised and evidence recorded |
| Deferred / rejected | Not adopted, with reason and revisit condition |

A plan name, marketing announcement, feature preview or screenshot is not account-entitlement evidence. Do not infer access, usage limits, model availability, languages, connectors or concurrency from a plan label.

## 3. Eight-capability assessment

| # | Capability in walkthrough | Reported behavior | Reusable engineering value | Existing owner / disposition |
|---:|---|---|---|---|
| 1 | Quick Write / dictate anywhere | Desktop-wide dictation, transcription cleanup and selected-text rewriting; video claims 60 languages | Optional voice-to-text input adapter for task capture, issue drafting, code review notes and documentation; language-aware text normalization | Provider/device feature. Do not build a competing transcription engine until the exact language/device matrix and quality are verified. Reuse prompt-contract and task-intake contracts. |
| 2 | Claude profiles | Public profile page and unique handle | Public identity and shareable artifact attribution; potentially useful for discoverability, not core software delivery | Optional provider identity surface. No Brain runtime dependency. Do not reserve handles or create accounts automatically. |
| 3 | Claude Explorer | Browse and copy public/company-shared artifacts | Reviewed examples and reusable artifact discovery; could inform a curated internal pattern catalog | Treat external artifacts as untrusted input. Reuse research ingestion, provenance, review and skill promotion. No automatic execution or installation. |
| 4 | Claude widgets | Generate mobile home-screen widgets | Small read-only operational surfaces: next task, review queue, build status, release countdown or approval request | Future UI adapter over existing read models/APIs. No new task database or scheduler. Verify platform, data refresh, widget limits and mobile support first. |
| 5 | Quality-of-life updates | In-flight messages, visible memory/instructions, broadcast mode, multiple Google accounts, Claude-account plugin sign-in | Better session interaction, operator privacy, multi-account source selection and reduced setup friction | Most capabilities belong to native clients/connectors. Reuse account entitlement, connector permissions, session events and privacy controls. Never treat broadcast mode as a substitute for secret redaction. |
| 6 | Claude Voice | Spoken conversation while work continues | Voice interface for task intake, progress queries, clarification and accessible review | Optional interaction adapter. Keep durable task/run state in Engineering OS and Hub; voice session is not the task record. |
| 7 | Claude Duet | Proactive agent with cloud computer, morning brief, shared tasks and connected apps | Proactive briefings, reminders, task suggestions and asynchronous execution | Reuse existing routines, Engineering OS, Hub runs, notifications, connector scopes and cloud worker architecture. Do not add a second proactive agent or shared task system. |
| 8 | Revamped Claude Projects | Project-level manager splits requests into parallel cloud threads; threads continue asynchronously | Project-scoped context and parallel research/implementation work | Reuse existing project/workspace, thread/run, task dependency, isolation, artifact and approval contracts. Project context must remain tenant/project scoped. |

### 3.1 Quick Write and speech input

The walkthrough reports:
- Dictation works in text fields outside the Claude application.
- Dictated speech is normalized and supports corrections made while speaking.
- Selected text can be rewritten with a short instruction.
- The presenter claims support for 60 spoken languages and compares it with a third-party tool claiming 100+.

All these details remain **video-reported** until checked against current official product documentation and a live supported desktop build. In particular, do not encode the number 60 as a permanent product constant.

If adopted later, define a provider-neutral speech-input capability with:
- input modality and operating-system/app scope;
- supported language and locale identifiers (BCP 47 where applicable);
- language detection behavior and explicit language override;
- transcription, punctuation, formatting and text-rewrite as separate operations;
- streaming/final transcript distinction;
- confidence/uncertainty and correction support where exposed;
- data retention, local/cloud processing, telemetry and consent behavior;
- keyboard shortcut and accessibility behavior;
- version, account entitlement and source evidence.

**Language support requirements**
1. Maintain a distinct spoken-language/locale matrix. Do not merge it with `registry/language-support-matrix.json`, which tracks programming-language and framework engineering capability.
2. Record language, locale, feature (dictation / voice conversation / transcription / rewrite), platform, minimum client version, account eligibility, evidence URL, review date and confidence.
3. Distinguish "listed as supported" from "tested by us". Measure word error rate (WER) only with a documented, consented test corpus; measure named-entity/code-token preservation separately.
4. Test Persian (fa), German (de-DE), English (en), and any additional languages only when there is a concrete user/project requirement. Do not claim parity across languages from a total language count.
5. For code, preserve identifiers, file paths, shell commands, package names, API symbols and numeric values. Never silently rewrite code tokens or commands.
6. If the language or locale is unsupported/unknown, fall back to ordinary text input and disclose the limitation; do not silently switch locale.
7. Do not upload sensitive meeting, customer, banking or source-code speech to an external transcription service without an approved data-processing and retention policy.

### 3.2 Profiles and Explorer: artifact provenance

Profiles and shared artifact discovery are not engineering source-of-truth systems.

Any artifact brought into Brain must pass a controlled intake:
1. Record source URL/author/provider, retrieval time, license/usage terms if known, artifact version and integrity hash.
2. Quarantine imported instructions, scripts, MCP definitions, skills and code as untrusted.
3. Scan for credential requests, exfiltration, destructive commands, prompt injection, hidden network calls and overbroad permissions.
4. Extract reusable ideas into a reviewed proposal; do not execute or install imported content automatically.
5. Promote only after owner review, tests and a normal pull request.
6. Keep the original source and attribution linked to the derived material.

Do not expose private Brain notes, project code, credentials or runtime metadata in public profiles or shared artifacts.

### 3.3 Mobile widgets as a read-only projection

A future widget should be a thin client of existing read models, not a new workflow engine.

Potential widgets:
- Next assigned task and next due milestone.
- PR review requests and failed required checks.
- Current run state, last verified evidence and safe pause/resume action.
- Pending human approvals.
- Daily engineering brief with source links.

Requirements:
- Default to read-only. Any action deep-links to the owning application and requires its normal authorization.
- Show data freshness and last successful refresh; clearly distinguish stale, unavailable and empty.
- Apply user/project authorization server-side; never embed access tokens or secrets in widget payloads.
- Minimize displayed data on lock screens and shared devices.
- Support revocation, offline behavior, retries, rate limits and provider-specific widget constraints.
- Do not let a widget approve, merge, deploy, delete or change permissions.

### 3.4 Session interaction, memory visibility and broadcast privacy

In-flight user messages are a client interaction feature. The Hub should model them as session events with explicit delivery/queue semantics; they must not silently cancel or reorder active work. A task-changing message should become a recorded instruction/change request, not an ephemeral side-channel.

Visible memory and instruction files improve inspectability, but:
- canonical memory remains in Brain and project-owned knowledge stores;
- provider memory is a scoped cache/projection, not a second authority;
- memory writes require provenance, scope, retention and review policy;
- project/client context must never bleed across project boundaries.

Broadcast/privacy mode is a presentation safeguard only. The engineering system must independently:
- redact secrets, access tokens, account identifiers and private URLs from logs, screenshots, traces and artifacts;
- classify data before sharing;
- default to least disclosure;
- support a pre-share review and emergency stop;
- test that masking works on all supported UI surfaces.

Multiple Gmail/Calendar/Drive accounts require explicit account aliases and per-account OAuth scopes. A connected account must not implicitly authorize another account. Preserve account selection in provenance and audit events. Do not copy provider credentials into the repository or shared task context.

Claude-account sign-in for plugins is optional provider onboarding. It does not replace the repository's plugin/connector registry, OAuth consent, least-privilege scopes, secret handling, account entitlement checks or audit records. A plugin must still declare its data access and side effects.

### 3.5 Voice as an interaction adapter

Voice should be treated as an alternative interface to the same task/run APIs:
- voice input creates a draft request;
- the agent summarizes the interpreted intent and asks for confirmation when ambiguity affects scope or side effects;
- accepted instructions are persisted as normal task/session events;
- voice output summarizes verified progress and links to artifacts/evidence;
- interruptions and reconnects must not duplicate task submission;
- consequential actions require the same approval path as text interactions.

Do not build a second voice agent with independent memory, task state or permissions.

### 3.6 Proactive agents and cloud execution

The Duet concept maps to existing routines and asynchronous orchestration. A morning brief should be a read-only synthesis of authorized sources and must cite each item. It may propose priorities but cannot silently reprioritize tasks or claim ownership.

Proactive execution requirements:
- opt-in per routine, source and project;
- explicit time zone and quiet hours;
- bounded schedules, rate limits, budgets and concurrency;
- deduplication/idempotency for repeated triggers;
- stale-data detection and source attribution;
- task/run ownership, cancellation and pause/resume;
- least-privilege connector scopes and isolated cloud workspaces;
- approvals for external messages, writes, merges, deployments, purchases, permission changes and destructive actions;
- auditable events and a visible kill switch.

Cloud execution must use the existing Hub/worker isolation boundary. A vendor-managed cloud computer is not automatically equivalent to the Brain's approved sandbox or security model.

### 3.7 Projects and parallel threads

Treat a provider Project as a possible workspace adapter, not the canonical project database.

Required mapping:
- Project -> existing project identity and access policy.
- Thread -> conversation/session identity, scoped to project.
- Parallel thread -> child run/task with explicit dependency and file ownership.
- Artifact -> versioned output with provenance and verification status.
- Shared instructions -> compiled context from canonical Brain/project instructions.
- Cloud workspace -> isolated worker workspace with explicit data residency and retention policy.

Before use, verify:
- whether local skills and instructions are actually available to cloud threads;
- whether files are copied, synced or referenced;
- whether project sharing grants access to source files or only artifacts;
- region, retention, training, deletion and connector processing terms;
- limits on concurrent threads, context, usage and background execution;
- behavior when the initiating user loses entitlement or revokes a connector.

Never assume local `AGENTS.md`, `CLAUDE.md`, skills, hooks, MCP configuration, local environment variables or private Brain files automatically exist in a cloud Project. Build an explicit, allowlisted context bundle with a manifest and provenance if cloud execution is approved.

## 4. Spoken languages versus programming languages

These are separate registries and evaluation tracks.

| Capability family | Examples | Canonical record | What a support claim means |
|---|---|---|---|
| Programming language / framework | TypeScript, Python, Java, C#, PHP, Go, Swift, Dart | `registry/language-support-matrix.json` and `docs/application-technology-support-matrix.md` | Reusable engineering guidance, skill, starter, reference verification or target verification |
| Natural language / locale | English, Persian, German, French | Future speech/locale capability matrix, only if a real adapter is adopted | Provider says a feature accepts that language/locale; this does not prove equal quality |
| Voice interaction | Speech input/output and conversational voice | Provider capability catalog + live account evidence | Input/output modality and platform support, separate from programming language support |
| Text normalization | Dictation cleanup, rewrite, translation, punctuation | Explicit transformation capability + evaluations | The transformation is available and passes task-specific fidelity tests |

Do not add a new programming-language skill because a dictation feature supports another spoken language. Do not mark a language as target-verified because a provider model can discuss it.

## 5. Existing skills and capability composition

No new mandatory skill is justified by this walkthrough. Prefer composing existing capabilities:

| Need | Existing capability to reuse | Extension only if evidence shows a gap |
|---|---|---|
| Capture a request by speech/text | `prompt-contract`, task intake and session contracts | Speech-input adapter and locale conformance tests |
| Turn external examples into reusable knowledge | Research ingestion, reviewed knowledge harvesting, `capability-builder` | Artifact provenance/quarantine checklist |
| Build and verify a widget or mobile UI | `mobile-engineering`, `react-frontend-engineering`, design-system and frontend workflow | Widget-specific platform adapter/evals |
| Orchestrate proactive work | Routines, Engineering OS, AI Coding Hub | Trigger adapter; never a new scheduler |
| Execute parallel Project threads | `agent-software-factory`, `review-loop`, worktree/worker contracts | Provider Project adapter and context-bundle compiler |
| Protect external integrations | MCP/connector registry, account entitlement and secret policy | Per-account consent and connector conformance tests |
| Maintain Claude-specific usage/config | `claude-ultra-efficiency`, `subscription-orchestration` | Versioned feature capability catalog only when native behavior needs tracking |

Skills must remain provider-neutral where possible. A Claude-specific skill may document Claude UI steps, but shared task, memory, approval, privacy and verification semantics belong in core contracts.

## 6. Target architecture and ownership

| Concern | Canonical owner | Provider adapter responsibility |
|---|---|---|
| Global and project knowledge | Brain / Project Brain | Compile an allowlisted context projection |
| Skills and reusable workflows | `skills/`, packs and registry | Map to provider's supported skill format and version |
| Task lifecycle, dependencies, approvals and evidence | Engineering OS | No independent state machine |
| Sessions, threads, run attempts, routing, usage and cancellation | AI Coding Hub | Translate provider thread/session APIs and report capability evidence |
| Isolated execution and cloud workspace | Worker runtime / Workspace Manager | Provider-specific workspace adapter; preserve isolation guarantees |
| Account identity, plan, entitlement and connector scopes | Account/entitlement and plugin owners | Report fresh capability evidence; never infer from plan labels |
| Speech, mobile widgets and native UI | Optional interaction adapters | Native feature detection, consent, version and platform compatibility |
| Artifact provenance and promotion | Research ingestion / Agent Intelligence | Import as untrusted, preserve source and require review |
| Verification and evaluation | Evaluation harness / independent reviewers | Provider-specific test fixtures and evidence |

The provider-neutral workflow must remain usable with Codex, Gemini, Cursor, Grok and future providers even when Claude-only UI features are unavailable.

## 7. Implementation phases for future agents

### P0 — Evidence and inventory
- Recheck current official Anthropic release notes, help pages, product documentation and client release versions.
- Record each feature's exact name, rollout state, platform, plan/organization eligibility, supported locale list, data processing and limitations.
- Mark unsupported-to-verify claims as unknown; do not infer them from this transcript.
- Inspect existing PR #367 and #348 before changing shared crosswalks or language registries.

**Exit:** evidence-backed capability table with URLs, timestamps, confidence and unknowns.

### P1 — Capability contracts
- Add provider-neutral contracts only for demonstrated reusable needs: speech input, project/thread mapping, artifact provenance and read-only operational surfaces.
- Reuse existing task, run, connector, account and memory schemas.
- Keep provider-specific feature flags and version evidence in adapter metadata.
- Add no runtime dependencies or new orchestrator.

**Exit:** schemas and compatibility tests validate capability claims without granting permissions.

### P2 — Small, opt-in proof of concept
Select one low-risk pilot after P0/P1:
- speech-to-draft intake with human confirmation; or
- a read-only mobile status widget backed by an existing read model; or
- a read-only daily brief from authorized sources.

Do not pilot autonomous email sending, project-wide cloud file synchronization, merge/deploy, or broad connector scopes.

**Exit:** end-to-end demo with synthetic/non-sensitive data, consent, audit, failure handling and rollback.

### P3 — Provider Project/thread adapter
- Map Project/thread IDs to existing project/session/run contracts.
- Export only allowlisted context bundles with manifests and hashes.
- Test project isolation, file visibility, revocation, retries, cancellation and partial failures.
- Compare local and cloud behavior; do not claim parity until verified.

**Exit:** conformance suite passes against a test tenant and no cross-project leakage is observed.

### P4 — Proactive routines
- Integrate with existing routines and Hub scheduling.
- Add idempotency, budgets, quiet hours, pause/resume and a kill switch.
- Require approvals for consequential side effects.
- Run in a restricted pilot with synthetic or explicitly approved data.

**Exit:** replayable run evidence, bounded costs and tested cancellation/recovery.

### P5 — Operational adoption
- Compare task completion time, human correction rate, language-specific transcription fidelity, escaped defects, cost, user effort and reliability against the existing workflow.
- Promote only capabilities that show measurable benefit.
- Keep unsupported platforms/languages visibly unsupported.

**Exit:** owner-approved adoption decision with measured results and rollback plan.

## 8. Security, privacy and failure handling

- Never commit API keys, OAuth tokens, cookies, account identifiers, private provider state, transcripts containing sensitive data, or real usage snapshots.
- Do not read local credential stores to discover provider accounts.
- Use explicit per-project and per-account connector scopes.
- Treat external artifacts, voice transcripts, web pages and imported skills as untrusted input.
- Redact before logs, screenshots, traces, prompts, exports and benchmark fixtures.
- Do not let provider UI settings override Brain/Hub permission policy.
- If a connector is revoked, stop new work using it and surface affected runs.
- If a cloud thread loses context or fails setup, mark the run partially configured; never report success without health checks.
- On duplicate triggers, enforce idempotency and show the canonical run.
- On stale entitlement or locale evidence, pause and request refresh rather than guessing.
- Provide deletion/export handling according to source-provider policy and the owning data-retention contract.

## 9. Metrics and evaluation

Measure only where a pilot exists; do not invent baselines.

| Area | Measures |
|---|---|
| Speech input | WER, named-entity/identifier preservation, correction rate, latency, language/locale coverage |
| Voice interaction | Task-intent accuracy, confirmation rate, duplicate submission rate, interruption/recovery behavior |
| Widgets | Data freshness, render reliability, stale-state disclosure, privacy leakage, action/deep-link correctness |
| Proactive routines | Useful suggestion rate, false-positive rate, duplicate run rate, missed trigger rate, human override rate |
| Parallel Projects | Completion time, dependency correctness, context isolation, conflict rate, artifact traceability |
| Artifact discovery | Source provenance completeness, unsafe artifact rejection rate, promotion/review rate |
| Overall engineering | Accepted-task throughput, escaped defects, rework, human effort, cost per accepted change, policy violations |

Use deterministic assertions for permissions, isolation, schemas, idempotency and build/test results. LLM judges may provide advisory quality scores but cannot authorize side effects or override deterministic failures.

## 10. Acceptance criteria

- [ ] Every one of the eight features has an evidence status and explicit owner.
- [ ] Video-reported claims are not presented as official product facts.
- [ ] Spoken-language support is kept separate from programming-language support.
- [ ] No new skill, scheduler, task store, memory store, project manager, connector registry or orchestrator duplicates an existing owner.
- [ ] Provider Projects and threads map to existing project/session/run contracts.
- [ ] External artifacts and imported instructions are quarantined and reviewed.
- [ ] Widgets and morning briefs are read-only by default and disclose stale data.
- [ ] Voice-created tasks require confirmation when interpretation or side effects are ambiguous.
- [ ] Account, plan, connector and feature availability require fresh evidence.
- [ ] Cloud context is allowlisted, project-scoped and tested for leakage.
- [ ] Consequential actions remain behind existing human approval policies.
- [ ] Any implementation has automated tests, independent review, rollback and recorded evidence.

## 11. Instructions to future implementation agents

1. Read `ARCHITECTURE.md`, `core/instructions/AGENTS.md`, this document and all linked owner documents.
2. Inspect current `main`, open PRs, branches, issues, schemas, registries and tests. In particular reconcile PRs #348 and #367 before touching their files.
3. Verify current vendor behavior from official sources and the actual authorized account. Record unknowns; do not assume the video is current.
4. Write a design and ownership map before implementation. Identify exact files, interfaces, permissions, data flows and rollback.
5. Implement only a narrow, opt-in adapter using existing owners. No product-specific data or credentials in the generic repository.
6. Use synthetic data for initial tests. Add negative tests for cross-project leakage, stale entitlements, revoked connectors, duplicate triggers, malicious artifacts and unauthorized side effects.
7. Run repository validators, focused tests and independent read-only review. Report exact commands and results.
8. Open a focused PR. Do not merge, deploy, enable paid API usage, widen permissions or connect sensitive sources without explicit approval.
9. Report separately what is documented, implemented, tested and operationally verified.

## 12. Non-goals

- Reimplement Claude desktop dictation, Voice, profiles, Explorer, widgets or Duet.
- Make Anthropic the canonical Brain, project, memory or task provider.
- Assume all Claude features are available on every plan, platform, region or account.
- Treat a public artifact as trusted code or an installable skill.
- Treat mobile widgets, voice or morning briefs as authorization channels.
- Add programming-language skills based on spoken-language coverage.
- Replace existing Engineering OS, AI Coding Hub, Workspace Manager, Agent Intelligence, connector or evaluation contracts.
