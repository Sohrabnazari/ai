# Skill Inventory Baseline — 2026-12-04

**Status:** SA0 inventory completed; follow-up navigation, validator, and Python/Java documentation changes are tracked on separate open PR branches  
**Snapshot:** current `main` tree inspected on 2026-12-04  
**Scope:** registered repository skills, their package files, registry validation, language/framework coverage and related evaluation contracts  
**Out of scope:** local `/home/sadad/Workstation/Brain/AI` installation, user-level provider settings, and skills stored outside this repository

## 1. Executive summary

The repository has a healthy, compact skill baseline. The audit found **43 skill entrypoints**, all represented in the registry and all with the required YAML frontmatter fields. The longest `SKILL.md` is 151 lines, comfortably below the 500-line authoring guideline.

The clearest immediate progressive-disclosure issues are two large reference files:

- `skills/authentication-authorization-engineering/references/engineering-blueprint.md` — 278 lines, no contents list at the top.
- `skills/hono-bun-microservices/references/engineering-blueprint.md` — 257 lines, no contents list at the top.

The current registry validator is useful and already runs in CI, but it validates registry structure and basic frontmatter only. It does not yet validate the new authoring standard's reference links/depth, long-reference navigation, or provider metadata length constraints.

**Recommendation:** do not bulk-rewrite skills and do not add more language-specific skills based on this video. First add the two missing contents lists, then extend the existing validator with focused checks and fixtures. Use existing technology coverage and routing documents as the source of truth.

## 2. Inventory method and limitations

The inventory was performed against the GitHub `main` tree and the repository's raw file contents:

1. Enumerated the recursive repository tree.
2. Enumerated every `skills/*/SKILL.md` entrypoint.
3. Compared skill directories with `registry/skills.json`.
4. Read the current `tests/skills/validate_registry.py` and confirmed its invocation in `.github/workflows/validate.yml`.
5. Inspected every `SKILL.md` for line count, frontmatter presence, `name`, `description`, description length, visible reference links and coarse indicators of workflows, verification, dependencies, examples and risk controls.
6. Enumerated all supporting reference/template files and inspected the 10 Markdown files under skill `references/` for line count and top-of-file contents navigation.
7. Read the technology capability map, polyglot capability matrix, provider compatibility document, skill catalog and model/skill evaluation protocol.

This is a static repository audit. Keyword indicators are triage signals, not semantic quality scores. The audit does not establish that each skill's instructions are correct, that all references are reachable in every runtime, or that a model has successfully executed each skill.

The local Brain directory was not mounted in this session. No claim is made about its installed skills, symlinks, provider projections or local configuration. The user must provide access to that directory or an archive for a separate local inventory.

## 3. Quantitative baseline

| Measure | Result | Interpretation |
|---|---:|---|
| Repository files in recursive tree | 1,218 | Snapshot scope |
| Skill entrypoints | 43 | `skills/*/SKILL.md` |
| Registry entries | 43 | Exact count match |
| Unregistered skill directories | 0 | No orphan entrypoints found |
| Registry entries without skill directories | 0 | No stale registry paths found |
| Entry points with YAML frontmatter | 43/43 | Required metadata block present |
| Entry points with `name` and `description` | 43/43 | Required fields present |
| Longest entrypoint | 151 lines | Below 500-line guideline |
| Entrypoints above 500 lines | 0 | No entrypoint splitting required by size |
| Markdown files in `references/` | 10 | Supporting references inspected |
| Reference files above 100 lines | 2 | Both need contents lists |
| Reference files above 100 lines with top contents list | 0/2 | Clear navigation gap |
| Existing registry validator | Present | CI already invokes it |
| Executed model/skill benchmark runs | 0 documented | Evaluation protocol exists; runtime evidence is not claimed |

The 43 entrypoint line counts ranged from 8 to 151 lines (2,158 lines total; approximately 50 lines per entrypoint). All 43 include YAML frontmatter, a `name` and a `description`. The longest descriptions observed were below the current Claude description limit, but the validator does not enforce provider-specific limits.

## 4. Skill inventory

All 43 registered skill IDs:

