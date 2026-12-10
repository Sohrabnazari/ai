## Unreleased — documentary asset intake and recoverable production

- Extended the existing narration-led Media Production workflow with staged batch intake, stable asset manifests, archive safety checks, hash-based deduplication, rights/completeness gates, and explicit production-start control.
- Added revision-bound session handoffs and independently verified segment/checkpoint/reassembly requirements; two-minute segments and fresh chats are documented as optional heuristics, not universal limits or guaranteed savings.
- Added planned NPV-7/NPV-8 acceptance work for secure asset intake and resumable segmented rendering. Updated the existing `media-production` skill routing.
- Reused the existing Media Production pack, project media workspace, FFmpeg/EDL, evidence, and approval boundaries. Documentation and skill-routing only; no runtime, dependency, provider, skill installation, or local Brain setup was implemented or tested.

## Unreleased — External agent-video skill and runtime assessment

- Assessed eight upstream skills/tools for launch films, mascot animation, creative shorts, reference-motion reconstruction, Playwright product demos, local explainers, video QA and sound design.
- Recorded verified repository license/runtime/language boundaries, capability routing, privacy/security controls, staged adoption gates and future compatibility-manifest/adapter work in the canonical Media Production workflow.
- Mapped educational Shorts topic research to existing media-shorts, Personal Visibility and YouTube production owners; treated niche/earnings/duration claims as hypotheses requiring current source and platform-policy checks.
- Reused the existing Media Production skill and pipeline, Video Editing/EDL, Playwright, FFmpeg, Python, mobile and provider-routing capabilities. No third-party skill, package, MCP server, renderer, provider, account, credential or language runtime was installed or enabled. All EXT milestones remain planned.

## Unreleased — narration-locked illustrated explainer workflow

- Extended the existing narration-led production specification with a specialized 2D/2.5D illustrated explainer profile: source-backed topic/script approval, immutable narration revisions, word/segment timing provenance, semantic cue maps, reusable character/style grammar, scene manifests, pre-render contact-sheet QA, and complete-sequence audiovisual verification.
- Added future NPV-1/NPV-3/NPV-5 acceptance fixtures for narration-change invalidation, timestamp uncertainty and frame conversion, character/label/hold defects, and independent audiovisual review.
- Reused the existing Media Production pack, skill, Video Editing timeline/EDL, provider routing, and media execution/evidence boundaries. No new renderer, programming language, skill registry, transcription provider, TTS service, package, MCP server, or account connection was added.
- Documentation and skill-routing only. No local Brain installation, third-party skill installation, provider connection, or end-to-end animated render was performed.

## Unreleased — multi-reference creator-style profiles and external skill assessment

- Extended the existing Media Production workflow with five-reference starting heuristics, adaptive sampling, evidence-backed style extraction, cross-reference consensus/variant handling, revisioned project-local style sheets, approval, and repeat-production contracts.
- Assessed Copy Video Style and OpenMotion as optional candidates. Reused useful workflow concepts without adding a duplicate skill, renderer, orchestrator, or MCP connection. OpenMotion's hosted OAuth/cloud data flow and language limitations require explicit review before use.
- Reused the existing Node.js/TypeScript/JavaScript, HTML/CSS, SVG, FFmpeg/ffprobe, style-profile, EDL, motion-library, and media-production skill foundations. No new programming language or mandatory dependency was added.
- Defined MMD-24–MMD-28 for schema, multi-reference analysis, profile approval/reuse, independent conformance evaluation, and optional external-tool pilot. These remain planned; no third-party software, skill, account, credential, MCP server, or video generation was installed or connected.
## Unreleased — narration-led prompt-to-video production

- Extended the existing Media Production workflow with a staged concept/script/storyboard/audio/scene-generation/assembly/verification contract, reusable original style archetypes, scene continuity, revision-bound prompts, audio-led timing, and bounded cost/quality gates.
- Reused the existing Media Production pack, media-production skill, ElevenCreative integration specification, transcript/EDL workflow, and FFmpeg execution boundaries. No new skill, language runtime, renderer, provider, MCP server, package, account, or credential was installed.
- Defined NPV-1–NPV-6 as future schema, prompt/style profile, timing adapter, generation gate, QA, and supervised pilot work. Runtime implementation and end-to-end production remain unverified.

## Unreleased — frame-level reference profiling for stylized animation

- Extended the existing Media Production workflow with reproducible frame coverage, contact-sheet inspection, camera/cut/motion and image-treatment measurements, calibration against manually reviewed samples, and explicit limits for phase correlation and optical flow.
- Added an optional hybrid 2D-character/3D-world construction profile and isolated specialist analysis/implementation guidance; expanded the existing MMD-15 reference-profiler acceptance criteria.
- Reused the existing media-production skill, media runtime, renderer assessments, worktree ownership, and evidence contracts. No new language, renderer, dependency, external skill, MCP server, or runtime was installed; implementation and real-media validation remain future work.

