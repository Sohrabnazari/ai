# Action-tagged AI OS: cross-domain project and task composition

**Status:** architecture proposal and agent implementation specification. Documentation-only in this change. The repository already contains reusable packs, skills, provider adapters, project templates, and safe installation; it does not yet provide a general action-tag resolver or an end-to-end cross-domain AI OS runtime.

## 1. Problem and desired outcome

Brain/AI should be installable as a reusable operating layer for very different kinds of work, not only software repositories. A user should be able to describe an outcome or select a small set of stable action tags, and the system should compose the right capabilities for that project or task.

Examples:

- `software.frontend.build`, `software.backend.build`, `software.fullstack.deliver`
- `web.design.create`, `web.design.audit`, `web.site.build`
- `media.video.edit`, `media.video.short.create`, `media.audio.process`
- `content.strategy.create`, `content.shortform.create`
- `social.youtube.publish`, `social.instagram.publish`, `social.analytics.review`

The same core should support research, planning, creation, editing, review, verification, and delivery across domains. Domain-specific behavior belongs in composable packs and skills; it must not be hard-coded into the shared core.

**Target experience:** install the universal Brain/AI core once, then add or remove project capabilities by action tags. Users can also invent new action tags, generate missing agents/skills/bots, and extend or share capabilities without being limited to the built-in catalog. Task-level tags may activate additional skills and workflows without changing the project's permanent installation.

## 2. Existing assets — reuse, do not duplicate

The following capabilities already exist on `main` and are the canonical starting points:

| Area | Existing owner | Current evidence / boundary |
|---|---|---|
| Shared agent/provider core | `core/`, `providers/`, `registry/providers.json` | Reusable provider-neutral foundation and provider projections |
| Pack installation | `installer/manage.py`, `schemas/pack.schema.json`, `registry/packs.json` | Dependency-aware safe installer with plan/apply and ownership tracking |
| Project templates | `registry/project-templates.json`, `schemas/project-template.schema.json`, `installer/project.py` | Generic/frontend templates available; backend/fullstack and other archetypes still planned |
| Agent and skill routing | `registry/agents.json`, `registry/skills.json`, `registry/capability-routing-policy.json` and Agent Intelligence contracts | Role, skill, model, and compatibility resolution foundations |
| Software engineering | `packs/frontend`, `packs/production-engineering`, `packs/review-loop` | Frontend, backend, QA, security, DevOps, SRE, review and evidence workflows |
| Media production | `packs/media-production`, `skills/media-production` | Production briefs, evidence schemas, FFmpeg/Node/Docker guidance; no general-purpose editor or hosted render runtime |
| Social/content operations | `packs/personal-visibility`, `packs/personal-visibility-os` | Content lifecycle, brand, research, analytics and approval-gated publishing adapter contracts; no connected account or publishing runtime |
| Application architecture | `docs/application-capability-catalog.md`, `docs/application-technology-support-matrix.md`, `skills/application-platform-architecture` | Domain capability catalog and technology/skill discovery |

Do not add another installer, task database, agent orchestrator, pack registry, social publishing system, or media pipeline. The missing layer is a consistent **action-to-capability composition contract** connecting these existing owners.

## 3. Architecture: universal core plus composable domains

Keep the existing ownership boundaries:

1. **Global Brain:** reusable knowledge, standards, action taxonomy, skill/agent metadata, templates, provenance and approved learnings.
2. **Project Brain:** project-specific goals, source-of-truth documents, domain language, design references, decisions, assets index and constraints. Private project data stays in the project scope.
3. **Engineering OS:** task lifecycle, scheduling, dependency graph, approvals, ownership leases, execution state and evidence. It remains the authority for task state.
4. **Capability distribution:** versioned packs, skills, workflows, templates and provider projections distributed by this repository and installed by the existing installer.
5. **Execution providers and workers:** Claude, Codex, Cursor, Gemini, Grok and future compatible runtimes. Provider-specific configuration is an adapter, not the action taxonomy.

A project may combine several domains. For example, a creator business can have web design, video production, social content and a web application. A full-stack product may combine frontend, backend, database, DevOps and QA. These are compositions, not new monolithic packs.

### 3.1 Capability layers

- **Core:** project bootstrap, identity/permissions, memory boundaries, task contracts, approvals, audit, evidence, provider-neutral agent contracts.
- **Domain packs:** software engineering, web/design, media production, content strategy, social operations, research, documentation, business operations.
- **Specialist skills:** focused procedures such as React engineering, Laravel database performance, FFmpeg frame extraction, accessibility review or short-form editing.
- **Project profile:** selected domains, stack, providers, tools, constraints, required quality gates and installed pack versions.
- **Task action set:** temporary actions selected for one deliverable; should not silently mutate the permanent project profile.

## 4. Action-tag contract

Action tags are stable machine-readable identifiers for **what outcome is requested**. They are not agent roles, model names, tool names, technologies, or free-form keywords.

### 4.1 Canonical naming

Use lowercase, dot-separated identifiers with a stable namespace:

`<domain>.<capability>.<verb>`

Examples:

- `software.frontend.build`
- `software.backend.build`
- `software.fullstack.deliver`
- `web.design.create`
- `web.design.audit`
- `web.site.build`
- `media.video.edit`
- `media.video.short.create`
- `media.audio.process`
- `content.strategy.create`
- `content.shortform.create`
- `social.youtube.publish`
- `social.instagram.publish`
- `social.analytics.review`
- `research.source.synthesize`
- `docs.technical.create`

The examples are proposed identifiers, not a claim that every corresponding runtime is implemented.

### 4.2 Keep action tags separate from qualifiers

An action says what to do. Other typed fields constrain how to do it:

| Field | Example | Purpose |
|---|---|---|
| `actions` | `media.video.short.create` | Requested outcome |
| `domains` | `media`, `social` | Broad project ownership |
| `platforms` | `youtube`, `instagram` | Destination or integration target |
| `artifacts` | `vertical-video`, `reel`, `landing-page` | Expected output |
| `stack` | `react`, `nextjs`, `laravel`, `ffmpeg` | Technology constraints |
| `constraints` | `offline-first`, `rtl`, `brand-safe` | Quality and operating constraints |
| `risk` | `external-write`, `paid-generation`, `production-deploy` | Approval and safety classification |

