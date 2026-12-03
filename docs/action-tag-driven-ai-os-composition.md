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

Use `docs/application-technology-support-matrix.md` as the current evidence source. The reusable guidance currently covers JavaScript/TypeScript/Node.js, Bun, PHP, Go and partial Python tooling; framework guidance includes React, Next.js, Nx, NestJS, Hono, Laravel, Yii2, Phalcon and legacy AngularJS. PostgreSQL, MySQL, Redis, RabbitMQ/AMQP, gRPC/Protobuf, Docker/Compose, CI/CD and observability are represented at varying maturity levels.

This is not equivalent to a verified starter or runtime for every language. Python web frameworks, Java/Kotlin, C#/.NET, Rust and other stacks remain candidates until a real profile, compatibility baseline, example and conformance evidence exist. The resolver must return the actual support state and never promote “documented” to “verified.”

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