| Area | Skills |
|---|---|
| Agent engineering and orchestration | `agent-software-factory`, `agent-toolchain-integration`, `ambition-driven-engineering`, `capability-builder`, `claude-parallel-max`, `claude-ultra-efficiency`, `codex-context-handoff`, `langgraph-orchestration`, `multi-agent-evaluation`, `loop-harness`, `subscription-orchestration` |
| Architecture and platform | `application-platform-architecture`, `architecture-deepening`, `architecture-learning-lab`, `technology-stack-discovery`, `polyglot-application-engineering` |
| Backend, language and data | `backend-stack-engineering`, `authentication-authorization-engineering`, `hono-bun-microservices`, `java-engineering`, `laravel-database-performance`, `nestjs-bullmq-background-processing`, `python-engineering` |
| Frontend and UI | `design-system`, `frontend-workflow`, `react-frontend-engineering`, `realtime-frontend-engineering` |
| Quality and performance | `performance-engineering`, `review-loop`, `supervised-bug-investigation`, `supervised-code-review`, `supervised-feature-development`, `supervised-release-readiness` |
| Knowledge, communication and media | `career-intelligence`, `conversation-archive`, `english-coach`, `grounded-rag-answering`, `media-production`, `media-shorts`, `personal-visibility-agency`, `personal-visibility-os`, `video-editing-workflow`, `dify-workflow-design` |

The exact source of truth remains `registry/skills.json`, not this table. Update the inventory when the registry changes.

## 5. Progressive-disclosure findings

### P1 — Add contents lists to two long reference files

| File | Lines | Finding | Proposed action |
|---|---:|---|---|
| `skills/authentication-authorization-engineering/references/engineering-blueprint.md` | 278 | No contents list near the top | Add a concise linked contents list matching existing headings |
| `skills/hono-bun-microservices/references/engineering-blueprint.md` | 257 | No contents list near the top | Add a concise linked contents list matching existing headings |

Do not split these files automatically. First make their existing sections discoverable. Split only if task-level retrieval and ownership analysis shows that separate references would materially improve loading or maintenance.

### No entrypoint size remediation required

All 43 entrypoints are below 500 lines. The largest are:

- `application-platform-architecture` — 151 lines.
- `react-frontend-engineering` — 120 lines.
- `capability-builder` — 92 lines.
- `technology-stack-discovery` — 94 lines.
- `career-intelligence` — 90 lines.

These files should not be shortened merely to chase a lower line count. Review their content only if future evaluation shows duplicated, irrelevant or overly prescriptive instructions.

## 6. Existing validation and exact gaps

Current `tests/skills/validate_registry.py` validates:

- Registry JSON is valid and non-empty.
- Skill IDs use lowercase kebab-case.
- Paths are strings under `skills/`.
- Registry paths are unique and do not escape the repository.
- Every registered path contains `SKILL.md`.
- YAML frontmatter exists.
- Frontmatter `name` matches the registry ID.
- Frontmatter `description` exists.
- Every skill directory with a `SKILL.md` is registered.

The existing GitHub Actions validation workflow invokes this validator and also runs the English Coach and skill-catalog tests.

The validator does **not** currently enforce:

1. Claude-specific `name` and `description` maximum lengths or provider-specific frontmatter rules.
2. Required reference files exist for local Markdown links.
3. References do not form unnecessary multi-hop chains.
4. Reference files above 100 lines have a contents list near the top.
5. Links/anchors resolve to actual files and headings.
6. Optional dependency declarations use the repository's agreed format.
7. Skill evaluation cases exist for high-risk skills.

Do not turn every item into a hard failure immediately. Introduce checks with fixtures and an explicit compatibility policy. Some skills are intentionally provider-specific, and optional files or external URLs require different validation rules.

### Proposed validator evolution

Extend the existing validator rather than creating a second validator:

- **Always-on structural errors:** malformed registry/frontmatter, duplicate IDs/paths, path traversal, missing entrypoints, invalid required metadata.
- **Reference integrity errors:** broken local paths and disallowed traversal outside the skill package.
- **Authoring warnings initially:** long entrypoint, long reference without contents, multi-hop links, missing dependency metadata where a dependency is declared.
- **Provider-profile validation:** enforce Claude Agent Skills frontmatter only for skills declared as Claude-compatible; do not impose Claude constraints on all provider-neutral metadata.
- **Evaluation coverage report:** report high-risk skills with missing normal/boundary/failure cases; let the existing evaluation framework own benchmark execution.