Do not encode every platform, language, file type, or quality attribute as a new action. Qualifiers should have their own controlled vocabularies and validation.

### 4.3 Action definition record

The future action registry should define each action with a versioned record similar to:

```json
{
  "id": "media.video.short.create",
  "version": "1.0.0",
  "status": "proposed",
  "description": "Plan and produce a short-form vertical video asset.",
  "domain": "media",
  "required_inputs": ["production_brief", "source_assets"],
  "optional_inputs": ["brand_profile", "caption", "music_license_evidence"],
  "capabilities": ["media.asset-inspection", "media.timeline-editing", "media.render"],
  "packs": ["media-production"],
  "skills": ["media-production"],
  "roles": ["producer", "editor", "quality-reviewer"],
  "workflows": ["brief-to-edit", "render-and-verify"],
  "tool_requirements": ["ffmpeg"],
  "outputs": ["video-file", "run-evidence"],
  "verification": ["media-probe", "duration-check", "aspect-ratio-check", "audio-check"],
  "approval_gates": ["asset-rights-review", "final-export-approval"],
  "provider_constraints": [],
  "risk": ["asset-rights", "paid-generation"],
  "dependencies": []
}
```

This is an illustrative contract. The implementation must define and validate the actual JSON Schema, identifiers, enums, dependency semantics and compatibility policy before activating records. An action may reference only registered packs, skills, agents, workflows and tools. Missing dependencies must produce an actionable error, not be silently ignored.

### 4.4 Open-ended, user-extensible action catalog

The action catalog must be **extensible by design, not a closed list of approved domains**. The initial taxonomy is a starter vocabulary and discoverability aid, never a ceiling on what Brain/AI can do.

Users and projects must be able to:

- Define new action IDs under personal, organization, project or published namespaces.
- Add a new domain or capability without changing the universal core or waiting for a repository release.
- Create aliases and natural-language descriptions (for example, "make a Grok bot for explainer reels") that resolve to canonical IDs.
- Import an action definition from a trusted pack, URL, repository or local file after inspection.
- Fork, extend, override or deprecate an action while preserving provenance and compatibility.
- Compose existing actions into reusable bundles, and publish/share those bundles independently.
- Keep private actions and definitions local; optionally publish sanitized reusable definitions to Global Brain or a shared catalog.

A namespace is an ownership and collision boundary, not a product-domain restriction. For example, `sohrab.creator.explainer-video`, `team.marketing.campaign-launch`, or `project-x.customer-demo.prepare` may coexist with built-in `media.video.short.create`. Custom identifiers must be validated for syntax, ownership, collisions and version compatibility, but must not be rejected merely because their domain is new.

Support a registry precedence model such as built-in → organization → personal → project, with explicit override rules and visible source/provenance. Resolution must never silently replace a higher-trust definition with an untrusted imported one. Users can choose whether an action is local-only, shared with a team, or contributed upstream.

### 4.5 An action can install, create or improve capabilities

An action is not limited to selecting an already-existing pack. It may request one or more lifecycle operations:

- **Install:** fetch and install an existing skill, agent, bot definition, workflow, pack, template or adapter.
- **Generate:** create a new skill, specialist agent, provider-native bot, workflow, pack or tool adapter when no suitable artifact exists.
- **Configure:** set project-specific instructions, model/provider preferences, tools, knowledge sources, permissions and verification rules.
- **Extend:** modify an installed artifact through a versioned, reviewable change rather than creating a duplicate.
- **Update:** upgrade an artifact and its dependencies with a compatibility and rollback plan.
- **Remove:** deactivate or uninstall an artifact with ownership checks and an impact plan; never delete user data implicitly.
- **Export / publish:** produce a portable artifact or provider-specific projection, subject to the target platform's supported format and user approval.

These operations must be explicit in the plan. For example, `install frontend development` should resolve and install the existing frontend pack and required skills. `create a dedicated frontend agent` should generate an agent contract and provider projections if none exists. `build me a Grok bot for explainer reels` should generate a standalone bot package and, where supported, a Grok-specific configuration/export. The system must not pretend that writing a bot definition automatically creates or publishes a bot in an external account.

### 4.6 Capability artifact types

Use a shared artifact contract and type-specific schemas rather than forcing everything into the skill format:

| Artifact type | What it represents | Example |
|---|---|---|
| `action` | User-facing intent and lifecycle request | `sohrab.creator.explainer-video` |
| `skill` | Reusable procedural knowledge | Short-form video editing skill |
| `agent` | Role, instructions, tools, inputs/outputs and boundaries | Frontend implementation agent |
| `bot` | Persistent assistant persona/configuration for a provider or host | Grok explainer-video bot |
| `workflow` | Ordered or dependency-based multi-step process | Research → script → voice → edit → QA |
| `pack` | Installable collection of compatible artifacts | Creator studio pack |
| `template` | Project/workspace starter | Full-stack application template |
| `tool-adapter` | Integration contract for an external executable/API | FFmpeg, Figma or social API adapter |
| `knowledge-source` | Governed reference material and retrieval configuration | Brand guide and approved content library |
| `evaluation` | Golden cases and quality gates | Reel quality evaluation set |

An action may install or generate any combination of these types. Artifact metadata must include owner, version, license, source/provenance, compatible hosts/providers, dependencies, permissions, required secrets (names only, never values), installation destinations, update policy, tests and rollback instructions.

### 4.7 Provider-native bots and portable agent definitions

Treat a bot as a first-class deliverable. A provider-neutral bot specification should contain:

- Name, purpose, audience and concise description.
- System instructions/persona and task boundaries.
- Supported action IDs and example user requests.
- Input/output contracts and expected deliverable formats.
- Knowledge files or retrieval sources, with source permissions and refresh policy.
- Tools/actions it may call, network access and allowed write scopes.
- Model/provider preference and fallback policy, without embedding credentials.
- Safety rules, approval gates and disallowed operations.
- Conversation starters or invocation examples.
- Golden test prompts, expected behaviors and failure cases.
- Version, author, license, provenance and changelog.