## Unreleased — Media production motion-graphics library and bounded rendering

- Extended the existing creative motion-design workflow with a project-scoped editable graphics-library contract, reference reconstruction and measurement, bounded human-directed design variants, transcript-to-graphic semantic mapping, governed skill consolidation, measured render optimization, and local/ephemeral/dedicated execution profiles.
- Extended the existing media-production skill routing. Runtime implementation remains planned; no renderer, provider, external skill, cloud account, or publishing integration was installed.

## Unreleased — H1 Hub control plane, built ahead of the H0 gate

- Added `hub/`: TypeScript (Node 22, Fastify 5, PostgreSQL 16, Zod 4, Jest 30, Biome 2) control-plane service with checksummed migrations, append-only audit enforced by triggers, project-scoped authorization, Idempotency-Key handling, row-locked task transitions driven by `registry/task-state-machine.json`, backup and restore scripts, and its own CI workflow.
- Approvals inbox with hash-bound, single-use, self-approval-refusing decisions (stacked PR).
- Workflow runs from the vendored `feature-delivery` template, executions with dependency release and plan gating, and a worker lease API (claim with SKIP LOCKED, hashed lease tokens, heartbeat, idempotent events, retry/timeout by `max_attempts`, cancel) plus a lease reaper (stacked PR).
- H2 worker runtime (stacked PR): job envelope in claims, per-project mirrors with per-task branches and per-execution worktrees, tamper detection and quarantine, argv-only command allowlist, Docker sandbox with the H0-02 isolation flags (image pinned by digest), heartbeat-driven cancel, patch and log artifacts with SHA-256 manifest. Live Docker tests run in CI against a pinned busybox.
- H3 model gateway (stacked PR): policy-driven routing at claim time with stored decisions and rejected candidates, append-only usage records that keep subscription and API spend apart, a Claude Code adapter using the H0-01 flags, a provider step handler, and provider egress/credential mounts kept out of plain commands. Tested end to end with a fake `claude` CLI; no live provider was run.
- H4 orchestration (stacked PR): run-driven task transitions, completion approvals bound to an exact branch/SHA publish effect, an action-bound handoff that pushes only that commit without force, owner-file conflict checks and scope enforcement before commit, and immutable execution attempts.
- H5 operator experience (stacked PR): `hub` CLI over the API, project overview and analytics, task evidence and reviews, execution logs, an org-admin fleet view, and a draft runbook with alert conditions.
- H6 hardening (stacked PR): threat model, support matrix, symlink-escape refusal before commit, and adversarial/recovery tests (cross-org isolation, restart, duplicate delivery, git hooks, upgrade rehearsal, PID limit).
- Autonomy policy: TypeScript port of the U1 policy engine with digest parity against `tools/platform_policy.py`; versioned organization/project/task policies and execution profiles; dispatch and claim enforcement with a stored snapshot per attempt; execution config, policy resolution, policy evidence and permission-request endpoints.
- Integrations and execution control: integration connections with sealed HMAC signing secrets, observed/attached session registration, signed, deduplicated, redacted event ingestion that never moves a terminal session or the task; execution resume and re-verification.
- Policy limits and grants: profile limits (parallel agents, retries, step timeout, API spend) and agent selection enforced at claim, completion, usage and routing; permission grants reach the worker, which gates commands on them; external sessions and events in task evidence and the project overview.
- 44 of 44 catalog operations; production start is refused until an OIDC authenticator exists. H1 stays unauthorized in the roadmap until H0 evidence is reviewed.

## Unreleased — H0-01 provider conformance runner

- Added `tools/h0_provider_conformance.py` with adapters for Claude Code, Codex, Cursor Agent, Gemini CLI and Grok, a process-group supervisor (timeout, cancel, output cap, env allowlist) and the H0-01 minimum-gate scenarios, writing evidence for `h0_evidence.py --require-provider-gate`.
- Added offline tests against a fake CLI, including a provider that ignores read-only mode.
- No live provider was run. Cursor flags are unverified: its docs now redirect to Grok Build.

## Unreleased — H0-02 full worker-isolation suite

- Added `tools/h0_worker_suite.py`: runs the existing smoke probe plus workspace boundary (symlink, `..`, `/proc` traversal, credential exposure), network egress (IPv4, IPv6, DNS, metadata, gateways), resource exhaustion (PIDs, memory, tmpfs, workspace disk, nofile), Git worktree lifecycle (concurrent tasks, `.git` pointer tamper quarantine, refused dirty cleanup) and cancellation/crash recovery, writing one bundle for `h0_evidence.py --require-worker-gate`.
- Added offline tests and wired every H0 test file into the validate workflow; none of them ran in CI before.
- Made `test_bootstrap.py` independent of the user running it; it failed as root.
- Ran the suite once in a disposable cloud VM: worker gate passed there. #16 stays open until the suite passes on the Hub host and the maintainer reviews it.