Add positive and negative fixtures for each new check before enabling CI failure behavior.

## 7. Language and framework coverage

The existing `docs/technology-capability-map.md` and `skills/polyglot-application-engineering/references/capability-matrix.md` already define language and framework ownership. Do not duplicate those catalogs here.

| Language / ecosystem | Existing reusable support | Coverage status |
|---|---|---|
| JavaScript / TypeScript / Node.js | React/frontend, backend stack, polyglot | Documented; task-specific runtime must be detected |
| React / Next.js / Nx | React specialist and frontend workflow | Dedicated guidance exists |
| Bun / Hono | Hono/Bun specialist | Dedicated guidance exists |
| NestJS / BullMQ | Background-processing specialist and backend guidance | Dedicated guidance exists |
| PHP / Laravel | Polyglot skill and Laravel database performance | Documented, with Laravel-specific specialization |
| Go | Polyglot capability matrix | Documented, no dedicated Go skill |
| Python | Python engineering skill | Dedicated guidance exists; not a universal FastAPI/Django starter |
| Java / JVM | Java engineering skill | Dedicated guidance exists; no universal project starter |
| AngularJS 1.x | Legacy guidance in polyglot matrix | Legacy maintenance only; not modern Angular |
| Kotlin, C#/.NET, Rust, Ruby, Elixir | Candidate vocabulary | No dedicated reusable implementation profile claimed |

The catalog explicitly distinguishes documented support from detected, declared, used, configured, tested and runtime-verified states. A skill being present is not proof that the target project has a runtime or package installed.

**Decision:** no new language skill is justified by this audit. If a target project later requires deeper Go, .NET, Rust or another ecosystem support, first inspect the actual repository, current PRs and existing capability matrix. Add a specialist only for a demonstrated reusable workflow gap.

## 8. Evaluation status

The existing `docs/model-skill-routing-evaluation.md` is the canonical evaluation protocol. It defines fixed-route, model-routed, skill-routed and combined-routing comparisons; repetitions; acceptance, verification, latency, usage and cost metrics; and safety gates.

Its current evidence section documents:

- An 8-task synthetic starter corpus across 6 domains.
- Multiple difficulty levels and low/medium/high risk labels.
- Zero executed benchmark runs.
- No measured model quality, latency, usage or cost results.
- Runtime evaluator integration not implemented in the repository.

Do not create a second benchmark system. The next skill evaluation work should extend the existing suite with representative skill activation, boundary and failure cases, then run them through the existing Agent Intelligence evaluation ownership when available.

## 9. Prioritized implementation backlog

| Priority | Task | Owner | Acceptance evidence |
|---|---|---|---|
| P1 | Add contents lists to the two 257+/278-line references | Skill maintainer | Heading anchors resolve; content unchanged apart from navigation |
| P1 | Extend existing registry validator with reference integrity and contents-list checks | Skill tooling / CI | Positive and negative fixtures; CI passes |
| P1 | Add risk-based normal/boundary/failure evaluation cases for selected high-value skills | Agent Intelligence evaluation | Versioned cases and recorded run evidence |
| P2 | Add provider-specific frontmatter length/schema checks | Provider adapter / skill tooling | Claude profile validation without rejecting provider-neutral skills |
| P2 | Add warnings for dependency declarations and one-hop reference policy | Skill tooling | Report output with no silent installation behavior |
| P2 | Inspect skills for freedom levels, explicit checklists and bounded feedback loops | Skill owners | Evidence-backed remediation proposals, not keyword-based bulk edits |
| P3 | Add a generated inventory report to CI or release artifacts | Skill tooling | Report generated from current registry/tree; no manually stale counts |

### Recommended execution order

1. **SA0 complete:** this baseline report.
2. **SA2 small remediation:** add the two contents lists, after checking their current headings.
3. **SA1 validator extension:** add reference and contents-list checks to the existing validator with fixtures.
4. **SA3 evaluation pilot:** select three representative skills (high-frequency engineering, multi-step workflow, dependency-bearing) and add normal/boundary/failure cases.
5. **SA4 hardening:** only add hooks/dependency enforcement when an actual mandatory invariant or dependency risk is identified.
6. **SA5 rollout:** publish updated skills only after independent verification and approval.

