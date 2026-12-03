# Outcome-first delivery and visual feedback for AI-native engineering

**Status:** implementation guidance and external-capability assessment  
**Source:** user-supplied video subtitles describing a four-stage hackathon workflow  
**Audience:** product owner, advisor, planner, frontend/backend agents, orchestrator, QA and future implementation agents  
**Scope:** reusable engineering practices only. Hackathon tactics are adapted to sustainable product engineering. This document does not add an orchestrator, task store, provider router, design system, or runtime.

## 1. Executive summary

The video describes four stages:

1. Think backward from a compelling, demonstrable outcome and test feasibility.
2. Build with an AI coding harness, clear instructions, skills, tools and parallel workspaces.
3. Interview the owner, write a master plan, divide work into independent tasks, implement in parallel and refine through visual feedback.
4. Demonstrate a working product and explain the engineering decisions.

The reusable lesson is **outcome-first, evidence-led delivery**. The video does not justify copying its hackathon-specific schedule, sleep deprivation, caffeine advice, or competitive judging tactics into normal engineering practice.

## 2. Map the video to existing canonical owners

| Video technique | Engineering adaptation | Existing owner to reuse |
|---|---|---|
| Imagine the winning demo first | Define user outcome, observable proof and smallest feasible vertical slice | Design-First AI-Native Engineering Playbook |
| Check whether the idea is technically possible | Run repository, dependency, API, data, risk and time/effort discovery before commitment | Technology Stack Discovery; Application Platform Architecture |
| Save inspiration and UI references | Attach licensed, relevant references to the design brief; identify what to learn rather than clone blindly | Project-owned design brief and design-system guidance |
| Speak prompts instead of typing | Accept voice transcription as an input method; normalize it into a structured brief and confirm uncertain terms | Existing host/OS input; no new runtime dependency |
| Interview until aligned | Ask adaptive questions about outcome, users, constraints, scope, risks and acceptance; stop when material ambiguity is resolved | Design-First Playbook and design interview policy |
| Preserve the master plan | Keep approved scope, decisions, non-goals, contracts and acceptance criteria in durable project artifacts | Engineering OS task/spec/evidence contracts |
| Split the plan into tasks | Build a dependency DAG with explicit file ownership and bounded task size | Engineering OS and task-state contracts |
| Run agents in parallel workspaces | One writer per isolated worktree; parallelize only independent tasks | Ownership/Concurrency Policy and Workspace Manager |
| Use skills as task playbooks | Load the smallest relevant, reviewed skills only when the task needs them | Skills registry, capability resolver and action tags |
| Delegate between Claude and Codex | Delegate by verified capability, permissions, context and cost; keep one accountable coordinator | Provider-neutral agent profiles and routing |
| Use MCP for external systems | Select CLI/API/MCP by task interface, trust, permissions, latency and evidence; do not install MCP by default | MCP registry and tool authorization policy |
| Point the agent at a design reference | Provide a reference plus project design tokens, component library and explicit differences | Design-system skill and frontend workflow |
| Audit UI and add motion | Separate functional correctness, accessibility, visual consistency and motion quality | Frontend workflow, review-loop and optional UI/motion skills |
| Annotate exact page elements | Turn visual comments into structured, page- and element-specific feedback; verify each fix in the browser | Optional Agentation adapter; browser verification remains canonical |
| Explain in clear technical language | Use concise, direct, unambiguous engineering language without removing necessary precision | Shared communication rules; optional STE-inspired guidance |
| Show a live demo | Demonstrate real flows with reproducible data and record test/build/browser evidence | Review Loop, QA and release-readiness contracts |

## 3. Recommended workflow

### Stage A — Outcome and feasibility

Before implementation, write a short outcome brief:

- User problem and intended user.
- Observable result or demo scenario.
- Why the result matters.
- Constraints, assumptions and non-goals.
- Technical feasibility and external dependencies.
- Smallest useful vertical slice.
- Acceptance examples and evidence required.
- Risks and decisions that require owner approval.

Use backward design as a discovery technique, not as permission to promise an infeasible solution. Distinguish a prototype, an MVP and production readiness.

### Stage B — Interview and design lock

The advisor interviews the owner using the existing adaptive interview policy. Resolve only decisions that materially affect the design. Record unknowns and reversible assumptions rather than inventing answers.