## Unreleased — subscription-limit cross-provider handoff priority

- Prioritized the first useful runtime slice: an operator-approved, single-task Claude-to-Codex continuation using the existing provider-handoff contract, P7 pause/recovery rules, account inventory, and Engineering OS/Hub ownership boundaries.
- Added an explicit subscription_limit handoff reason and a synthetic fixture/validator guard that preserves destination eligibility blockers; Codex remains disabled until its own subscription billing, authentication, capabilities, compatibility, and explicit enablement are verified.
- Deferred dynamic provider scoring, multi-provider parallelism, quota/capacity optimization, and remote continuation until the checkpointed vertical slice is independently verified. Automatic account rotation, quota pooling, and silent API fallback remain prohibited.
- Contract/documentation changes only. No live provider account, quota, runtime dispatch, or cross-provider handoff was executed.

## Unreleased — decision models and ARMS engineering adoption
- Added a reusable guide mapping 19 typed-decision use cases and the Apps / Routines / Memory / Skills (ARMS) model onto existing platform owners.
- Prioritized one bounded skill-selection pilot, deterministic baseline and offline evaluation before provider integration, shadow routing or production behavior.
- Reused the existing Jev/AvalAI decision contract, routing, skill registry, Second Brain and routine ownership; no second router, scheduler, memory store or skill registry was introduced.
- Added root README navigation and aligned the discussion-to-implementation map with the evaluation-first sequence.
- Documentation only. No provider adapter, paid API call, skill installation, language profile, local Brain change or runtime behavior was added.
## Unreleased — Prioritize Claude session capabilities
- Added provider-neutral session topology and artifact-workflow guidance to the canonical conversation orchestration specification.
- Prioritized immediate reuse of existing task/run, side-pane, event, context, usage, artifact and approval contracts; deferred new runtime and UI work behind explicit prerequisites.
- Added P0/P1/P2 sequencing and entry gates for nested sessions, cloud workspaces, AI-enabled artifacts and desktop extensions.
- Documentation only; no runtime, local Brain/AI files, skill, mod, connector or provider configuration changed.
## Unreleased — Jev skill reranking and engineering-event triage
- Extended the existing Jev/AvalAI decision design with an optional bounded skill-candidate reranking experiment and engineering-event triage use cases.
- Preserved existing retrieval, authorization, deterministic routing, task ownership, review and approval authorities; Jev remains advisory and cannot execute or authorize actions.
- Added output/fallback requirements and a labeled shadow-evaluation protocol; vendor speed, pricing and savings claims remain unverified and are not treated as budget or acceptance evidence.
- Documentation only. No skill, provider credential, runtime adapter, automation or local Brain/AI installation was changed.
## Unreleased — AI-generated content provenance and human verification
- Added a provider-neutral policy and implementation guide covering text watermarks, C2PA Content Credentials, artifact provenance, independent human review and context-specific disclosure.
- Corrected the supplied video's pre-rollout timeline against current Anthropic and European Commission documentation; distinguished provider marking duties from deployer disclosure duties under EU AI Act Article 50.
- Reuses existing Brain, Agent Intelligence, Engineering OS and AI Coding Hub ownership. No detector, new skill, runtime service, schema migration or local Brain installation is claimed.
## Unreleased — isolated Media Production FFmpeg smoke baseline
- Added a dependency-free Node.js smoke harness that generates synthetic video/audio, probes media, extracts and verifies frames, rejects invalid media, and checks timeout termination.
- Added a CI-only Docker image and workflow that run the smoke test as non-root with a read-only root filesystem, no network, dropped capabilities, and bounded CPU/memory/process/temp storage.
- Recorded the local baseline against Node 22.16.0 and FFmpeg/ffprobe 7.1.5; the production adapter and digest-pinned production image remain unimplemented.
- Wired the existing media schema/fixture validator into the main template validation workflow so media contracts are checked on every PR.
- The smoke harness does not install or execute the third-party ffmpeg-skill package; its isolated package comparison remains a separate evaluation gate.
## Unreleased — Creative motion-design workflow for Media Production
- Added an implementation-ready transcript-to-edit-to-design-system-to-code-animation-to-human-review workflow to the existing Media Production pack.
- Extended the existing media-production skill and pack manifest; no new skill, language profile, orchestrator, renderer, transcription integration, or external dependency was introduced.
- Reused existing FFmpeg frame extraction, media evidence, Engineering OS approvals, provider routing, and Review Loop ownership.
- Documented timestamped revision-bound feedback, project-scoped design-system learning, skill promotion through reviewed PRs, and Persian/Arabic RTL verification.
- Documentation and skill guidance only. No local Brain/AI installation, media runtime, third-party skill, or production render was executed.
## Unreleased — founder AI toolchain composition