Then generate provider-specific projections only for hosts that support the required features. Targets may include Grok custom bots, Claude agents/projects, GPTs, Gemini Gems, Codex/CLI agent configurations, IDE agents, or Brain's own runtime. These are **different deployment targets**, not interchangeable formats. The adapter must report unsupported features and preserve a canonical source definition so the bot can be regenerated for another host.

For example, the user-facing request:

> Makes short explainer videos, reels and carousels end to end: research, script, voiceover, coded motion graphics, edit, QA and delivery. For creators who want polished short-form content without editing them themselves.

should be translated into a bot/action package with a production brief intake, research and source verification, script and storyboard generation, voice/asset rights checks, motion-graphics implementation, edit/render pipeline, platform variants, QA checklist, delivery manifest and approval gates. It should be possible to install this as a dedicated bot, invoke its workflow from a project action tag, or reuse its skills in another agent. The phrase is a product description, not proof that the target provider supports all those capabilities natively.

### 4.8 User-facing interaction and CLI examples

The eventual interface should support natural language and explicit commands. Illustrative commands (not implemented by this documentation):

```bash
# Install a known capability into the current project
brain add action software.frontend.build

# Add multiple capabilities; resolver computes shared dependencies once
brain add action software.frontend.build software.backend.build

# Create an action and its missing artifacts from a plain-language brief
brain action create "sohrab.creator.explainer-video" --from-brief ./explainer-bot-brief.md

# Generate a dedicated agent or provider-native bot
brain agent create frontend-engineer --actions software.frontend.build
brain bot create explainer-reels --provider grok --action sohrab.creator.explainer-video

# Install a bot/skill/pack by action or artifact identifier
brain add bot explainer-reels
brain add skill media-production
brain add pack frontend

# Preview, update, export or remove safely
brain plan add action sohrab.creator.explainer-video
brain update bot explainer-reels
brain export bot explainer-reels --target claude
brain remove action software.frontend.build --plan
```

The exact CLI syntax is a design example. Future implementation must align with the existing CLI conventions and avoid introducing a competing command framework.

## 5. Composition and resolution algorithm

The future resolver should accept a project profile and a task request, then produce an explainable, deterministic plan.

1. **Understand intent:** extract requested outcomes and ask for only essential missing inputs.
2. **Normalize tags:** map natural language to canonical action IDs; preserve the user's original request and show the normalized interpretation.
3. **Inspect the target:** detect repository/project type, existing stack, installed packs, provider capabilities, assets, design system, permissions and verification commands. Do not assume a blank project.
4. **Resolve capabilities:** expand each action to its required capabilities, packs, skills, roles, workflows, tool requirements and verification gates.
5. **Resolve dependencies:** compute a deterministic dependency closure; reject cycles, unknown IDs, incompatible versions and unsupported provider/tool combinations.
6. **Minimize installation:** select the smallest compatible set. Reuse installed versions; do not install every skill or pack in the registry.
7. **Separate plan from apply:** show additions, removals, versions, file destinations, external dependencies, permissions, cost implications and conflicts. Apply only after explicit approval.
8. **Execute through Engineering OS:** create tasks with input/output contracts, dependencies and non-overlapping file/asset ownership. Parallelize only independent work.
9. **Verify outputs:** run the action-specific quality gates and record exact tool versions, commands, exit codes, artifact hashes, reviewer decisions and unresolved issues.
10. **Request approval for external effects:** publication, account writes, paid generation, data deletion, production deployment, permission changes and irreversible operations require a human decision bound to the exact action payload.
11. **Learn safely:** propose reusable learnings with provenance; promote to Global Brain only after sanitization and review.

### 5.1 Project-level versus task-level activation

- Project-level actions determine persistent capabilities and project profile.
- Task-level actions select temporary workflows and specialist skills from already available or explicitly approved capabilities.
- A task must not install a new tool, plugin, MCP server, dependency or pack without an installation plan and approval.
- Removing an action tag must not automatically delete files or data. Removal requires an impact plan and ownership/rollback checks.

### 5.2 Example resolution

A project profile may contain:

```yaml
project:
  domains: [software, web-design, media, social]
  actions:
    - software.fullstack.deliver
    - web.design.create
    - media.video.short.create
    - social.youtube.publish
    - social.instagram.publish
  stack:
    frontend: [react, nextjs]
    backend: [nodejs, typescript]
    media: [ffmpeg]
  constraints: [human-approval-before-publish, private-assets]
```

A specific task such as “create three vertical clips from this approved source video and prepare Instagram/YouTube captions” should resolve only the media short-form workflow, relevant editorial/content skills, platform-specific metadata checks, and approval-gated publishing preparation. It should not load React, backend, database or deployment agents merely because the project also contains software capabilities.

A “build the account dashboard” task in the same project should resolve the frontend/backend/API/database/QA capabilities required by the inspected application and should not load FFmpeg or social publishing.

## 6. Domain coverage and honest support levels

The repository should expose one discoverable catalog across domains while distinguishing documented guidance from verified execution support.

| Domain | Existing reusable support | Gaps to implement when justified |
|---|---|---|
| Frontend software | React/Next.js/Nx skills and frontend pack | Broader framework-specific starter generation and target-version verification |
| Backend software | Backend stack, Hono/Bun, NestJS/BullMQ, PHP/Laravel/Yii2/Phalcon and Go guidance | General backend pack/template, generated service profiles and cross-language conformance |
| Full-stack / monorepo | Existing frontend plus Production Engineering roles and project-template roadmap | Composition of frontend/backend/database/API/QA packs and verified end-to-end starter |
| Web design | Design-first workflow and frontend design guidance in the skill/plugin catalog | Dedicated design-system, visual-reference, UX research, accessibility and design QA action mappings; no claim of a design tool runtime |
| Video/audio production | Media Production pack and skill; Node.js/FFmpeg/Docker execution guidance | Verified editing/render adapters, timeline project integrations, transcription/voice tools and asset management; optional integrations must remain optional |
| Short-form content | Media production plus Personal Visibility content lifecycle | Explicit vertical-video, caption/subtitle, hook/storyboard, platform export and repurposing workflows with quality fixtures |
| YouTube/Instagram operations | Personal Visibility packs, social schemas, analytics and publishing approval contracts | Official/authorized API adapters, account connection, live analytics and publishing runtime; never imply these are installed |
| Research and documentation | Existing Brain ingestion, source/provenance and technical documentation workflows | Unified action definitions and reusable output-quality evaluations |