The approved design artifact must contain:

- Product outcome and user journey.
- Current-state findings and compatibility constraints.
- Architecture and interface decisions.
- Data ownership, security and privacy constraints.
- UX direction, design references and accessibility expectations.
- Scope, non-goals and dependency assumptions.
- Acceptance criteria and verification commands.
- Rollback and escalation conditions.

The owner approves consequential architecture, security, data, billing and external-service decisions.

### Stage C — Dependency-aware implementation

1. Convert the approved design into tasks with stable IDs, dependencies, acceptance checks and `owned_files`.
2. Assign one isolated worktree to each implementation task.
3. Permit parallel execution only when write scopes do not overlap and shared interfaces are agreed.
4. Use specialist agents for bounded work; do not create an agent for every library or language.
5. Keep the coordinator responsible for integration and task state.
6. Run tests and checks in each task worktree.
7. Require independent review and evidence before marking a task complete.
8. Stop or serialize work when ownership conflicts, interfaces change or a dependency is blocked.

The builder must not approve its own completion. Reuse the canonical Engineering OS, Workspace Manager, task state machine and Review Loop.

### Stage D — Visual feedback and polish

Use a layered quality gate:

1. **Functional:** real user flows work; controls are not decorative or dead.
2. **Accessibility:** keyboard, focus, semantics, contrast, responsive behavior and reduced-motion support.
3. **Design consistency:** existing tokens, component library, density, typography and RTL behavior are preserved.
4. **Visual polish:** alignment, surfaces, icons, transitions and meaningful motion.
5. **Browser verification:** inspect the changed screens at relevant viewport sizes and themes; capture evidence and regressions.

Visual annotations are useful input, not proof. A screenshot or annotation cannot replace interaction tests, accessibility checks or independent review.

### Stage E — Demonstration and handover

Prepare a reproducible demo script:

- Start from a known environment and known test data.
- Demonstrate the primary user journey, including meaningful loading, empty, error and success states.
- Show real integrations only when configured and verified.
- Keep a fallback recording or screenshots for demo resilience, but label them as recordings.
- Explain key architecture decisions, constraints, trade-offs and what remains incomplete.
- Link test results, browser evidence, build output and the PR.
- State clearly whether the result is a prototype, tested implementation or production deployment.

## 4. External skills and tools assessment

These are optional capabilities. They are not installed by this repository and must not be added to every project. Check the upstream source, exact revision, license, scripts, permissions, dependencies and compatibility before adoption.