- Extended the existing T3 multi-provider orchestration guide with explicit boundaries for optional Linear issue intake, voice-to-text capture, GitHub source control, browser/terminal work surfaces and model inference endpoints.
- Defined future adapter requirements for task ownership, idempotent synchronization, transcript provenance/review, privacy, provider billing separation and verification.
- Recorded the transcript's unresolved product name (“Rivana”) as unverified rather than inventing an integration.
- Reused the existing skill registry and language/framework capability maps; no new skill or language profile was justified.
- Documentation only. No desktop app, plugin, CLI, voice service, provider or local Brain/AI installation was changed.
## Unreleased — Code quality as the AI-throughput constraint
- Extended the existing design-first playbook with explicit guidance on changeability, software entropy, feedback-limited implementation batches, testability through cohesive modules, interface-first delegation, and risk-scaled implementation review.
- Added future-agent acceptance criteria and measurement guidance for feedback latency, escaped defects, rework, cross-module impact and review findings.
- Reused the existing glossary, TDD, module-design, review and Engineering OS/Hub contracts; no new skill, agent, orchestrator, runtime or quality-scoring service was introduced.
- Documentation-only. The supplied subtitle transcript did not identify the speaker, talk title or source URL; no attribution has been invented, and no productivity improvement is claimed.
## Unreleased — Effect-TS contract-first TypeScript architecture
- Added an optional implementation guide based on the supplied video subtitles, covering explicit typed success/error/dependency channels, shared contracts for HTTP API/RPC/MCP/CLI, reusable database and application services, structured provider-independent AI operations, frontend error handling, and durable long-running work.
- Registered the guide in the Production Engineering pack and linked it from the root README, pack README, backend-stack skill, and discussion-to-implementation map.
- Added adoption gates: preserve existing stacks by default, require an ADR and a measured vertical slice, verify exact Effect/runtime versions, and reuse canonical platform authentication, task, provider-routing, and orchestration owners.
- Documentation and pack guidance only. Effect was not installed; no application, runtime, MCP server, worker, or deployment was implemented or tested.
## Unreleased — Claude Code experimental Code Mode adoption
- Extended the existing event-driven MCP automation guide with the distinction between Claude Code's client-side experimental Code Mode and server-side MCP Code Mode.
- Documented current compatibility requirements, opt-in activation boundaries, permission/hook/sandbox limitations, output and telemetry risks, and a controlled baseline-vs-Code-Mode evaluation protocol.
- Reused the existing Engineering OS, AI Coding Hub, MCP compatibility, hook, worker isolation, benchmark and evidence contracts; no new orchestrator, registry, skill, language profile, runtime or automatic activation was added.
- Documentation only. No local Claude Code feature was enabled, no settings or credentials were changed, and no token-saving or runtime result is claimed.
## Unreleased — AI OS action tags
- Added `registry/action-tags.json` and its schema: action tags (web-frontend, web-design, backend, fullstack, ai-agents, video-editing, short-form-social, personal-brand, learning, ai-os-core) mapped to existing packs and skills, with explicit gaps and an evidence-gated language support list.
- `installer/manage.py` accepts `@tag` in `plan`, `install` and `attach` and has a `tags` command; the safe-install guarantees are unchanged.
- Added `docs/ai-os-action-tags.md` (benefits, audit, roadmap, agent implementation guide), `tests/platform/validate_action_tags.py` and `tests/installer/test_action_tags.py`, and wired both into `validate.yml`.

## Unreleased — Application platform architecture skill

- Added `application-platform-architecture`, an installable product-to-capability composition skill that reuses the existing capability catalog, technology discovery, polyglot playbooks and specialist skills.
- Reconciled the technology coverage map and application support matrix with the skills merged on 2026-12-03; removed stale pending-PR and unsupported-skill claims.
- Updated the application implementation roadmap to distinguish delivered specialist guidance from remaining schemas, contracts, templates, runtime services and local installation.
- Added task-oriented skill installation guidance; optional skills are installed selectively rather than all at once.
- Documentation and reusable skill only. No local Brain/AI filesystem, application runtime, service, or deployment was changed.

## Unreleased — Bun/Hono and separate Next.js service stack