### 6.1 Language and technology compatibility

Use [`registry/language-support-matrix.json`](../registry/language-support-matrix.json) and [`docs/application-technology-support-matrix.md`](application-technology-support-matrix.md) as the current evidence source. Registered guidance includes JavaScript/TypeScript/Node.js, Bun/Hono, NestJS, React/Next.js/Nx, PHP (Laravel, Yii2, Phalcon), Go, AngularJS 1.x, Python, Java, C#/.NET, Swift/iOS, Dart/Flutter, data/ML and DevOps. PostgreSQL, MySQL, Redis, RabbitMQ/AMQP, gRPC/Protobuf, Docker/Compose, CI/CD and observability are represented at varying maturity levels.

This is not equivalent to a verified starter or runtime for every language. Kotlin, Rust, Ruby and Elixir remain candidates. A registered skill is not target verification. The resolver must return the actual support state and never promote “documented” to “verified.”

### 6.2 Design and media tool integration

Keep tool integrations behind explicit adapters and capability declarations:

- Design: existing design system, Figma or other authorized design source, browser automation, image generation, accessibility and visual regression tools.
- Media: FFmpeg, media probing, frame extraction, timeline/render pipeline, optional transcription/TTS and optional GPU workloads.
- Social: official platform APIs or explicitly authorized integrations, analytics ingestion and publishing adapters.

Do not install all tools globally. Check license, platform terms, privacy, data retention, network access, resource limits, credentials, cost, provider compatibility and whether the target environment can actually execute the tool. A tool mentioned in a document or manifest is not proof of installation or availability.

## 7. Agent roles and workflow contracts

Actions resolve to specialist roles, but roles remain reusable across actions. Example role families:

- **Universal:** advisor, planner, coordinator, researcher, implementer, independent reviewer, verifier, documentation steward.
- **Software:** product analyst, architect, frontend engineer, backend engineer, database engineer, QA engineer, security engineer, DevOps engineer, SRE.
- **Design:** UX researcher, product designer, visual designer, design-system steward, accessibility reviewer.
- **Media:** producer, scriptwriter, storyboard artist, video editor, motion designer, audio editor, media QA.
- **Content/social:** brand strategist, content researcher, content creator, editor/fact-checker, platform specialist, analytics reviewer.

Do not instantiate every role for every task. The action definition selects the smallest team, defines file/asset ownership and task dependencies, and names an independent reviewer where risk warrants one. Keep provider/model selection in the existing model-routing policy; action tags must not hard-code a model.

## 8. Safety, rights and governance

- Never upload private project assets or account exports to Global Brain by default.
- Keep API keys, OAuth tokens, private media, customer data and platform account identifiers out of this public template repository.
- Respect copyright, licenses and rights for footage, music, images, fonts, datasets, generated assets and voices. Voice cloning requires explicit permission.
- Use isolated, resource-limited media workers for untrusted files; disable unnecessary network egress and bound CPU, memory, duration and output size.
- Require explicit approval for external publishing, messages, paid generation, purchases, account changes, destructive edits and production deployment.
- Publishing approvals must bind to the exact content, destination, account, schedule and payload hash. A later content edit invalidates the approval.
- Social automation must use official/authorized APIs and platform-compliant behavior. No unsolicited bulk DMs, fake engagement, impersonation or evasion.
- Maintain provenance for source materials and generated outputs. Record licenses/permissions and human review.
- Keep the user's normal local development workflow usable. AI workers must not take over local ports, mutate developer environment settings, or block local SSO and test flows.

## 9. Implementation roadmap for future agents

Do not implement the whole AI OS in one change. Reconcile each phase against current main, open PRs, schemas, registries and tests first.

| Phase | Deliverable | Proposed owner | Acceptance evidence |
|---|---|---|---|
| A0 — Reconcile | Map current action-like registries, packs, skills, templates, schemas, open PRs and existing installers | Repository analyst | No duplicate registry or pack; ownership and gaps documented |
| A1 — Extensible action taxonomy | Built-in and user-defined namespaces, aliases, custom domains, bundles, registry precedence, lifecycle and deprecation policy | Global Brain / Agent Intelligence | Users can add private/team/project actions without core changes; collision, provenance and override tests |
| A2 — Action and artifact schemas | Versioned schemas for actions, skills, agents, bots, workflows, packs, templates, tool adapters, knowledge sources and evaluations | Agent Intelligence | Schema validation, artifact compatibility, provenance, permission and dependency-cycle tests |
| A3 — Resolver | Read-only CLI/API that accepts project/task actions and emits an explainable composition plan | Existing project-template/installer owner | Deterministic plan, minimal dependency closure, conflict/unknown handling, no writes in plan mode |
| A4 — Project profile integration | Extend the existing project-template/project profile contracts with optional action sets and resolved capability lock | Project template engine | Backward-compatible migration, schema fixtures, stable lockfile and round-trip tests |
| A5 — Safe apply/update/remove | Extend the existing safe installer for resolved packs and projections; preserve user-owned files and existing CLI behavior | Installer | Dry-run/apply/update/remove tests, backups, rollback, idempotency, symlink/path safety |
| A6 — Domain action mappings | Map any user-selected work domain to existing or newly generated artifacts; initial examples cover software, design, media, social and research | Domain pack owners | New domains can be added without core code changes; each action has I/O and verification contracts |
| A7 — Artifact generation and provider projections | Generate, validate, version and export agents, skills and provider-native bots (including Grok where supported) from canonical definitions | Agent Intelligence / provider adapters | Golden tests; target capability matrix; unsupported features reported; no false claim of external publication |
| A8 — Tool readiness, evaluations and adoption | Detect tools/licenses/permissions; evaluate intent resolution, artifact generation and cross-provider exports | QA / Agent Intelligence | Deterministic tests, provider smoke tests, safety regression suite and documented support matrix |