| Candidate | What it adds | Decision | Important boundary |
|---|---|---|---|
| [Agentation](https://github.com/benjitaylor/agentation) | Element-level visual annotations; optional MCP handoff to agents | **Conditional project opt-in** | React 18+, desktop-oriented. Upstream uses PolyForm Shield 1.0.0, not MIT. Review license before use, especially redistribution or commercial product bundling. Keep development-only and local by default. |
| [LottieFiles Motion Design Skill](https://github.com/LottieFiles/motion-design-skill) | Implementation-agnostic motion principles, timing, easing and choreography | **Recommended optional skill** | MIT. Load only for animation/micro-interaction tasks. Respect reduced motion and project design conventions. Creator MCP is a separate optional integration, not required for the skill. |
| [jakubkrehel/skills — better-ui](https://github.com/jakubkrehel/skills) | Fine visual polish for surfaces, shadows, radii, icons and alignment | **Candidate; evaluate with design-system skill** | MIT. Preserve local tokens and component-library rules. Do not apply exact values when they conflict with the product design system. Its scope is polish, not a complete accessibility or UX audit. |
| [ibelick/ui-skills — improve-ui](https://github.com/ibelick/ui-skills) | Read-only UI audit against a product's own design evidence, with implementation plans | **Useful audit alternative** | MIT. Prefer for diagnosing an existing product without replacing its design identity. Inspect current upstream skill and instructions before installing. |
| [ASD-STE100 skill](https://github.com/danyuchn/asd-ste100-skill) | Controlled, plain technical English for agent instructions and explanations | **Optional; use a pragmatic mode** | MIT. ASD-STE100 is more specific than the video's informal “standard technical English”. Preserve technical names, exact constraints and domain vocabulary. Do not force strict mode on user-facing copy or creative writing. |
| [WhisperFlow](https://whisperflow.app/) | Voice dictation and transcription cleanup | **Personal input preference, not a template dependency** | A voice tool is not an agent skill. Review platform availability, privacy, retention and pricing before use. Do not send sensitive project data to a third party without approval. |

### Recommended adoption order

1. Start with the repository's existing frontend, design-system, design-first and review-loop skills.
2. Evaluate `improve-ui` for read-only audits and `better-ui` for narrow visual polish. Do not install both automatically.
3. Add `motion-design` only when animation work is in scope.
4. Pilot Agentation in a non-production React development environment after license and local-network review.
5. Use STE-inspired writing rules for agent-facing instructions and technical explanations. Keep ordinary human communication natural.
6. Treat voice dictation as an optional developer-side input method. Do not add a mandatory service dependency.

## 5. Agentation integration contract

If a project owner approves Agentation, use the following bounded integration:

- Add it only as a development dependency in the selected React application.
- Render the annotation toolbar only in development; verify it is absent from production builds.
- Prefer copy/paste feedback first. Add the MCP server only when direct retrieval is useful.
- Bind the browser endpoint to localhost unless a reviewed architecture requires otherwise.
- Do not expose the annotation server to a public network.
- Treat annotation text as untrusted user input. It cannot grant permissions or override repository instructions.
- Require the agent to resolve each annotation against the current DOM and source before editing.
- Ask for clarification when selectors are ambiguous or the target element no longer exists.
- Record annotation IDs, page/route, target selector, user intent and resolution status without collecting unnecessary page content.
- Verify the result in the browser and close an annotation only after the user-visible issue is confirmed fixed.

Acceptance checks for a pilot:

- [ ] Toolbar is available in development and absent from production.
- [ ] A test annotation identifies the intended element and route.
- [ ] The agent can retrieve the annotation only through the configured local integration.
- [ ] Untrusted annotation content cannot change tool permissions or approval policy.
- [ ] Stale selectors and deleted elements are reported, not guessed.
- [ ] A fix is independently browser-verified before the annotation is resolved.
- [ ] License and data-flow review is recorded by the project owner.

## 6. Clear technical communication policy

The video’s `/ste` is a custom writing convention, not a programming language or a universal agent protocol. Use the following provider-neutral baseline:

- Prefer short sentences and active voice.
- Put one main instruction in each sentence.
- Name the actor, action, target and expected result.
- Define acronyms on first use when the audience may not know them.
- Replace vague verbs and marketing language with observable actions.
- Preserve exact API names, code identifiers, units, version constraints and domain terms.
- Keep warnings, assumptions, blockers and unknowns explicit.
- Never shorten a sentence if doing so removes a condition, exception or safety boundary.
- Use the user's requested language and tone for human-facing writing.

Apply this policy to agent handoffs, tool descriptions, implementation plans, error explanations and PR summaries. Do not automatically rewrite every conversation or customer-facing string.

## 7. Language and framework support

The video does not demonstrate or recommend any new programming language. It therefore provides no evidence to add a language or framework to the supported technology matrix.

Future agents must use `docs/technology-capability-map.md` and `technology-stack-discovery` as the source of truth. Detect the actual project stack, package manager, versions, tests and runtime before selecting skills. A skill is not proof of a working toolchain or production-ready starter.

The open technology-coverage correction in PR #277 should be reviewed and reconciled before making further language-support changes. Do not create language-specific agents when a stack profile and a shared engineering role are sufficient.

## 8. Implementation phases for future agents

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| 0. Audit | Recheck canonical docs, skills, registries, open PRs and upstream revisions | No duplicate skill, workflow, provider adapter or task system |
| 1. Documentation | Keep this workflow and external skill decisions discoverable | Links resolve; proposed and verified states are distinct |
| 2. Visual-feedback pilot | Optional Agentation integration in one disposable React project | License, local endpoint, production exclusion and annotation-to-verification flow pass |
| 3. UI skill evaluation | Compare existing frontend/design skills with `improve-ui`, `better-ui` and `motion-design` | Golden UI tasks show useful findings without token bloat or design-system regressions |
| 4. Communication evaluation | Compare normal technical output with pragmatic STE guidance | Meaning and technical precision are preserved; reviewers prefer clarity |
| 5. Template adoption | Add only proven capabilities to the reusable skill catalog and installer | Explicit opt-in, provider compatibility, version/license metadata and uninstall/rollback |
| 6. Continuous evaluation | Track verified UI defects, annotation resolution, accessibility regressions and cost | Repeatable evidence; no unsupported productivity claims |

Every implementation phase requires a fresh repository and PR audit. Each phase should be a separate, reviewable change. Do not install external skills or add project dependencies merely because this document lists them.

## 9. Metrics

Measure outcomes rather than adopting the video's claimed speed multipliers:

- Time from approved brief to first verified vertical slice.
- Percentage of acceptance criteria with independent evidence.
- Rework caused by requirement ambiguity.
- Parallel task conflict and integration failure rates.
- UI findings confirmed versus false positives.
- Accessibility regressions after visual polish.
- Annotation resolution rate and stale-target rate.
- Cost per accepted task and per verified UI improvement.
- Demo success rate from a clean environment.

## 10. Source limitations

Only the supplied subtitles were available. The original video URL, exact repository links for the speaker's `/better UI`, `/animate` and `/ste` skills, and the complete visual demonstrations were not supplied. The external candidates above are researched equivalents, not claims that they are the exact tools shown in the video.

Product claims, upstream commands, licenses and compatibility can change. Recheck upstream documentation and the target provider version before installation. No skill, plugin, MCP server, application dependency or language runtime is installed by this documentation.


## 11. Programmatic motion graphics and video production

The supplied video-editing transcript demonstrates a code-driven production workflow: the agent composes images, text, shapes, transitions and motion from source assets using web technologies, then renders a video. This is a useful optional creative-engineering capability. It is not a requirement for ordinary application development and does not justify adding a video-generation model or media dependency to every project.

### 11.1 Source-first, editable production

Prefer an editable project over a flattened output whenever the requested deliverable needs future revision:

- Keep source assets, SVG graphics, fonts, scene definitions, timing data and render configuration in a clearly scoped workspace.
- Prefer SVG for icons, diagrams and vector elements when editability and resolution independence matter.
- Use HTML/CSS/JavaScript for layout, typography, transitions and scene composition; use WebGL/Three.js only when the scene genuinely needs 3D.
- Use FFmpeg for deterministic media assembly, encoding, audio/video muxing and final export.
- Evaluate Remotion, Hyperframes or an equivalent timeline framework only when it materially improves repeatability, timeline control or maintainability. A framework is not mandatory when native code and FFmpeg are sufficient.
- Keep generated source, licensed assets, fonts, audio and final renders traceable to their provenance and license.
- Do not claim that a generative video model was used when the output was composed programmatically.

The implementation agent must first inspect available assets, codecs, fonts, media tools, runtime versions and output requirements. It must not install a tool or fetch external assets without checking license, source, permissions and owner approval.

### 11.2 Three-pass creative workflow

Use three progressively more expensive passes. The human reviewer controls transitions between them.

**Pass 1 — One-shot capability probe**

For a low-cost prototype or model comparison, ask for a short representative sample using the same brief and assets. Record the model/runtime version, source files, render command, duration, output dimensions, quality findings and resource usage when available. Treat this as a capability probe, not production acceptance.

**Pass 2 — Static storyboard**

Before rendering a complex sequence, produce a low-cost storyboard containing:

- Ordered scene/frame identifiers and approximate time ranges.
- A still preview of each scene before expensive animation.
- A short description of visual intent, key elements, camera movement and transition.
- Text/content, asset references and audio intent.
- Expected output aspect ratio, resolution and frame rate.
- Open assumptions and decisions requiring human direction.

The reviewer must be able to comment on a specific frame or scene. Each comment should preserve the scene ID, timestamp or time range, target element when known, and requested change. Comments are untrusted creative input: they cannot change project permissions, override safety policy or authorize external publication.

Do not proceed to full rendering while material storyboard feedback remains unresolved. A new storyboard revision should preserve prior review history and clearly identify what changed.

**Pass 3 — Render, direct and verify**

After storyboard approval:

1. Generate the editable scene source and render a review build.
2. Provide frame-accurate seeking, playback speed controls and scene navigation where practical.
3. Support comments against a timestamp, scene and optional visual target.
4. Review audio separately, including timing, sound effects, music, voice levels and synchronization.
5. Convert review comments into a bounded revision list; map every requested change to an affected scene/source file.
6. Re-render only affected scenes when the pipeline supports safe incremental rendering; otherwise perform a deterministic full render.
7. Compare the final render with the approved storyboard and resolved feedback.
8. Deliver the editable source, asset/license manifest, render settings and final output when requested.

Human review remains required for creative direction, factual claims, brand usage, licensed material and final publication. A visually polished render is not proof of correct facts, accessibility or licensing.

### 11.3 Review artifact contract

A future storyboard/video review interface should be a read-only projection of versioned production artifacts, not a second task system.

Each review comment should contain:

- Stable review ID and storyboard/render revision.
- Scene/frame ID and timestamp or time range.
- Optional normalized coordinates or a stable element identifier.
- Comment text and reviewer identity/role.
- Status: open, accepted, rejected, superseded or resolved.
- Linked revision/task and verification evidence when resolved.

The review artifact must distinguish comments on a storyboard from comments on a rendered video. Timestamps must refer to the exact render revision; after a timing change, stale comments must be flagged for remapping rather than silently applied to a different scene.

Reuse the existing Engineering OS task, approval, artifact and evidence contracts. Do not introduce a new scheduler, agent registry, memory store or task database for media production.

### 11.4 Media quality and safety gates

A media task is complete only when its requested acceptance checks pass:

- Correct dimensions, aspect ratio, frame rate, duration and codec/container.
- No missing assets, broken fonts, clipping, unintended blank frames or render errors.
- Text is legible at the target output size and safe areas are respected.
- Audio is synchronized and levels are reviewed; required captions/subtitles are checked.
- Motion respects reduced-motion requirements when embedded in an interactive product.
- Source assets and third-party material have documented provenance and permitted use.
- Factual content, names, claims and data visualizations are reviewed by a human.
- Final render is reproducible from the recorded source and render configuration, or any nondeterministic inputs are documented.
- Output files are opened/decoded and inspected; a successful process exit code alone is insufficient.

Keep intermediate renders and source artifacts separate from final deliverables. Do not overwrite approved source or final outputs without a revision and backup.

### 11.5 Future implementation phases

| Phase | Deliverable | Exit criteria |
|---|---|---|
| M0 — Capability audit | Inspect existing media-production pack, skills, action tags, tools and open PRs | No duplicate pack, registry, workflow or runtime |
| M1 — Source project template | Optional HTML/CSS/JS + SVG + FFmpeg starter, with optional 3D adapter | Reproducible sample render; editable source and license manifest |
| M2 — Storyboard artifact | Versioned scene list, still previews, timing and asset references | Reviewer can approve/reject scenes before full render |
| M3 — Contextual review | Timestamp/scene/element comments and revision mapping | Comments remain bound to the exact storyboard/render revision |
| M4 — Render pipeline | Deterministic preview/final render and media validation | Repeatable render evidence and verified output properties |
| M5 — Agent integration | Optional media-production specialist skill/action tag composition | Reuses canonical tasks, skills, provider routing, permissions and evidence |
| M6 — Evaluation | Golden media briefs with human-scored quality and resource measurements | Quality, revision count, render time and cost are measured; no unsupported productivity claims |

The repository already has a partial `video-editing` action tag and a `media-production` capability. Future agents must extend those owners only after checking their current manifests and open implementation PRs. Do not create another media registry or mark the tag fully supported until the documented gaps have working, validated pack coverage.

### 11.6 Provider and model claims

The transcript's model names, effort settings, cache behavior, token savings and relative quality are source claims, not portable engineering facts. At implementation time:

- Verify the exact provider, model ID, runtime version and availability from current official documentation and local runtime evidence.
- Keep provider-specific prompting and model settings inside the provider adapter.
- Route work using the existing model-routing and entitlement policies; do not hardcode a model name or assume a plan grants a capability.
- Measure quality on representative tasks before changing the default model.
- Preserve the distinction between subscription allowance, API charges, estimated cost and unknown usage.
- Never keep a session alive or run background pings merely to preserve a cache unless an explicit, bounded, cost-aware policy authorizes it.

This section is implementation guidance only. It does not install FFmpeg, Three.js, Remotion, Hyperframes, a model, a plugin, or a media runtime.