The sequence intentionally puts the two clear navigation fixes before broader validator enforcement. No mass skill rewrite is recommended.

## 10. Verification and limitations

### Completed during this audit

- [x] Recursive repository tree inspected.
- [x] 43 skill entrypoints enumerated.
- [x] Registry count and skill directories reconciled (43/43).
- [x] Frontmatter presence and required `name`/`description` fields checked for all 43 entrypoints.
- [x] All entrypoint line counts checked; none exceed 500.
- [x] Ten Markdown reference files inspected for line counts and top-of-file contents navigation.
- [x] Existing registry validator and CI invocation inspected.
- [x] Language/framework capability map and polyglot matrix inspected.
- [x] Existing model/skill evaluation protocol inspected.
- [x] Confirmed PR #294 (authoring standard) is merged and available on `main`.

### Not performed

- [ ] No skill files were modified.
- [ ] No validator code or tests were modified.
- [ ] No Markdown lint, link checker, Python unit tests or GitHub Actions run was executed as part of this inventory.
- [ ] No live model/runtime skill evaluations were run.
- [ ] No third-party skills, plugins, language runtimes or packages were installed.
- [ ] Local `Brain/AI` was not accessible and has not been inventoried.
- [ ] No claims are made about the quality of every instruction or whether every skill works across every provider.

## 11. Rollback

This report is documentation-only. Reverting the report file restores the previous repository state. Future skill/validator changes must be isolated in their own commits, preserve prior skill revisions, and include test fixtures before CI enforcement is enabled.


## 12. Follow-up implementation status (2026-12-04)

The baseline findings have been translated into small, reviewable changes. Status below reflects branch/PR evidence, not merged repository state.

| Work item | Status | Evidence / dependency |
|---|---|---|
| SA0 — inventory and prioritization | Documented; PR open | [PR #303](https://github.com/Sohrabnazari/ai/pull/303) |
| SA2 — contents lists for the two long references | Implemented on branch; PR open | [PR #306](https://github.com/Sohrabnazari/ai/pull/306); no body content rewritten |
| Language-support documentation reconciliation | Implemented on branch; PR open | [PR #305](https://github.com/Sohrabnazari/ai/pull/305); corrects Python/Java capability references without adding duplicate skills |
| SA1 — reference integrity and navigation validation | Implemented on stacked branch; targeted tests and full repository CI passed | [PR #310](https://github.com/Sohrabnazari/ai/pull/310), based on PR #306; head `d90424a` |
| SA3 — representative model/skill evaluation cases | Planned | Extend the existing R30/A63 evaluation ownership; do not create a second benchmark runner |
| SA4 — provider metadata and deterministic enforcement | Deferred | Add only after provider-specific schemas or a mandatory invariant are evidenced |
| SA5 — local/provider rollout | Blocked | Requires accessible local `Brain/AI`, disposable provider environments, and owner-approved installation |

### Next execution order

1. Complete CI and independent review for PR #306 and PR #310; merge only after approval.
2. Rebase/retarget the validator work onto `main` after PR #306 merges.
3. Add a small versioned evaluation set for three representative skills: a high-frequency engineering skill, a multi-step workflow skill, and a dependency-bearing skill. Include normal, boundary, and failure cases with explicit acceptance criteria.
4. Execute the cases through the existing Agent Intelligence evaluation path. Record model/runtime versions, skill revision, evaluator version, pass/fail evidence, retries, latency, and usage/cost only where the provider reports it.
5. Consider provider-specific metadata checks only after confirming the supported host schemas and their actual limits. Keep provider-neutral skills valid.
6. Audit local `Brain/AI` against the generic repository after the user supplies an accessible archive or mounted path. Produce a diff/install plan first; do not install or overwrite automatically.

### Current limitations

- PRs #303, #305, #306 and #310 are not merged; their changes are not yet part of `main`.
- PR #310's full repository validation workflow completed successfully on head `d90424a` (run [47383362400](https://github.com/Sohrabnazari/ai/actions/runs/47383362400)); both the registry validator and new reference regression tests passed.
- The local Brain directory remains unavailable in this session. No local skill, symlink, provider projection, package or runtime state has been verified.
- No third-party skills, dependencies, hooks, provider settings, permissions or runtimes were installed or changed.