**Sequencing gate:** A1–A2 must be approved before A3. A3 must be read-only and deterministic before installer changes in A5. A5 must pass fresh-project and preconfigured-project regression tests before any action-based install is advertised as available. Artifact generation must emit reviewable source definitions and validation evidence before provider export. Provider projections must not claim external bot creation/publication until a target API or explicit user-side deployment has succeeded.

## 10. Required tests and acceptance criteria

- Every action ID is unique, namespaced, versioned and has a lifecycle state.
- Users can define new private, project, team and shared action namespaces without editing the universal core or waiting for a release.
- The built-in catalog is discoverable starter content, not a closed list of supported domains or job types.
- Actions can install existing artifacts or generate missing skills, agents, bots, workflows, packs, templates and adapters; generated artifacts are validated and versioned.
- A canonical provider-neutral bot definition can be exported to supported targets such as Grok, Claude, GPTs, Gemini or Brain runtime; target-specific limitations are explicit.
- The system distinguishes generating a bot definition from creating/publishing a bot in an external account.
- Users can compose actions into bundles, alias them, fork/extend them, and choose local/team/shared distribution.
- Registry precedence, trust, provenance and override rules prevent untrusted imports from silently replacing trusted definitions.
- Natural-language requests and explicit action IDs both resolve to explainable plans.

- Every referenced pack, skill, agent, workflow, provider and tool exists or is explicitly marked as an optional external dependency.
- Dependency resolution is deterministic, acyclic, minimal and explainable.
- Unknown actions, unsupported versions, missing tools and incompatible providers fail safely with actionable diagnostics.
- Existing `registry/project-templates.json`, `installer/project.py`, `installer/manage.py`, `copy-into.sh` and existing installed project lockfiles remain backward compatible.
- Planning is read-only. Applying or removing capabilities requires explicit approval and records the exact plan.
- Repeated installation is idempotent and never overwrites user-owned files without the existing ownership/backup safeguards.
- Task-level actions do not mutate the persistent project profile.
- Software tasks run the target's actual configured checks; media tasks verify file readability, duration, dimensions/aspect ratio, audio and expected outputs; design tasks include accessibility and visual review; social tasks validate destination-specific metadata and exact-payload approval.
- Evidence distinguishes schema-valid, documented, installed, smoke-tested, target-verified and production-deployed states.
- Independent review checks both correctness and whether unnecessary capabilities/tools were installed.

## 11. Current implementation status

| Item | State |
|---|---|
| Shared provider-neutral AI core | Existing |
| Capability packs and safe pack installer | Existing |
| Project-template registry and bootstrap CLI | Existing, with limited available templates |
| Software frontend/backend specialist guidance | Existing, maturity varies by stack |
| Media Production pack and skill | Existing; execution runtime/adapters are not generally installed |
| Social/content packs and approval contracts | Existing; account and publishing runtime are not installed |
| Cross-domain action-tag taxonomy and resolver | Proposed; not implemented |
| User-defined action namespaces, aliases and bundles | Proposed; not implemented |
| Agent/skill/bot artifact generation and lifecycle | Proposed; not implemented |
| Provider-native bot projections (Grok, Claude, GPTs, Gemini, etc.) | Proposed; not implemented |
| Action registry/schema and project action profile | Proposed; not implemented |
| One-command cross-domain action installation | Proposed; not implemented |
| Unified cross-domain AI OS runtime | Roadmap; not implemented by this documentation |

This document is an implementation specification, not evidence that the planned resolver, custom action installation, agent/skill/bot generator, provider-native bot deployment, tool integrations, media editor, social publisher or universal runtime already exists.


## 12. Make every action discoverable and callable by AI

The action catalog must not stop at helping a human install packs. Every action needs a machine-readable execution contract so a compatible AI host can discover it, understand when to use it, request a plan, invoke it, follow progress, inspect outputs and run verification.

An action is therefore both:
- a capability declaration describing what can be done and what is required; and
- an invocation contract describing how an AI or human can safely request and verify that work.

A Markdown prompt alone is not an executable capability. A provider-specific bot alone is not a portable capability. Canonical action and workflow definitions must remain independent of any one model, provider, bot UI or project type.

### 12.1 Canonical action execution contract

Extend the existing action definition and registry schema (do not create a second registry) with fields for:

- **Identity:** canonical action ID, human-readable name, aliases, namespace owner, version, lifecycle state and provenance.
- **Intent:** purpose, examples, anti-goals, when to use it and when not to use it.
- **Inputs:** JSON-Schema-compatible input contract, required/optional fields, file or URL references, project/workspace context and sensitive-data classification.
- **Outputs:** typed deliverables, artifact locations, metadata, evidence and expected completion state.
- **Composition:** required capabilities, compatible packs/skills/agents/workflows, dependency constraints and optional alternatives.
- **Execution:** required tools/adapters, environment preflight, local/cloud execution preference, supported run modes (interactive, synchronous or asynchronous), resource limits, timeout and retry policy.
- **Permissions:** read/write scopes, allowed filesystem roots, network destinations, account scopes, secret references by name only, and explicit denied operations.
- **Approval:** which plan or exact payload needs approval, who may approve it, and which actions are never autonomous.
- **Verification:** executable checks, expected evidence schema, independent review requirements and failure conditions.
- **Lifecycle:** install, configure, run, inspect, cancel, verify, update, export and (where supported) deploy operations.
- **Compatibility:** minimum core/installer version, provider/host compatibility, tool versions and migration/rollback rules.

The registry should distinguish documented, resolvable, installable, runnable, verified and deployable states. A tag must not be marked runnable merely because its skill or prompt exists.