- Added an installable `backend-stack-engineering` skill and a production-engineering guide for TypeScript/JavaScript runtime and service-boundary decisions.
- Documented Bun + Hono, PostgreSQL + Drizzle, Redis namespace/ACL and instance-separation criteria, Winston/Sentry responsibilities, Next.js standalone deployment, and multi-stage Alpine Docker/Compose references.
- Corrected unsafe/inaccurate patterns: no browser Redis access or `NEXT_PUBLIC_*` secrets, no assumption that Winston transports are Sentry-compatible, no duplicate Sentry exception capture, and no unverified Alpine/native dependency compatibility.
- Documentation and skill guidance only. No application runtime, dependency, Docker image, database migration, Redis service or production deployment was implemented or tested.

## Unreleased — Design interview policy alignment

- Reconciled the design-first interview guidance: batch independent questions at the current decision frontier, but ask sequentially when answers are dependent or a high-impact trade-off needs focused discussion.
- Clarified numbered response handling, recommendation acceptance, assumption visibility, and frontier recomputation so agents do not treat ambiguous replies as approval.
- Added explicit reuse guidance for the existing `supervised-feature-development`, `review-loop`, and frontend-specific workflow skills; no new skill or registry was introduced.
- Documentation-only; no runtime behavior or test result is claimed.

# Changelog

## Unreleased — GraphRAG for AI-native engineering context

- Extended the canonical GraphRAG guide with an engineering ontology and source mapping for requirements, ADRs, repository structure, tasks, pull requests, tests, releases and incidents.
- Added agent-lifecycle use cases for discovery, design, planning, implementation, verification, review and incident analysis, plus a provenance-bearing context-compiler contract.
- Clarified the distinct ownership of Graphify code graphs, Brain GraphRAG and the LLM Wiki; added a bounded, golden-query-gated implementation order.
- Updated the discussion-to-implementation map and README navigation; removed the redundant duplicate GraphRAG architecture document. Documentation only; no runtime or measured engineering benefit is claimed.

## Unreleased — Claude parallel max: sub-agent fan-out and agent teams

- Added the `claude-parallel-max` pack and skill: a three-lane policy (read-only Haiku fan-out up to the sub-agent limit, writer workers at the existing cap, opt-in agent teams of 3 to 5).
- Added read-only Haiku `fanout-explorer` and `fanout-reviewer` agents, projected create-if-missing.
- Added `team-task-gate.py` for the `TaskCreated` and `TaskCompleted` hooks: a ticket ID in every task subject, and the scope guard before completion. Example settings only; the installer does not change `.claude/settings.json`.
- Writer concurrency is unchanged; Phase 13 remains the capacity authority. Whether the forced sub-agent model applies to teammates is not documented and is not verified.

## Unreleased — Phase 12 P9 tier-aware entitlement dispatch evaluator

- Added a deterministic local evaluator that combines P8 account authentication, active subscription, plan provenance, exact runtime model aliases and P7 authoritative usage evidence.
- Added `eligible`, `needs_human`, `paused`, and `blocked` decisions with explicit reason codes; stale/unknown evidence fails closed.
- Kept API and external-provider fallback disabled; Fable requires a separate usage signal and cannot reuse Claude Code quota.
- Made the P9 output explicitly decision-only: `dispatch_authorized=false`, `capacity_check_required=true`, and Phase 13 is named as the capacity authority. P9 does not set concurrency or scale up.
- Added a strict decision schema, synthetic decision fixture, regression tests and CI steps. Hub runtime dispatch and live account verification remain pending.

## Unreleased — Phase 12 P9 Fable 5.2 feature-usage gate

- Added separate, timestamped Fable feature-usage evidence; ordinary Claude `/usage` cannot stand in for the Fable weekly allowance.
- Added Claude Code v2.1.321 minimum-version and exact `claude-fable-5-2` alias enforcement plus tier-specific gates: Max/Ultra/Team Premium use a separate weekly allowance; Pro/Team Standard require enabled usage credits and explicit spend approval after the promotion window.
- Added freshness, source-confidence, near-limit, exhausted-limit, and billing-mode decisions with regression coverage.
- Hardened account snapshots with capture provenance and private template writes; P9 remains a decision evaluator only and does not dispatch sessions.


## Unreleased — P9 advisor/worker model constraints

- Ported strict advisor-to-Opus and worker-to-Haiku requirements into the canonical P9 evaluator policy.
- Added optional role-aware decisions and regression coverage for mismatches, unknown roles, and disabled downgrade behavior.
- Kept P9 free of concurrency fields and dispatch authorization; Phase 13 remains the capacity authority.


## Unreleased — Phase 12 P8 account entitlement and premium-tier discovery