### 12.2 One domain service, multiple AI interfaces

Expose the same action and workflow services through the interfaces useful to the host. Do not reimplement business logic in every adapter.

| Interface | Responsibility | Example consumer |
|---|---|---|
| CLI | Local discovery, plan, install, run, status and verification | Claude Code, Codex, terminal agents, human |
| MCP server | Discoverable typed tools/resources for AI hosts | ChatGPT Apps, Claude, compatible Grok/IDE clients |
| HTTP API | Authenticated application and orchestration interface | Brain UI, web workbench, approved provider adapters |
| Provider projection | Native instructions, skills, routines, bot/team configuration or importable template | Grok Bot, ChatGPT Dot/Workspace Agent, Claude, Gemini |
| Local/remote worker adapter | Executes tools in a bounded project/workspace environment | FFmpeg, browser, test runner, build tools, design tools |

All interfaces must call the same application/domain services and respect the same authorization, action-plan, audit and evidence rules. MCP tool descriptions are discoverability metadata, not a security boundary. The runtime must enforce identity, project scope, filesystem/network permissions, quotas, approvals and audit logging independently of model instructions.

A small generic tool surface is preferable to one MCP tool per action. Illustrative tool contracts:

| Tool | Purpose |
|---|---|
| brain.action.discover | Search actions by ID, alias, natural-language intent or artifact type |
| brain.action.resolve | Resolve a request against project/workspace evidence and return missing inputs or compatible capabilities |
| brain.action.plan | Produce a read-only, deterministic execution/install plan |
| brain.capability.install | Apply an approved install plan through the existing installer |
| brain.artifact.generate | Generate a versioned skill, agent, bot, workflow, pack or adapter from an approved brief |
| brain.action.run | Start an approved run against a specific project/workspace and plan hash |
| brain.run.status | Return progress, pending decisions, logs summary and current state |
| brain.run.cancel | Request cancellation and report whether it completed |
| brain.action.verify | Run or collect the action's required verification and produce evidence |
| brain.provider.export | Generate a provider-specific projection and compatibility report |
| brain.provider.deploy | Deploy only when a supported target API exists and the user explicitly authorizes it |

Names above are proposed tool identifiers, not implemented tools. Tool schemas must be versioned and validated. Long-running tasks such as rendering a video or building a large application return a durable run ID; they must not hold an AI tool call open indefinitely or report success before the worker and verifier finish.

### 12.3 The AI invocation protocol

A provider or agent should follow this sequence for every action:

1. **Discover:** find the canonical action and read its actual instruction, schema, version and compatibility state. Do not infer behavior from the tag name alone.
2. **Resolve:** inspect the target project/workspace, available files, installed capabilities, provider, tools and permissions. Ask only for essential missing inputs.
3. **Plan:** return the proposed workflow, dependencies, files/assets to be touched, costs, external effects, verification steps and approval gates. Planning is read-only.
4. **Approve:** obtain explicit approval for installation, generated artifacts that will be persisted/shared, paid tools, external writes, publication, destructive changes and production deployment.
5. **Prepare:** install or generate only the minimal missing capabilities, using the existing installer and ownership/rollback rules. Run environment preflight and fail with actionable diagnostics if a required tool is unavailable.
6. **Execute:** create or reuse the authoritative Engineering OS task/run, follow the workflow DAG, keep file/asset ownership explicit and parallelize only independent stages.
7. **Observe:** expose progress, outputs, blockers, retries and pending approvals. Support cancellation and safe recovery.
8. **Verify:** run action-specific automated checks and an independent reviewer where required. Preserve exact commands, tool versions, exit codes, artifact hashes and review findings.
9. **Deliver:** return the actual output files/links, source files where applicable, evidence, known limitations and remaining work.
10. **Promote:** propose reusable improvements with provenance. Do not silently rewrite global skills, action definitions or project instructions from a single run.

The final run state must be explicit, for example: planned, awaiting_approval, queued, running, blocked, failed, cancelled, completed_unverified or verified. A successful model response is not a successful workflow run.

### 12.4 Project and workspace portability

“Any project” must include more than Git repositories. The action runtime should support project adapters for:

- Git repositories and monorepos.
- Ordinary folders/workspaces containing design, video, audio, documents or research assets.
- Cloud workspaces and connected SaaS projects where a supported integration exists.
- Hybrid projects that combine source code, design files, media assets, business documents and external services.

A project adapter supplies a stable project ID, root/scope, available artifact types, access policy, storage adapter, tool availability and verification capabilities. Do not require a Git directory for media/design/content work. Do not assume a cloud agent can access a local path, or that a local worker can access a provider's cloud computer.

Use project-local configuration and lock state to record installed action IDs, versions, sources, resolved dependencies and host projections. Task-level actions remain temporary unless the user approves adding them to the persistent project profile. The installer must preserve existing files and use the repository's existing ownership, backup and rollback guarantees.

### 12.5 Provider adapters: portable source, honest target capability

A canonical action/bot definition should be portable, but its execution is host-dependent. Each provider adapter must publish a capability report instead of claiming universal feature parity.

Use explicit adapter levels:

1. **Instruction export:** produces a host-readable instruction file or setup prompt. It does not execute tools by itself.
2. **Skill/package install:** installs compatible procedural files in a host's skill or project-instruction mechanism.
3. **Tool-connected execution:** exposes the Brain action service through a supported API, MCP app, connector or tool integration.
4. **Native bot projection:** creates or prepares a provider-specific bot/agent configuration, skills, routines and knowledge bundle.
5. **Managed deployment:** creates or updates the target bot and verifies it through a supported target API or a confirmed user-side workflow.

The adapter must report which level is supported, what is manual, which features are missing, what permissions are required and what test proves success. Provider names are not capability evidence. A model API and a provider's persistent bot product are different targets.

#### Provider notes and implementation implications

- **Grok Bot:** official documentation describes durable Bots, focused roles, skills/routines, a primary Bot that coordinates other Bots, shared files/computer and template sharing/import. A template is a copyable configuration, not the creator's computer, credentials or conversation history. The documented sharing flow includes user-side publishing/import steps; do not claim automatic account deployment unless an official supported API is verified. The xAI model API is a separate execution target from the Grok Bot product. References: [Create and manage Bots](https://docs.grok.com/grok-bot/bots), [Skills and routines](https://docs.grok.com/grok-bot/skills-routines-and-automations), [MCP support](https://docs.grok.com/reference/mcp).
- **ChatGPT Dot:** a Dot is a persistent/proactive ChatGPT agent with a cloud computer, connected apps, task progress, scheduled work and optional connected local computer access. With local computer access enabled, it can use local skills and create Work/Codex tasks. Treat it as a host that can consume project instructions, local skills and supported connected apps; do not assume there is a public API to create arbitrary Dots or install an arbitrary bot definition into one. Availability and controls depend on plan, region and workspace. Reference: [Getting started with your dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot).
- **ChatGPT Apps / MCP:** the reusable integration path is a remote, authenticated MCP server or an Apps SDK app exposing Brain's typed action tools. ChatGPT's custom MCP support and write permissions vary by plan/workspace; custom app publication may require an administrator. A local MCP server is not directly reachable from ChatGPT without a supported secure tunnel or hosted endpoint. Test tool discovery, authentication, read/write permissions and confirmation behavior in the actual target workspace. References: [Connecting custom MCP servers](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers), [Apps SDK](https://help.openai.com/en/articles/12515353-building-with-the-apps-sdk).
- **ChatGPT custom GPTs:** do not make this the universal deployment assumption. Creation and publishing availability is changing and depends on account/workspace policy; prefer the reusable MCP/app and Dot/Workspace Agent paths where available. If a target still supports a GPT projection, generate it as an optional export and verify it in the target UI.
- **Claude Code / Codex / IDE agents:** export compatible skills and project instructions, and connect the Brain action tools through supported MCP/CLI interfaces. Keep the canonical action contract outside provider-specific files so one provider's instruction format does not become the source of truth.
- **Other hosts:** add adapters only after documenting the host's supported instruction, skill, tool, memory, scheduling, file, computer and approval capabilities. An unsupported target gets a portable instruction bundle and a clear manual setup guide, not a false “installed” status.

Provider capabilities and product availability are time-sensitive. The adapter matrix must carry a checked date, official documentation links, minimum product/runtime version and a smoke-test result. Re-check these facts before each implementation or release.

### 12.6 AIDA-style specialist bot teams as workflow composition

The supplied [AIDA bot team example](https://aida-bot-team.vercel.app/) demonstrates a useful composition pattern: multiple narrow Bots have explicit responsibilities and anti-jobs, work from shared project references, wait for the correct handoff and show drafts for approval. Examples on the site separate carousel design, asset research, video editing, LinkedIn visuals and PDF formatting. This is a better model for a complex production workflow than a single unbounded “do everything” prompt.

However, do not make every workflow step a separate persistent provider Bot. Choose the lightest reusable unit:

- **Skill:** a repeatable procedure that one agent can execute.
- **Agent:** a role with its own tools, permissions, anti-jobs and output contract.
- **Workflow step:** a bounded stage in a DAG; it may be executed by an existing agent.
- **Persistent Bot:** a long-lived provider-native teammate when it needs durable context, independent responsibility, routines or direct user interaction.
- **Tool adapter:** deterministic access to an editor, renderer, browser, API or local program.

The coordinator should create a separate Bot only when the role benefits from independent context, lifecycle or provider-hosted autonomy. Otherwise, invoke the role as a task-scoped agent/skill. This avoids an expensive, fragmented roster and duplicated memories.

Grok Bot's own guidance reinforces this progression: perform a task once, turn a reliable method into a reusable skill, then add a routine only when recurring or event-driven execution is justified. Test the routine with safe inputs before relying on it; a test run performs real work and may change files or call connected tools. Include stale/no-data behavior, idempotent retries, partial-completion reporting and approval boundaries in the skill/routine definition. References: [Grok Bot skills and routines](https://docs.grok.com/grok-bot/skills-routines-and-automations).

### 12.7 Example: sohrab.creator.explainer-video

The action is a complete, reusable production workflow. Its first version should produce reviewed assets and a delivery package; publishing is a separate action with its own explicit approval.

**User-facing description**

> Makes short explainer videos, reels and carousels end to end: research, script, voiceover, coded motion graphics, edit, QA and delivery. For creators who want polished short-form content without editing them themselves.

**Suggested workflow DAG**

| Stage | Responsibility | Inputs | Outputs / handoff |
|---|---|---|---|
| 1. Brief intake | Producer/coordinator | Goal, audience, language, platform, duration, CTA, brand profile | Approved production brief and acceptance checklist |
| 2. Research | Research agent | Topic, sources, audience questions | Fact-checked research notes, citations, claim confidence and source ledger |
| 3. Script | Scriptwriter/editor | Approved research | Hook, narration, captions, CTA and alternate cuts |
| 4. Storyboard | Storyboard/design agent | Approved script, brand kit | Scene list, visual references, timing and shot plan |
| 5. Asset sourcing | Asset researcher | Storyboard, licensed libraries and supplied assets | Asset manifest with source, license/permission, attribution and usage constraints |
| 6. Voice/audio | Voice/audio specialist | Approved script, permitted voice and pronunciation guide | Voiceover, music/SFX plan and audio evidence |
| 7. Motion graphics | Motion designer/developer | Storyboard, brand tokens, voice track | Editable HTML/Remotion/other project source and rendered scene assets |
| 8. Edit/render | Editor | Approved assets, source timeline and audio | Master render plus platform-specific variants |
| 9. QA | Independent media verifier | Render, brief, platform spec | Probe results, frame samples, subtitle/safe-area/audio checks and defect list |
| 10. Editorial review | Human + reviewer agent | QA-passed preview and sources | Approved final or requested revision |
| 11. Delivery | Producer | Approved output and source files | Video files, project/source, subtitles, thumbnail, caption, citations/licences, QA report and manifest |

The coordinator owns the DAG and task handoffs. The researcher must not rewrite an approved script; the asset researcher must not silently substitute unlicensed material; the editor must not publish; the QA reviewer must not approve its own implementation without an independent check. Each role receives only the context and write access it needs.

**Toolchain is capability-driven, not mandatory:** FFmpeg/ffprobe for media inspection, trimming, compositing and validation; Remotion or HTML/CSS/Canvas for coded motion graphics; Playwright/Chromium for deterministic slide rendering; optional speech-to-text, text-to-speech, image/video generation, Figma and licensed asset search adapters. Preflight detects what is installed and what is available remotely. If a required tool is missing, the plan must offer an install/setup step or a documented alternative; it must not pretend to have rendered a file.

**Required deliverables:** final MP4 variants; editable project/source; SRT/VTT subtitles; thumbnail/cover; approved script/storyboard; caption and platform metadata; source/asset/license ledger; QA evidence; file hashes and delivery manifest. Carousels can be a sibling output workflow sharing the research, script, brand and QA stages rather than forcing every output into a video timeline.

**Human approval gates:** approve the brief/angle, script, any asset or voice requiring rights confirmation, final preview, and any separate publish/schedule operation. A publish action must bind approval to the exact content hash, account, destination, caption, schedule and media file. Any edit after approval invalidates that approval.

### 12.8 Installation and invocation examples

The current action-tag installer work uses @tag aliases that expand to existing packs/skills. Preserve that implementation and extend its registry/schema rather than adding a second installer. For example, the action-tag PR series introduces commands in this form:

    python3 installer/manage.py tags
    python3 installer/manage.py plan /path/to/project @ai-os-core @short-form-social @video-editing
    python3 installer/manage.py install /path/to/project @short-form-social --apply

These commands are implemented on the separate action-tag feature PR branch, not yet part of main at the time of this document update. The exact catalog and available tags must be read from the checked-out revision. The media/design packs may be added by their own dependent PRs.

The future AI-facing interaction should be natural language and should resolve to the same canonical action contract:

    User: Add frontend development to this project.
    AI: Inspect the project, resolve the frontend action, show the pack/skill plan and conflicts.
    User: Approve the install.
    AI: Install through the existing installer, configure the project, and run setup verification.

    User: Build an explainer reel from this brief.
    AI: Resolve sohrab.creator.explainer-video, inspect assets/tools, and show the workflow plan.
    User: Approve the brief and continue.
    AI: Run the research/script/production DAG, request the defined approvals, render, QA and deliver evidence.

The AI must be able to read the action's full instructions and schema at invocation time. Do not rely on the model remembering a prior conversation or a Bot's private memory as the only source of truth.

### 12.9 Acceptance tests for AI-callable and cross-provider actions

- A generic AI client can discover an action, fetch its full instruction/schema and determine whether it is installable/runnable on the current host.
- The same action request resolves to the same canonical action ID and compatible workflow across CLI, MCP and HTTP adapters.
- Natural-language aliases and explicit action IDs resolve consistently; unknown custom IDs produce a useful create/import path rather than a hard-coded domain rejection.
- Plan is read-only; run requires a valid approved plan and scoped project identity.
- Every run returns a durable run ID, progress/status, output references and evidence; long-running work supports cancellation, bounded retry and recovery.
- Runtime authorization rejects out-of-scope paths, unapproved network destinations, missing permissions and unauthorized external writes even if the AI prompt asks otherwise.
- Provider adapters report instruction-only, skill-install, tool-connected, native-bot and managed-deployment levels separately.
- A generated Grok Bot template is tested by importing it into a real eligible Grok Bot account and checking its instructions/skills/routines; the import is not counted as successful from a generated Markdown file alone.
- A ChatGPT Dot integration is tested with the actual connected app/local skill and account permissions; a generic MCP server being online does not prove a Dot can access it.
- Provider export tests verify secret stripping, private path removal, unsupported-feature reporting, version metadata and reproducibility from the canonical definition.
- The explainer-video golden task verifies every expected output exists, is readable, matches the approved brief/platform profile and has corresponding QA evidence. A failed stage blocks final delivery.
- No publish/schedule operation runs without an approval bound to the exact payload and destination.

### 12.10 Roadmap additions and repository reconciliation

Add these implementation milestones to A2–A8 rather than creating a parallel orchestration project:

- **A2:** include invocation, permission, run-state, input/output and evidence contracts in the existing action/artifact schemas.
- **A3:** implement read-only resolve/plan plus the generic discover/resolve/plan/status API/MCP contracts. Reuse the Engineering OS task/run owner for durable execution state.
- **A5:** connect approved action plans to the existing safe installer and project/workspace adapters.
- **A7:** implement provider projections at the adapter levels above, starting with export/skill installation and then supported tool-connected/native-bot targets.
- **A8:** add host conformance tests, provider smoke tests and cross-provider golden tasks. Track each provider's checked date and evidence.

Do not create a second task database, scheduler, memory system, queue, installer, provider router or capability catalog. The current action-tag feature work is being developed separately:

- [PR #262 — action-tag registry and installer expansion](https://github.com/Sohrabnazari/ai/pull/262)
- [PR #263 — Python capability evidence](https://github.com/Sohrabnazari/ai/pull/263)
- [PR #264 — design-system capability pack](https://github.com/Sohrabnazari/ai/pull/264)
- [PR #265 — media-shorts and video-editing packs](https://github.com/Sohrabnazari/ai/pull/265)

At the time of this update these PRs are open and not merged. #263–#265 depend on the action-tag foundation in #262. Reconcile their actual merged state and resulting schemas before implementing A2/A3/A5. The dotted canonical IDs in this proposal and the current @web-frontend / @short-form-social install aliases must be connected by explicit registry aliases; do not create competing tag registries.

The existing [Agent Intelligence workflow contracts](https://github.com/Sohrabnazari/ai/tree/main/packs/agent-intelligence) and [Engineering OS task lifecycle](https://github.com/Sohrabnazari/ai/tree/main/core) remain the owners for agent contracts and execution state. The action resolver composes them; it does not replace them.