- Added a provider-neutral account entitlement snapshot schema and subscription-first routing policy.
- Added fail-closed eligibility checks for account state, authentication freshness, plan evidence, exact model capability, and authoritative usage freshness.
- Added account selection rules: one eligible subscription may be recommended; multiple eligible subscriptions require operator choice; API candidates are approval-gated and never selected automatically.
- Explicitly prohibited plan-tier-as-capability inference, quota pooling, identity switching, automatic rotation, automatic upgrades, and silent API fallback.
- Added an Anthropic/Claude plan catalog and operator-guided local evidence helper for /status, /usage, /model, and Settings > Billing. No provider login, private API call, or credential read is performed.
- Added synthetic Max/Ultra/unknown fixtures, privacy/freshness/selection regression tests, and a dedicated CI workflow that also re-runs inherited P7 recovery tests.
- P8 remains a draft contract slice: local-private inventory storage, provider-specific discovery adapters, and live Hub routing remain future runtime work.

## Unreleased — Phase 12 P7 usage-aware recovery

- Added versioned checkpoint, authoritative subscription-usage gate, and append-only recovery-event schemas.
- Added a policy registry that bounds concurrency to two sessions and retries to two, prohibits API/external-provider fallback, and requires human approval for resume.
- Added synthetic checkpoint/usage/event fixtures, a standard-library consistency validator, and regression tests for unknown usage, estimated quota, invalid transitions, approval gates, and privacy exclusions.
- Reused the Phase 11 usage-event contract and Phase 12 P6 runtime capability ledger; no duplicate usage ledger or live scheduler is introduced.
- P7 contract work is in progress; runtime checkpoint storage and live pause/resume evidence remain pending.

## Unreleased — Phase 12 P6 Claude Code runtime compatibility evidence

- Added a versioned capability evidence schema and an explicitly unverified example for sessions, subagents, worktrees, cancellation, and structured output.
- Added a private local evidence ledger that captures only CLI version/host metadata and SHA-256 evidence digests; raw prompts, output, credentials, and private paths are never stored.
- Added a runbook with bounded operator-run test scenarios and exact CLI references.
- Reused PR #61's existing Haiku JSON preflight rather than duplicating its bounded edit test.
- Added standard-library regression tests and CI validation. Live authenticated runtime checks remain pending; P6 is in progress, not complete.

## Unreleased — Phase 12 Portable Claude Max machine kit

- Added a cross-platform prerequisite bootstrap planner for Linux package managers, Homebrew, and WinGet.
- Added read-only, install-method-specific Claude Code upgrade guidance; updates are never run automatically.
- Added read-only detection and dry-run planning plus an explicit apply command restricted to fixed package-manager argument vectors (no shell execution).
- Kept Linux native Claude Code installation as an operator-run step; no remote install script is executed by the bootstrap.
- Added cross-platform plan and execution-safety regression tests.
- Updated Phase 12 P4 state to in progress; real-machine smoke tests remain pending.

- Added a strict, versioned machine-profile schema and a Claude Code / Max profile that inherits model selection from local Claude Code settings.
- Added machine detection and doctor commands for Git and Claude Code prerequisites without inspecting authentication state.
- Added credential-safe profile export/import with SHA-256 verification, strict archive-member checks, overwrite protection and timestamped backups.
- Added regression tests for profile validation, secret rejection, archive integrity, unsafe archive entries and overwrite behavior.
- Kept project pack installation, provider-native settings and the remote AI Hub runtime within their existing ownership boundaries.
- No subscription credential transfer, API entitlement, quota pooling, cross-platform dependency bootstrap or live orchestration runtime is claimed.


## Unreleased — Phase 10 Agent Intelligence & Compatibility

- Added provider-independent Agent Intelligence architecture, keeping AgentMemory canonical and separating roles from provider/model routing.
- Catalogued the seven supplied prompt/agent research repositories as untrusted, metadata-only research inputs; no prompt corpus is vendored.
- Added research provenance, license-review, quarantine, and human-promotion governance.
- Added JSON Schema contracts for research sources, agent profiles, and compiled context packages.
- Added a standard-library validator and synthetic research-source fixture.
- Added an eight-milestone Phase 10 roadmap track and progress charts; A1 is in progress and A2–A8 remain planned.
- Reconciled Phase 9 roadmap registry states for B3, E3, and H0 with the Phase 9 documentation.
- No live context compiler, AgentMemory schema migration, provider adapter runtime, prompt ingestion service, or evaluation engine is claimed.

## Unreleased — Brain and Engineering OS contracts

- Added the Global Brain knowledge taxonomy, scope/trust lifecycle, and source-of-truth policy (B1).
- Added JSON Schema contracts for knowledge items, immutable source records, projects, initiatives, engineering tasks, and task transition events (B2/E1/E2).
- Added a machine-readable Engineering OS task state machine with explicit approval gates and terminal-state rules.
- Added representative fixtures and a standard-library contract validator to CI.
- Updated roadmap milestone states and chart: B1, B2, E1, and E2 are in progress on the implementation branch.
- No Brain ingestion service, Engineering OS database/API, scheduler, or remote worker runtime is claimed as implemented.

## Unreleased — AI Native platform integration

- Added the integrated Global Brain / Project Brain / Engineering OS / AI Coding Hub architecture and explicit ownership boundaries.
- Added the platform data model, including task/run/approval/usage/audit and knowledge provenance entities.
- Added a 31-milestone machine-readable roadmap, dependency graph, and milestone-state chart.
- Added a standard-library roadmap validator and CI coverage.
- Documented the separate runtime repository boundary and preserved the existing safe installer and remote-hub H0-H6 plan.

## 0.3.0

### Phase 6 — Regression hardening

- Expanded installer integration coverage from 6 to 11 tests.
- Added idempotent re-installation, upgrade rollback, post-install file drift, lockfile drift, and symlink-path regression tests.
- Made rollback verify the transaction lockfile, installed file hashes, and backup hashes before restoring any file.
- Made rollback abort without partial restoration when project files changed after installation.
- Removed the installer-created lockfile when rolling back a first-time installation.
- Added a provider-by-provider runtime smoke-test matrix with evidence requirements for Claude Code, Codex, Cursor, Gemini CLI, and Grok Build.

### Phase 5 — Safe installer foundation

- Added dependency-aware pack resolution.
- Added explicit per-file install mappings to pack manifests.
- Added installer/manage.py with plan, dry-run, apply, status, and rollback commands.
- Added project lockfile ownership records and SHA-256 drift detection.
- Added backup/restore and path traversal protections.
- Added temporary-repository integration tests.
- Kept legacy copy-into.sh behavior intact during migration.
- Limited the new manager to .ai/vendor/; native provider wiring and managed project files remain out of scope until their merge strategies are separately tested.

### Phase 4 — Capability pack contracts

- Added a Draft 2020-12 JSON Schema for pack manifests.
- Documented pack boundaries, dependencies, supported providers, and installation expectations.
- Added a standard-library validator for the registered pack catalog, dependencies, cycles, provider/skill references, and pack file mappings.
- Kept production-engineering unregistered until it has reusable content and a tested installation path.


## Unreleased — Phase 12 P8 account entitlement discovery

- Added a provider-neutral, privacy-safe account entitlement snapshot schema and a synthetic fixture.
- Added a tier-aware eligibility policy that prefers already connected eligible accounts but requires fresh authentication and runtime model/tool capability evidence.
- Explicitly disabled quota pooling, account identity switching, automatic account rotation, automatic plan upgrades, and unapproved API fallback.
- Added a standard-library contract validator, safety regression tests, and a dedicated GitHub Actions workflow.
- Real account inventory and provider entitlement adapters remain local-runtime work; no live account was queried and no real account details are committed.

- Added the first provider-specific Claude account profile, published-plan entitlement catalog, local doctor/template/validate/recommend commands, and synthetic Free/Max/Ultra/unknown fixtures. Verified Ultra behavior is gated by explicit verification; plan tier never raises the two-session concurrency cap.
- Added explicit active/trial/expired/suspended subscription status and fresh authentication evidence; stale authentication, expired/suspended plans, unknown status, stale usage, and unverified model access fail closed.
- Corrected Opus availability to follow the exact aliases observed through `/model`, including Pro accounts when the runtime reports Opus; plan tier is not used as a model-access proxy.
- Hardened template creation: home-directory expansion, refusal to write inside this public repository, mode `0600`, and no overwrite of an existing local snapshot.
- Wired Claude-specific recommendation tests into the dedicated P8 workflow, including auth freshness, Pro/Opus evidence, and private template creation.


## Unreleased — Model evaluation: frontend and visual quality

- Extended the existing R30 model/skill routing evaluation protocol with task-specific evaluation dimensions for frontend visual design, responsive behavior, interaction correctness, accessibility, data visualization, performance, maintainability, and localization.
- Added controlled model-comparison requirements covering exact runtime-reported model identity, pinned task/design-system/browser conditions, equivalent budgets, deterministic screenshots, objective tests, blinded rubric review, repeated runs, and uncertainty reporting.
- Kept cost-per-accepted-implementation distinct from token price and separated measured API charges, subscription usage, and local compute cost.
- Reused the existing R30/R32 evaluation and promotion owners; no new model router, leaderboard, runtime, skill, language pack, or provider integration was introduced.
- Protocol documentation only: no live model comparison, frontend benchmark run, skill installation, or local Brain modification is claimed.
## 2026-12-03 — Video interview: environment quality and progressive trust
- Extended the existing design-first engineering playbook with explicit agent-environment readiness requirements, codebase maintainability as an agent-performance multiplier, a scoped progressive-trust ladder, and bounded long-term codebase stewardship.
- Reused the existing design interview, project setup metadata, verification manifest, worktree ownership, independent review, approval and governed-retrospective contracts; no new orchestrator, task database, permission system or environment registry was introduced.
- Documentation only. Browser/runtime capabilities, trust-stage automation and maintenance agents are not implemented or runtime-verified by this change.


## Unreleased — R30 frontend golden cases

- Added synthetic FE-004 responsive visual implementation and DV-001 chart data integrity/readability tasks to the R30 starter corpus, versioned as suite 1.1.0.
- Updated the not-run fixture to reference suite 1.1.0 and FE-004 without implying any benchmark execution.
- Kept browser, accessibility, responsive, chart-integrity and dependency checks as required evidence contracts; no runtime harness or executed result is claimed.

- Added the existing R30 routing-evaluation corpus validator to the required repository validation workflow so future suite/fixture changes are checked in CI.
## Unreleased — Ponytail v5.3.3 optional adoption assessment
- Updated the existing third-party capability adoption policy with a current Ponytail v5.3.3 source review, fit/overlap decisions, hook and local telemetry behavior, privacy defaults, pilot sequence, benchmark caveats, and acceptance criteria.
- Added optional install guidance that prefers skill-only evaluation and requires explicit approval before enabling lifecycle hooks or the band/task ledger.
- Reused the canonical AGENTS, Engineering OS, Review Loop, provider routing and telemetry owners; no external prompt was vendored, no new skill registry entry was added, and no competing task/review system was introduced.
- Documentation only. Ponytail was not installed, enabled, benchmarked locally, or adopted.


## Unreleased — Reference-driven creative design loop

- Extended the existing Media Production creative workflow with a bounded reference-to-style-profile loop, independent task-scoped creative critics, evidence-linked review findings, human selection, and revision-bound approval.
- Added continuity-aware optional treatments for alternate camera coverage, background replacement, last-frame continuation, visual overlays, continuous multi-beat sequences, and authorized character reference sheets.
- Added staged analysis/storyboard/sample/full-render cost gates, cache invalidation rules, and MMD-12–MMD-14 future acceptance work.
- Reused the existing Media Production, Video Editing, decision-consensus, Review Loop, provider-routing, Engineering OS, and media execution boundaries. No new language, renderer, orchestrator, skill registry, external skill, model provider, MCP server, or account integration was added.
- Documentation only. No external tools were installed; no provider generation, live footage pilot, runtime integration, or production benchmark was performed.
- Added the supplied style-cloning workflow details: adaptive temporal sampling, format-aware style reuse, automatic/manual template selection, single-segment capture, and optional yt-dlp/Deepgram evaluation boundaries. No new language or mandatory dependency; MMD-15–MMD-19 runtime work remains planned.


## Unreleased — Reference-driven UGC and advertising adaptation

- Extended the existing Media Production workflow with an authorized UGC/ad adaptation contract covering source analysis, presenter/product/environment/locale transformations, product and claim fidelity, and immutable source provenance.
- Added controlled variant and experiment guidance, including one-variable attribution, explicit multivariate exceptions, stable variant identity, objective-aligned metrics, sample/stopping rules, and delivery-bias caveats.
- Added advertising integrity gates for likeness/voice authorization, synthetic testimonials and endorsements, substantiated claims, disclosures, native-language review, and RTL/LTR QA.
- Defined future MMD-20–MMD-23 schema, experiment, integrity/localization, and supervised provider-pilot acceptance work.
- Reused the existing Media Production pack, skill, video-editing/short-form action tags, media execution boundary, provider routing, and approval/evidence systems. No new skill, language runtime, renderer, MCP server, provider, account, or dependency was installed.
- Documentation and skill-routing only. Runtime generation, provider compatibility, advertising compliance, and live campaign performance remain unverified.


## Unreleased — AI-presenter and continuous cinematic-sequence workflow

- Extended the canonical Media Production workflow with story-first beat maps, authorized principal-character and location reference sheets, structured dialogue/audio paths, rights-cleared camera/motion references, chronological prompt compilation, and defect-specific iteration.
- Added provider-capability gates for one-pass audio/video generation, full-sequence continuity and audiovisual QA, consent/provenance, bounded spend/retries, and explicit human approval.
- Added planned GENVID-1–GENVID-5 contracts and pilot milestones. Reused the existing Media Production skill, Video Editing EDL, provider routing and media execution boundary; no new renderer, language, MCP server, provider, skill registry or account connection was introduced.
- Documentation and skill-routing only. No provider generation, external connection, real-footage pilot or runtime implementation is claimed.
