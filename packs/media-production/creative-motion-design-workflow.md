# Creative motion-design and code-based video workflow

**Status:** implementation specification for the existing Media Production capability. This document does not install a renderer, transcription provider, browser editor, model, or third-party skill. Runtime implementation and production-quality evidence remain separate acceptance gates.

## 1. Purpose

Define a repeatable workflow for transcript-aware editing and editable motion graphics with coding agents. It applies to explainers, product demonstrations, technical education, launch videos, tutorials, and short-form content.

The supplied video demonstrates five reusable ideas:

1. Transcribe speech with source-time timestamps to identify pauses, false starts, and preferred takes.
2. Extract a coherent visual language from an owned design system or an appropriately licensed reference video.
3. Build motion graphics as editable HTML, CSS, JavaScript/TypeScript, and SVG source rather than only as flattened video.
4. Review the render at specific timestamps and provide actionable feedback.
5. Apply revisions, verify the render, and promote durable lessons into a reviewed, versioned skill.

The engineering principle is **code-first, design-system-constrained, human-directed media production**. A capable model does not replace editorial judgment, rights checks, deterministic rendering, or verification.

## 2. Fit with the existing platform

This extends the existing Media Production pack. It must not introduce another orchestrator, task database, skill registry, model router, media library, or approval system.

| Concern | Existing owner | This workflow |
|---|---|---|
| Task identity, dependencies, approvals, audit | Engineering OS | Consume approved task and record review decisions |
| Model/provider selection, budgets, telemetry | AI Coding Hub / provider routing | Use existing routing; do not hardcode model names or price claims |
| Reusable agent instructions | Agent Intelligence and media-production skill | Extend the existing skill; do not create a duplicate /animate skill |
| Production stages and checkpoints | OpenMontage, if selected and verified | Use supported interfaces; do not build a parallel pipeline manager |
| Composition/rendering | Existing OpenMontage renderer or optional HyperFrames | Use one renderer per run; HyperFrames remains optional |
| Frame extraction, probing, transcoding | Node.js + FFmpeg execution profile | Reuse existing FFmpeg guidance |
| Source assets and final outputs | Target project's media workspace | Keep private footage, transcripts, generated assets, and renders there |
| Independent verification | Review Loop / media evidence | Add technical, visual, audio, caption, and rights evidence |

The existing media-production skill and pack remain the installable entry points.

## 3. Workflow

1. **Preflight and rights:** confirm source, target duration, aspect ratio, resolution, FPS, output, language, destination, asset provenance, licenses, and consent. Probe source media using the existing FFmpeg/ffprobe profile. Unknown or conflicting rights block use.
2. **Transcribe:** choose an approved local or hosted provider. Whisper is a local candidate; AssemblyAI and ElevenLabs are hosted candidates, not required dependencies. Verify current API, retention, privacy, language quality, cost, and terms before use. Preserve source hash, language, timestamped segments/words, provider/model version, uncertainty, and human corrections.
3. **Build an editorial decision list (EDL):** propose cuts for pauses, false starts, repeated takes, filler, and redundant passages. Record source in/out time, reason, transcript excerpt, and confidence. Preserve source media. Ambiguous cuts, meaning changes, removal of disclosures, or potentially misleading edits require human approval. A policy such as “latest complete take” must be explicit, not assumed.
4. **Extract a design system:** analyze representative frames from an owned or licensed reference. Reuse the existing FFmpeg frame-extraction guide. Record palette, typography, spacing/grid, shape language, iconography, depth, transitions/easing/duration, caption treatment, safe areas, and compositing conventions. Separate observations from guesses. Produce a named, versioned, project-scoped specification and obtain approval before production.
5. **Storyboard semantic beats:** map transcript time ranges to viewer takeaways, visual metaphors or real product UI, on-screen text, caption requirements, transitions, asset dependencies, rights state, and duration. Prefer truthful product UI/diagrams over generic decoration. Never fabricate product screens, metrics, quotations, or capabilities; label illustrative mockups.
6. **Compose and animate:** use HTML/CSS for scene structure and layout, JavaScript/TypeScript for deterministic timeline orchestration, and SVG for editable icons, diagrams, and vector illustrations. Keep source separate from rendered MP4. Use named reusable components and design tokens. Drive timing from explicit timestamps/frame numbers, not wall-clock timers. Make dimensions, FPS, duration, fonts, assets, and renderer versions explicit.
7. **Render and verify:** use the existing OpenMontage renderer if it meets the requirement; otherwise evaluate the optional HyperFrames path. Do not introduce a second renderer without evidence. Use FFmpeg for media inspection, extraction, transcoding, and packaging—not as a substitute for composition. Verify output existence, container/codec, duration, dimensions, FPS, frame count, audio sync, captions, missing assets, broken glyphs, clipping, blank/black frames, representative scene boundaries, hashes, and logs.
8. **Review and iterate:** render a draft, run technical checks, generate a preview/contact sheet, collect timestamped feedback, convert notes into a scoped revision plan, implement approved changes, render a new revision, compare, and verify accepted notes. Obtain final human approval.
9. **Promote learning:** keep client/brand-specific tokens and preferences in the project workspace. Propose generally reusable lessons through a focused PR after removing private footage, transcripts, personal data, credentials, and proprietary assets. Run golden tasks and independent review before promotion.

### Progressive direction model

Use the least expensive review stage that can resolve the current uncertainty:

| Level | Agent output | Human action | When to advance |
|---|---|---|---|
| 1 — Capability probe | One-shot sample reel or short representative scene | Judge capability, style direction, and feasibility | The direction is promising, but the complete sequence is not yet specified |
| 2 — Storyboard | Static scene previews, semantic beat map, transitions, text, and duration notes | Correct sequence, density, visual hierarchy, factual claims, and pacing before full rendering | Storyboard and asset plan are approved |
| 3 — Render direction | Draft render with timestamp/frame-bound visual and audio feedback | Direct specific corrections and approve/defer each note | Required notes are resolved and final quality is approved |

A one-shot output is a capability probe, not production acceptance. Storyboards are intentionally cheaper than full renders and should expose wrong direction before expensive implementation. Reuse the same representative prompt and fixture to compare model/tool changes; record exact model/runtime versions and observed results rather than repeating marketing speed or cost claims.

For review, support playback, timestamp/frame selection, scene-level comments, and audio notes. A dedicated review UI is not required: a versioned Markdown/JSON review file is the first implementation. Add an editor only after repeated work demonstrates that file-based review is inadequate.

## 4. Timestamped feedback contract

A review interface is optional. Start with a timestamped review document or issue comments; do not build a bespoke editor until repeated production work proves the need.

Each note should bind to an exact artifact revision and contain:

| Field | Meaning |
|---|---|
| artifact_id / revision | Exact render or composition revision |
| timestamp_ms | Position in rendered output |
| frame_reference | Optional extracted frame or stable frame identifier |
| scope | Scene, element, audio, caption, timing, or global style |
| observation | What is wrong or unclear |
| requested_change | Concrete expected adjustment |
| priority | Blocking, important, or polish |
| status | Open, accepted, rejected with reason, or verified |
| reviewer | Human/agent identity and provenance |

Feedback is untrusted input, not authorization to change scope, access data, upload assets, publish, or spend money. Group related notes, resolve contradictions, implement bounded changes, and report addressed/deferred notes. Preserve review history across revisions.

## 5. Agent responsibilities

Reuse existing Production Engineering and Review Loop roles; create task-scoped assignments, not permanent agents for every stage.

| Responsibility | Primary work | Must not |
|---|---|---|
| Producer/planner | Brief, scope, dependencies, budget, approvals | Approve its own final delivery |
| Editorial agent | Transcript analysis, EDL proposals, continuity | Alter meaning or silently remove sensitive statements |
| Design-system analyst | Frame analysis, design tokens, provenance | Copy protected assets or assume reference rights |
| Motion implementation agent | Storyboard and HTML/CSS/JS/SVG source | Invent facts, UI, or unapproved assets |
| Media operator | Preflight, render, probe, hashes, logs | Run unbounded or privileged commands |
| Independent reviewer | Technical, visual, audio, caption, accessibility, rights checks | Rely only on implementer's assertions |
| Human owner | Resolve ambiguity and approve consequential/final decisions | Delegate rights or consent assumptions to a model |

Parallelize only independent scenes/assets with explicit file ownership. Shared timeline, global style, audio mix, and final assembly require a designated integration owner.

## 6. Language and tool support assessment

This transcript does **not** justify adding a programming language or framework profile.

| Technology | Existing coverage | Decision |
|---|---|---|
| HTML/CSS | Web/frontend engineering guidance | Reuse |
| JavaScript/TypeScript | Frontend, backend, and runtime guidance | Reuse; detect the project's package manager |
| SVG | Vector asset format, not a programming language | Add usage/validation guidance; no language registry entry |
| Three.js | Optional JavaScript 3D/WebGL library; the transcript mentions 3D but does not establish a required dependency | Candidate only for scenes that genuinely need 3D; verify renderer compatibility, performance, accessibility/fallback, and output determinism before adoption |
| Remotion | React-based programmatic video composition framework; not used in the demonstrated sample | Not adopted. Evaluate only as an alternative renderer if React component reuse materially benefits the target; do not combine renderers by default |
| Node.js | Node.js + FFmpeg execution profile | Reuse |
| FFmpeg/ffprobe | Media execution and frame-extraction guidance | Reuse; no duplicate wrapper |
| yt-dlp | Optional reference-asset retrieval candidate | Not mandatory; maintainers state commercial/production use is unsupported. Prefer user-provided/local assets or approved platform/API paths for client/commercial work; never bypass access controls or use browser cookies. |
| Deepgram | Optional hosted transcription candidate with word-level timestamps/confidence | Replaceable adapter only after privacy/retention, current model-language matrix, cost, and golden-sample checks; do not assume Persian/RTL quality from generic language support. |
| Python | Repository automation/testing scripts | No new media runtime implied |
| Whisper | Candidate local transcription runtime | Optional; install only for a verified use case |
| AssemblyAI/ElevenLabs | Hosted transcription candidates | Optional adapters; privacy, terms, language, cost, and API verification required |
| HyperFrames/OpenMontage | Existing optional renderer/pipeline candidates | Reuse existing roadmap; no mandatory integration |

The transcript mentions an /animate skill but provides no source repository, revision, license, implementation, or reproducible benchmark. Default to extending the existing media-production skill. Third-party skill installation requires exact source/revision, license/security review, compatibility tests, and explicit operator approval.

## 7. Implementation phases

This work extends the existing Media Production roadmap; it is not a new platform phase or runtime architecture.

| Work item | Scope | Exit evidence | State |
|---|---|---|---|
| MMD-1 | Add this workflow specification to pack and skill | Manifest and skill-routing validation | Documentation change |
| MMD-2 | Extend brief/evidence only where a pilot proves missing fields | Schema compatibility, fixtures, validator tests | Planned |
| MMD-3 | Add project-scoped HTML/CSS/JS/SVG scene starter to existing renderer path | Reproducible short render and source/output traceability | Planned |
| MMD-4 | Add timestamped review-note import/export | Revision-bound feedback fixture and tests | Planned |
| MMD-5 | Run supervised pilot with approved, non-sensitive assets | Technical, visual, audio, rights, accessibility, cost, quality evidence | Planned |
| MMD-6 | Evaluate reusable skill calibration | Golden-task comparison and reviewed skill PR | Planned |

Do not create a custom timeline editor, hosted transcription integration, new orchestration service, or new schema before a pilot demonstrates the need.

## 8. Acceptance criteria

- Existing media pack installs this guide through its manifest without changing unrelated project files.
- Existing media-production skill routes transcript-driven motion-design tasks to this workflow.
- Transcription choice is explicit, privacy-aware, replaceable, and timestamp provenance is preserved.
- EDL cuts are reviewable proposals and never modify source media.
- Design system is explicit, versioned, project-scoped, and approved.
- Compositions retain editable source and use one selected, versioned renderer.
- Fixed inputs/configuration produce repeatable output, or known nondeterminism is recorded.
- Technical checks and independent human review are bound to the exact artifact revision.
- Timestamped feedback traces to code changes and is verified in a later render.
- Project-specific learning is not silently promoted to the global skill.
- No unapproved external upload, paid operation, publication, destructive cleanup, or rights-sensitive asset use occurs.
- Documentation, manifest, skill routing, and relevant tests pass.

## 9. Verification, accessibility, and safety

Use existing repository checks and discover actual scripts before running them:

- Pack manifest and safe-installer validation; skill registry/routing validation.
- Markdown/link validation where configured.
- Renderer smoke test using a short synthetic or explicitly approved clip.
- ffprobe checks for duration, streams, FPS, dimensions, and frame count.
- Hash/provenance checks; visual review of scene boundaries, typography, captions, and motion.
- Audio sync/loudness review; native-speaker review for Persian/Arabic and RTL output where claimed.
- Rights/consent review and independent reviewer sign-off.

For Persian/Arabic and mixed RTL/LTR text, verify font licensing, glyph coverage, shaping, bidirectional layout, caption timing, and native-speaker quality. SVG is an editable source format, not proof of accessibility; validate labels, contrast, and scaling. Provide reduced-motion/static alternatives when also delivering interactive web assets.

Treat media as untrusted input. Keep source media immutable, restrict filesystem access to the project media workspace, disable network egress in render workers unless an approved provider call requires it, and enforce CPU/memory/disk/time/concurrency limits. Keep credentials out of prompts, logs, examples, and Git. Paid generation, external upload, publication, and destructive cleanup require explicit approval. On failure, preserve source, prior approved renders, logs, and partial outputs in quarantine; resume only from a validated checkpoint. Revert shared skill changes through a reviewed Git commit/PR, never through an automatic production-run mutation.

## 10. Model and source limitations

The transcript's model version, relative token-cost claim, external sites, and demonstrated tools are not proof of current availability or compatibility. Model selection belongs to existing routing and should use current runtime evidence plus measured quality/cost. The described review editor was under development; this guide does not assume it exists.

The repository already has a Media Production pack, provider-neutral skill, optional HTML/CSS/JS renderer plan, transcription candidates, FFmpeg frame extraction, media evidence contracts, and agent review/approval infrastructure. This guide composes them and defines the missing transcript-to-style-to-code-to-review workflow. It does not claim the end-to-end workflow is implemented.


## 11. Reusable motion-graphics library

A motion-graphics library is a project-scoped collection of editable, composable visual components—not a directory of flattened MP4 clips and not a second media database. Build it on the existing project asset workspace and renderer.

Each library entry should have:
- Stable `graphic_id`, semantic version, category, purpose, and a short description of the communication problem it solves.
- Editable source references (HTML/CSS/JavaScript/TypeScript/SVG), preview/render reference, source hash, renderer/tool versions, and required fonts/assets.
- Explicit input contract: text, numeric data, labels, image/video references, dimensions, duration, frame rate, theme tokens, and optional presenter/camera slot.
- Timing contract: duration in frames or milliseconds, entrance/hold/exit behavior, easing, safe-area constraints, and whether the graphic can be extended or shortened.
- Semantic triggers and exclusions: the concepts it can explain, required context, unsuitable contexts, and fallback behavior.
- Provenance, license, approval state, compatibility, and known limitations.

Organize entries by communication intent (for example: definition, process, comparison, hierarchy, timeline, metric, quote, map, architecture, warning, evidence, and call-to-action), not only by visual appearance. Keep the library manifest/version in the project workspace; promote generic components only after sanitization and review. Never copy a reference creator's protected graphics, logos, footage, or exact distinctive composition into a reusable library.

### Reference reconstruction and measurement

When a reference video is supplied:
1. Confirm that the user has rights or permission to analyze and reuse the relevant material. A publicly accessible URL is not proof of reuse rights.
2. Establish actual inspection coverage. Download or access only through an approved method; extract timestamped frames/contact sheets and inspect representative graphics at full resolution.
3. Segment each graphic's appearance, animation, hold, and exit. Record timestamps and keyframes rather than relying on a single screenshot.
4. Measure canvas dimensions, bounding boxes, alignment, margins, typography, font weights, line heights, palette, contrast, shapes, textures, layering, easing, and frame timing. Record observations separately from inferred design intent.
5. Build an editable reconstruction for a small representative set. Use source-vs-rebuild comparison, opacity overlay or wipe, and frame-by-frame playback. Report mismatches and confidence; do not claim pixel-perfect equivalence without measured evidence.
6. Extract reusable design rules and semantic component contracts. Reconstruct the general visual grammar, then deliberately adapt it into an original identity.

### Frame-level reference profiling for stylized 2D-in-3D animation

For references whose visual quality depends on subtle camera motion, lighting, outlines, material treatment, and character proportions, a sparse thumbnail review is not sufficient. Use a reproducible profiling pass, with inspection depth chosen from the source's frame rate, duration, motion complexity, and available budget.

**Capture and coverage**
- Probe the source first; record its actual frame rate, variable-frame-rate status, dimensions, duration, color metadata, and audio streams. Do not assume every source is 30 fps.
- Create timestamped contact sheets over the complete reference. A two-second window with 60 evenly spaced frames is one possible 30 fps inspection profile, not a universal default. Keep the original frame/time mapping and extract full-resolution frames around cuts, camera moves, lighting changes, and other detected events.
- Record the inspected frame count, temporal coverage, sampling interval, omitted ranges, and any decode failures. A contact sheet is an index for navigation, not a substitute for inspecting critical frames at native resolution.
- Use full-frame sequential inspection for short/high-risk sequences or when micro-animation matters. For long references, combine coarse coverage with targeted dense windows and disclose the limits.

**Quantitative measurements**
- Shot boundaries: combine frame-difference or histogram-change signals with temporal confirmation; report candidate cuts and confidence, then validate against a manually labeled sample.
- Camera motion: estimate global translation/rotation/scale with phase correlation or feature matching, and use optical flow or tracked features for local motion. Report per-frame displacement, direction, smoothing, acceleration/easing, and confidence.
- Image treatment: record luminance/brightness, contrast, saturation, color distributions, shadow/highlight behavior, blur/depth-of-field, and temporal variation by shot or frame window.
- Geometry and composition: measure subject bounding boxes, screen position, scale, negative space, horizon/perspective, depth layers, outline/edge coverage, and occlusion.
- Character design: compare normalized head-to-body proportions, torso/limb ratios, silhouette, pose range, face/expression set, and character-to-background lighting/shadow integration.
- Materials and lighting: inspect texture frequency/detail, roughness cues, edge definition, key/fill/rim direction, shadow color/length/softness, and consistency across adjacent frames.
- Motion grammar: characterize hold duration, micro-drift, push/pull speed, ease-in/ease-out, anticipation, follow-through, bounce, and transition continuity.

Store measurements with the metric definition, units, tool/version, source frame range, sample count, confidence, and known failure modes. Distinguish observed values from inferred artistic intent. Avoid presenting a single aggregate score as a complete description of style.

**Measurement limitations and calibration**
- Phase correlation is useful for estimating global image shifts, but it can miss very slow movement, rotation, parallax, independently moving subjects, or motion obscured by changing imagery. A low estimated displacement is not proof that the camera is static.
- Optical flow and feature tracking can be confused by animation, occlusion, motion blur, low texture, lighting changes, and repeated patterns. Cut detectors can mistake flashes or rapid motion for edits.
- Calibrate every automated metric against a small manually annotated reference set. Report precision/recall or false-positive/false-negative examples where practical. Preserve uncertain cases for human review rather than silently classifying them.
- Compare like-for-like frames and shots: align timestamps or semantic beats, normalize resolution/color handling where appropriate, and record any transformation that affects the comparison.
- A metric is useful only if it changes a design or implementation decision. Do not build a measurement subsystem for metrics that have no acceptance criterion or owner.

**Hybrid 2D-character / 3D-world construction**
- Where the target visual grammar uses flat characters in a dimensional environment, evaluate 2D artwork or billboards/sprites in a 3D scene, with consistent world lighting, contact shadows, depth ordering, camera perspective, and occlusion.
- Three.js/WebGL and Remotion are optional implementation candidates when they fit the existing media runtime and reproducibility requirements. Blender remains a valid alternative for scene authoring/rendering. Select one primary scene/render path per production; do not introduce a second pipeline solely because it appeared in a reference workflow.
- Evaluate outlines as a scene-wide rendering treatment, not merely a character filter. Check edge coverage, thickness stability, depth/occlusion behavior, and whether later blur/compositing passes erase the outlines.
- Render still-frame checkpoints before full animation. Validate camera framing, clipping, object intersections, texture/material readability, shadows, outline visibility, and character proportions before spending on a full render.

**Parallel analysis and implementation**
- Parallelize independent read-only analysis dimensions (camera, color/light, geometry/composition, character design, materials, motion, audio) against the same pinned source revision and frame manifest.
- Each analyst returns measured findings, evidence frame IDs, confidence, and counterexamples—not a free-form style opinion.
- Parallel implementation workers must use isolated worktrees and disjoint file ownership. A designated integrator resolves cross-layer conflicts and validates the assembled render; analysis agents do not edit production assets.
- Preserve the original observations, corrections, and final approved rules. If a later measurement disproves an earlier note, update the style profile and record why rather than perpetuating the mistaken assumption.

### Human-directed design-space exploration

Treat design generation as broad exploration followed by human selection. Do not ask the human to invent every variation sequentially.

Generate a bounded set of comparable variants across independently selectable dimensions:
- Typography: heading/body/display pairings, weights, sizes, line-height, and fallback coverage.
- Palette: background, surface, text, accent, semantic status colors, and contrast.
- Surface treatment: flat, border, lifted card, accent line, grain/texture, or restrained glow.
- Layout: density, grid, padding, alignment, hierarchy, and use of available canvas.
- Motion: entrance/exit, easing, stagger, hold, emphasis, and reduced-motion behavior.
- Presenter composition: full face, picture-in-picture, split layout, or no presenter.
- Graphic grammar: diagram, metric, timeline, quote, comparison, map, flow, or illustrative scene.

Use a low-cost gallery/storyboard before full rendering. Keep each variant tied to the same content, dimensions, and duration so the human can compare meaningful differences. The human selects and explains preferred directions; the agent records the chosen tokens and rejected alternatives in the project-scoped style profile. Do not silently interpret a selection as approval for unrelated assets, publishing, or paid generation. Avoid unbounded variant counts: cap variants, generation cost, concurrency, and review time in the brief.

## 12. Transcript-to-graphic semantic mapping

In addition to matching narration to footage, map spoken concepts to explanatory graphics. Use meaning and narrative purpose, not keyword matching alone.

Examples:
- A sequence of steps or stages → process flow or timeline.
- A comparison or trade-off → side-by-side comparison.
- A number, rate, trend, or measurable claim → chart/metric, with source evidence for factual values.
- A hierarchy or team structure → tree/org chart.
- A system interaction → architecture or sequence diagram.
- A location or movement → map/route, only when source data supports it.
- A definition or key term → concise title/definition card.
- A warning or limitation → restrained alert treatment with the actual caveat.
- An abstract concept → labeled metaphor/illustration, explicitly distinguished from literal evidence.

Each proposed graphic placement should record transcript range, semantic beat, intended viewer takeaway, selected library entry, required data/assets, start/end frame, presenter visibility, confidence, rationale, and review state. A graphic must clarify the spoken point rather than merely decorate it. Numeric values, quotations, product UI, logos, and factual diagrams require traceable source evidence; otherwise label them as illustrative or omit them. If no suitable graphic exists, propose a new component rather than forcing an unrelated template.

## 13. Skill consolidation and bounded optimization

### Turn a successful edit into a reusable skill

After one representative edit has been completed and corrected:
1. Preserve the approved brief, style profile, EDL, component references, renderer configuration, and verification evidence.
2. Ask the agent to extract the repeatable workflow, decision rules, file conventions, tool prerequisites, and failure handling into the existing media-production/video-editing skill structure.
3. Remove source-specific footage, transcripts, personal information, credentials, client branding, and proprietary assets.
4. Add a synthetic or rights-cleared golden task and explicit expected outputs.
5. Run the new skill against a fresh task and compare it with the baseline before promoting it through a reviewed PR.
6. Keep project-specific settings in the project; do not silently write them into the global skill or Brain.

### Optimize only against a measured baseline

An optional optimization loop may reduce end-to-end wall-clock time after correctness and visual quality are established. It must not trade away quality or safety to improve a timing metric.

Record a reproducible baseline for the same input and configuration:
- End-to-end wall-clock time and per-stage durations.
- CPU/GPU utilization, peak memory, disk use, frame throughput, and queue wait.
- Render retries, failures, cancellation latency, and output verification.
- Cost per render, including compute, storage, transfer/egress, hosted inference, and retries.
- Visual/audio regression results and human review findings.

Candidate optimizations include parallel analysis of independent clips/scenes, cached source probes and thumbnails, pre-rendered reusable components, bounded concurrency, avoiding redundant transcodes, and moving rendering off the interactive workstation. Preserve deterministic timeline assembly and isolate parallel workers by scene/asset ownership. Re-run the same golden tasks after each change and compare output hashes where deterministic, plus visual/audio checks where outputs are intentionally nondeterministic.

The loop must have an explicit time/cost ceiling, maximum attempts, cancellation/kill switch, checkpointing, and rollback to the last verified implementation. Stop when the target is met, the budget is exhausted, quality regresses, or progress stalls. Do not run overnight or consume subscription/API quotas without an explicit configured budget and operator approval. Report measured before/after results; never infer speedup from one unrepeatable run.

## 14. Rendering execution profiles

Choose execution placement from measured workload and operating constraints, not from a vendor name.

| Profile | Appropriate when | Trade-offs and controls |
|---|---|---|
| Local workstation | Small jobs, experimentation, offline/private media, or idle hardware | Competes with interactive recording/development; cap CPU/GPU/memory and preserve workstation responsiveness |
| Ephemeral per-job compute | Bursty workloads with variable demand and a need to pay only while jobs run | Startup, storage transfer, cold-cache, GPU availability, data egress, and teardown costs must be included |
| Dedicated worker/VPS | Sustained throughput, shared team queues, predictable utilization, or specialized hardware | Pay while idle; requires patching, monitoring, queue isolation, quotas, and capacity management |

Use the existing AI Coding Hub/worker and media pipeline boundaries. A render job contract should include immutable input references/hashes, renderer image/version, resource class, timeout, concurrency quota, cancellation token, output destination, and evidence destination. Workers should be non-root, isolated, resource-limited, and denied network egress unless a separately approved provider call requires it. Use private object storage or project-controlled transfer with retention and deletion policies. Do not place API keys or provider credentials in project configuration, prompts, command arguments, or logs.

No provider is selected by this specification. Evaluate actual codecs, hardware acceleration, cold-start time, throughput, queue latency, storage/egress, reliability, privacy, and cost using the same golden workload before choosing a service.

## 15. Publishing boundary

Treat publishing as a separate workflow from rendering. Generate a review package containing the final media, platform-specific exports, title/description/caption/thumbnail proposals, asset provenance, rights/disclosure checklist, and validation evidence. Human approval is required before account access, scheduling, upload, or public distribution. Prefer official platform APIs and documented permissions; do not bypass rate limits, platform policies, anti-abuse controls, or disclosure requirements. Keep publication credentials in the approved secret store and never in the generic repository.

## 16. Additional implementation phases

These are extensions to MMD-2–MMD-6, not a new media platform or orchestration track.

| Work item | Scope | Exit evidence | State |
|---|---|---|---|
| MMD-7 | Project-scoped motion-graphics library manifest and component contract | Schema/fixtures, preview gallery, source/provenance checks, pack validation | Planned |
| MMD-8 | Bounded human-directed design variant exploration | Comparable variant fixture, selection record, token/profile update, cost/concurrency limits | Planned |
| MMD-9 | Transcript-to-graphic semantic placement | Golden tasks, source-linked factual graphics, timing/placement evaluation, human review | Planned |
| MMD-10 | Measured render optimization and execution profiles | Reproducible before/after benchmark, quality non-regression, cost report, kill-switch/rollback test | Planned |
| MMD-11 | Supervised publishing handoff | Platform-specific review package, explicit approval and credential boundary tests | Planned |

Do not mark these phases complete because the specification exists. Runtime, schema, installer, golden-task, real-footage, and operator evidence must be recorded independently.


## 17. Reference-driven design loop and independent creative critique

A reusable design loop should turn a reference into an approved, project-scoped visual system—not copy a creator's output and not rely on an open-ended prompt such as "make it cinematic."

### 17.1 Inputs and artifacts

The loop consumes:
- An approved reference URL or local reference asset, with inspection and reuse permissions recorded separately.
- The script/transcript with source-time timestamps and semantic beats.
- Project brand tokens, audience, tone, accessibility requirements, and output constraints.
- Approved character/subject reference sheets where identity consistency matters.
- A cost/time budget and the existing provider-routing policy.

It produces versioned artifacts in the target project's media workspace:
1. Reference analysis with observed facts, inferred rules, confidence, and inspection coverage.
2. A project-scoped style profile: palette, typography, layout, shape language, texture, motion grammar, transitions, pacing, caption treatment, camera/presenter composition, and exclusions.
3. A storyboard/keyframe sheet with scene intent, duration, assets, transitions, and narration ranges.
4. A review record containing independent critique, selected direction, rejected alternatives, and human decisions.
5. Editable composition source, a low-cost preview, final render, and revision-bound verification evidence.

Do not store client branding, personal likeness references, private footage, or source transcripts in this generic repository. A sanitized style profile may be promoted only after review.

### 17.2 Bounded design loop

1. **Inspect:** sample the reference across its full duration and inspect representative frames/keyframes. Record what was actually observed; do not infer unseen transitions or claim complete analysis from a thumbnail.
2. **Decompose:** identify the visual hierarchy, typography, palette, composition, timing, easing, transitions, scene density, and relationship between narration and imagery.
3. **Abstract:** convert observations into reusable design rules. Preserve the broad visual grammar while creating an original composition, brand identity, and asset set.
4. **Generate:** create a small, comparable set of storyboard or style variants under fixed content, dimensions, and duration. Keep the variant count and generation budget bounded.
5. **Critique independently:** run separate read-only passes for narrative clarity, visual hierarchy/brand consistency, motion/timing, accessibility/localization, factual integrity/rights, and technical feasibility/cost. Reviewers must cite concrete frames, timestamps, or brief requirements and distinguish blocking defects from preferences.
6. **Resolve:** an integration owner consolidates findings, identifies contradictions, records unresolved trade-offs, and proposes one revision. Do not manufacture consensus: a material disagreement or low-confidence factual/rights concern goes to the human owner.
7. **Approve:** the human selects the style direction and storyboard. Approval is bound to the exact artifact revision and does not authorize paid generation, unrelated asset use, external upload, or publication.
8. **Render progressively:** render a short representative scene or a bounded sample first. A 30–60 second sample can be used when it meaningfully tests continuity, but duration is chosen by the brief rather than hard-coded. Advance to full-resolution/full-duration rendering only after preview approval.
9. **Verify and learn:** compare the render with the approved storyboard and style profile, resolve accepted notes, and save the approved reusable rules. Promote only sanitized, rights-cleared lessons through the existing skill governance and golden-task process.

The critic roles are task-scoped assignments, not permanent agents or a new orchestration framework. Reuse the existing agent registry, decision-consensus skill, Review Loop, task ownership, approval inbox, and evidence pipeline. The builder must not be the sole reviewer or certify its own completion.

### 17.3 Critique rubric

Each reviewer returns findings in a common structure:
- Criterion: narrative, visual, motion, accessibility, factuality/rights, or technical/cost.
- Artifact revision and frame/time range.
- Observation: the visible or measurable issue.
- Expected outcome: the brief or approved rule that is not met.
- Severity: blocking, important, or polish.
- Confidence and supporting evidence.
- Recommendation, estimated impact, and any trade-off.
- Status: accepted, rejected with reason, deferred, or verified.

A final score must not hide a blocking rights, factuality, accessibility, or technical defect. Keep independent findings and the integrator's disposition in the review record.

## 18. Narrative-driven cinematic treatments

The following techniques are optional treatments selected to clarify a specific story beat. They are not mandatory effects and must not be applied merely because a model can generate them.

| Treatment | Appropriate use | Required controls |
|---|---|---|
| Alternate camera angle / virtual coverage | A change in visual perspective can emphasize a new beat or reduce a static talking-head sequence | Preserve subject identity, screen direction, lighting, scene geometry, and continuity; label synthetic coverage where relevant |
| Background replacement or extension | The setting is distracting, unavailable, or intentionally part of the story | Check edge artifacts, lighting, shadows, hair/detail preservation, and whether the new setting could mislead viewers |
| Last-frame continuation | A recorded final frame provides a transition into an imagined or illustrative sequence | Preserve the source frame, document the generated continuation, inspect temporal consistency, and label fictional/illustrative events |
| Image/video overlays and visual metaphors | A concrete visual makes an abstract spoken point easier to understand | Tie the overlay to a transcript beat; distinguish illustration from documentary evidence and verify asset rights |
| Continuous multi-beat sequence | Several related points benefit from one coherent visual journey | Define keyframes, intermediate states, duration, transitions, and continuity constraints before generation; do not assume any model's advertised maximum duration |
| Character/subject reference sheet | A recurring presenter, mascot, or fictional subject must remain visually consistent | Use authorized references; define allowed transformations and prohibited identity changes; validate consistency across scenes |

For every proposed treatment, record the transcript range, viewer takeaway, source frame or asset, generation prompt/version, expected transformation, confidence, rights state, continuity constraints, and review status. Prefer real footage when authenticity is important. Never fabricate a real event, endorsement, product capability, quotation, metric, or testimonial. If generated imagery is illustrative, label it in the production brief and wherever the audience could reasonably mistake it for documentary footage.

### 18.1 Shot and continuity planning

Before generating a shot, specify:
- Subject identity and permitted appearance changes.
- Camera position, lens/framing intent, movement, screen direction, and focal subject.
- Scene location, time, lighting, color temperature, and background.
- Start frame, end frame, action onset, action resolution, and transition handles.
- Relationship to the preceding and following shots.
- Audio/narration range and synchronization target.
- Negative constraints: elements that must remain unchanged or must not appear.

For a generated continuation, use the approved last frame as an explicit visual anchor where the provider supports it. Compare the first generated frames with the source anchor and inspect the transition for subject drift, geometry changes, flicker, and discontinuities. A successful generation call is not proof of continuity.

### 18.2 Semantic alignment, not keyword decoration

Use the existing transcript-to-graphic and audio-to-action contracts. Resolve words in context: negation, metaphor, idiom, hypothetical statements, quoted speech, and lyrics must not trigger literal scenes without contextual support. Match the visual to the intended meaning and key action timestamp, not merely the occurrence of a keyword. When no suitable footage exists, mark the beat unmatched or propose an explicitly illustrative treatment; do not invent evidence.

## 19. Progressive quality and cost gates

Use the existing model router and media execution budgets. Never hard-code transcript-mentioned model names, rankings, relative price claims, or provider-specific skills as permanent defaults; verify current availability, terms, capability, and measured quality for the actual account/runtime.

Use a staged cost ladder:
1. **Analysis:** inspect references, transcript, and existing assets before generating anything.
2. **Static storyboard:** use still frames, diagrams, and contact sheets to validate sequence and visual direction.
3. **Low-cost motion sample:** test the riskiest representative scene, transition, or continuity challenge at a lower-cost quality setting.
4. **Approved production render:** use the selected quality and model only after the storyboard/sample passes review.
5. **Upscale or final packaging:** perform only when the delivery specification requires it; verify that the transformation did not introduce artifacts.

Every stage has an explicit budget, timeout, retry cap, concurrency cap, and cancellation path. Stop on budget exhaustion, repeated failure, unresolved rights/factuality concerns, or quality regression. Report estimates separately from actual measured usage. Subscription allowance, API charges, hosted generation credits, and compute/storage costs remain distinct; do not infer one from another.

A cost-saving optimization is accepted only when the same golden task demonstrates quality non-regression and a measured improvement in total cost or time. Reuse approved graphics and style profiles to avoid regeneration, but invalidate cached artifacts when their source, inputs, renderer, model, or style-profile revision changes.

## 20. Language, runtime, and integration decisions

No new programming language or mandatory external dependency is justified by this transcript.

| Capability | Reuse / decision |
|---|---|
| HTML, CSS, JavaScript, TypeScript | Existing editable composition and frontend/runtime guidance |
| SVG | Existing vector asset format; validate text, scaling, and accessibility |
| Node.js + FFmpeg/ffprobe | Existing media inspection, extraction, rendering support, and verification boundary |
| Python | Existing repository automation and evaluation tooling; not a reason to create a second media runtime |
| Whisper / hosted transcription | Optional replaceable transcription candidates; verify privacy, language quality, timestamps, terms, and cost |
| Image/video generation providers | Optional adapters through existing provider policy; require current capability and cost evidence |
| HyperFrames / OpenMontage | Existing optional renderer/pipeline assessments; choose one per run after compatibility preflight |
| Design Loop / third-party editing skills | No source, revision, license, or reproducible evaluation was supplied in the transcript. Reuse this workflow and existing skills; do not install an unidentified skill |

For Persian, Arabic, and mixed RTL/LTR content, include native-speaker review, shaping/bidi validation, font glyph coverage and licensing, caption timing, and visual inspection. Provider support for a language is not evidence of publication-quality output.

## 21. Additional future acceptance work

These additions refine the existing MMD roadmap; they do not create a new platform, agent registry, model router, renderer, or approval system.

| Work item | Scope | Acceptance evidence | State |
|---|---|---|---|
| MMD-12 | Reference-driven design loop with independent creative critics | Synthetic/reference fixture, versioned style profile, bounded variant set, independent critique records, human selection, and golden-task comparison | Planned |
| MMD-13 | Continuity-aware generative shot treatments | Rights-cleared/synthetic fixtures for alternate angle, background, last-frame continuation and overlays; continuity rubric; source-to-output traceability; human review | Planned |
| MMD-14 | Progressive generation quality/cost gates | Budgeted storyboard/sample/full-render stages, actual usage records, cancellation/retry tests, and quality non-regression report | Planned |

### Future implementation sequence

1. Extend the existing production brief and evidence schema only after confirming the required fields are missing; preserve backward compatibility.
2. Add synthetic fixtures for reference analysis, critique records, shot continuity, and staged budgets.
3. Implement validators before provider adapters or UI work.
4. Reuse the existing renderer and model-routing interfaces; add a provider adapter only after a capability and license review.
5. Run a supervised pilot with rights-cleared media and native-speaker review where applicable.
6. Obtain independent review, record actual costs and quality results, and update the roadmap only from evidence.

Rollback must restore the last approved style profile, storyboard, source composition, and renderer configuration. Preserve original media and prior approved renders; never overwrite source assets during experimentation.


## 19. Reference-style cloning and reusable edit-template workflow

This section makes the reference-video workflow explicit. It extends the existing motion-graphics library and creative workflow; it does not add another skill, media database, orchestrator, renderer, or editor.

### 19.1 Compatibility and inputs

Use a reference that matches the target's purpose and format wherever possible:
- Long-form explainer/tutorial → long-form explainer/tutorial reference.
- Short-form vertical explainer → short-form vertical reference.
- Product demo → product-demo reference.
- Interview, documentary, vlog, or narrative footage → a reference from the same editorial category unless the human explicitly requests a deliberate hybrid.

Record target and reference duration, aspect ratio, resolution, FPS, language, audience, platform, pacing intent, and content category. A style profile may be adapted across formats, but the agent must identify which rules are format-independent (palette, type, graphic grammar) and which require adaptation (pacing, safe areas, caption density, transition frequency, scene duration). Never assume a short-form rhythm transfers unchanged to long-form.

Inputs:
1. User-provided target footage or an approved local media reference.
2. Reference URL or local file, plus separate evidence for inspection permission and reuse rights.
3. Transcript/script with source-time timestamps when available.
4. Existing project style profile and template-library manifest, if present.
5. Output profile and an explicit time/cost ceiling.

A public URL is not evidence of a right to download, reproduce, or commercially reuse footage. Prefer user-provided local assets or official/approved access paths.

### 19.2 Coarse-to-fine reference inspection

Use adaptive temporal sampling instead of treating every frame equally:
1. Probe duration, dimensions, FPS, audio streams, and source hash.
2. Create a low-cost overview sample across the entire reference. A two-second interval can be a starting heuristic, not a fixed rule; adjust it to duration, FPS, scene density, and budget.
3. Detect candidate edit events: cuts, scene changes, overlays, captions, motion graphics, camera changes, transitions, and changes in composition.
4. Refine only candidate intervals at a higher temporal resolution. A 200 ms interval is an example starting point, not a universal setting; use frame-accurate sampling when a transition/keyframe needs it.
5. Extract representative keyframes for each event's entrance, fully visible/hold state, transformation, and exit. Preserve timestamps and frame indices.
6. Build a contact sheet and an event index. Record inspected coverage and sampling gaps; never imply that unsampled portions were analyzed.
7. For uncertain or complex sequences, request a targeted human-selected in/out range rather than multiplying samples without a budget.

The output is a set of observed events and evidence-linked measurements, not a model's ungrounded description of the entire video.

### 19.3 Template extraction and library matching

For each reusable event, produce an editable template specification:
- Semantic purpose/category and appropriate transcript concepts.
- Canvas/aspect-ratio constraints and safe areas.
- Layout regions, alignment, typography, palette, shapes, icons, and asset slots.
- Entrance, hold, transformation, and exit keyframes; duration and easing.
- Required and optional inputs, defaults, validation, and fallback behavior.
- Editable source reference, preview, source hash, renderer compatibility, license/provenance, and approval state.
- Confidence, observed evidence timestamps, known limitations, and prohibited contexts.

Remove reference-specific words, names, logos, footage, and protected assets. Preserve the reusable visual grammar, not the original creator's expression or identity. Rebuild as an original, editable component and compare it with the reference using timestamped frame overlays/wipes and documented deviations. Do not claim exact cloning or pixel equivalence without measured evidence and rights.

Store templates in the existing project-scoped motion-graphics library. Do not put footage, transcripts, client branding, or private style profiles into this public template repository.

### 19.4 Automatic and manual template selection

Support two modes over the same library contract:

- **Automatic:** map transcript/storyboard semantic beats to candidate templates using purpose, inputs, format compatibility, language, duration, and style-profile fit. Return a ranked shortlist with rationale, confidence, and exclusions. Do not silently force a match when no template fits; propose a new template or use a simpler treatment.
- **Manual:** let the human select a template for a transcript range or storyboard scene. The agent adapts its content inputs (for example, two items to four) while preserving the approved design grammar and respecting the component's supported constraints.
- **Hybrid default:** automatically suggest candidates, then allow human override for high-impact scenes, low-confidence matches, brand-critical graphics, and rights-sensitive content.

Template adaptation must change semantic content and layout responsively, not merely replace strings. It must not invent facts, metrics, quotations, product UI, or icons with misleading meaning. Factual inputs require source evidence.

### 19.5 Capture a single reference segment

A user may identify a specific motion graphic by a start/end timestamp. The workflow should:
1. Validate the range against the source duration and confirm rights/permission.
2. Extract only that segment's event frames and keyframes using the adaptive inspection procedure.
3. Create a candidate template specification and editable reconstruction.
4. Generate a preview and source-vs-rebuild comparison.
5. Require human review before adding it to the approved library.

A browser extension or one-click capture UI is not a prerequisite. Start with a timestamped CLI/brief input and the existing media workflow. Build a browser extension only after repeated usage proves the need and a separate browser-permission/security review is complete.

### 19.6 Rough cut remains a separate editorial pass

Transcription and edit-template selection are different concerns. Before graphics are applied:
- Generate a timestamped transcript with word/segment confidence and source provenance.
- Propose an EDL for silence, false starts, repeated takes, and incomplete sentences.
- Keep source media immutable and cuts reversible.
- Use explicit thresholds and preserve meaningful pauses, breaths, emphasis, and intentional dramatic timing.
- Flag uncertain speech, overlapping speakers, missing context, or cuts that could alter meaning for human review.
- Never delete a take solely because an automated silence detector or language model labels it unnecessary.

A transcript provider is a replaceable adapter. Deepgram is a candidate because its API documents word-level start/end timestamps and confidence, but provider choice requires current privacy/retention review and language-specific golden samples. Verify current model-language compatibility before claiming a language is supported. See [Deepgram language support](https://developers.deepgram.com/docs/language) and [word/utterance timestamps](https://developers.deepgram.com/docs/utterances).

### 19.7 Reference retrieval tool policy

The default is user-provided local media or an official, rights-cleared source. yt-dlp may be evaluated only as an optional personal/private reference-inspection utility after reviewing its current source, version, dependencies, and security posture. Its maintainers explicitly state that commercial application and production use are unsupported; therefore it is not an approved production or client-work dependency. See the [yt-dlp repository and dependency guidance](https://github.com/yt-dlp/yt-dlp) and its [security policy](https://github.com/yt-dlp/yt-dlp/security).

If an operator uses an approved retrieval path:
- Allowlist source hosts and supported formats; reject arbitrary schemes, local-network destinations, playlists, and unexpected redirects.
- Do not use browser cookies, saved sessions, credentials, or account impersonation.
- Do not bypass DRM, paywalls, access controls, geographic restrictions, rate limits, or platform terms.
- Run retrieval in an isolated, resource-limited job with a fixed output directory, file-size/duration limits, timeout, cancellation, and hash/provenance recording.
- Reject path traversal and unsafe filenames; pass fixed argv arrays, never shell-concatenate URLs or metadata.
- If permission or platform compliance is unclear, stop and request a local authorized asset.

### 19.8 Clone-style job sequence and evidence

The complete job is:
1. Preflight target/reference compatibility, rights, output profile, and budget.
2. Inspect the reference coarsely, then refine detected events.
3. Produce the versioned style profile and template candidates.
4. Inspect the target, transcribe it, and propose a reviewable rough cut.
5. Map semantic beats to automatic/manual template selections.
6. Adapt templates to the target's actual content and format.
7. Render a short sample and obtain style/storyboard approval.
8. Render the complete edit with bounded resources.
9. Verify technical output, semantic correctness, style consistency, captions, audio, rights, and continuity.
10. Preserve the source, editable project, EDL, style profile, template references, render, logs, hashes, and human decisions.

A run is not complete unless evidence records:
- Reference and target hashes, source provenance, and inspection coverage.
- Style-profile/template-library versions and selected template IDs.
- Transcript/EDL provider and model versions, timestamp provenance, and human corrections.
- Semantic mapping rationale, confidence, and manual overrides.
- Renderer/tool versions, output profile, resource/cost measurements, and output hashes.
- Technical checks, independent visual/editorial review, rights status, and final human approval.

### 19.9 Future implementation work

These are additive refinements to the existing MMD roadmap. They remain **planned** until runtime evidence exists.

| Work item | Scope | Acceptance evidence | State |
|---|---|---|---|
| MMD-15 | Adaptive reference profiler and event index for stylized motion | Synthetic/rights-cleared clips with known transitions and pinned frame manifests; coverage/timestamp accuracy, event precision/recall, manually labeled camera/cut/motion samples, calibrated color/edge/geometry metrics, documented false positives/negatives, reproducible comparison report, and bounded resource use | Planned |
| MMD-16 | Style-clone job contract and format compatibility | Long-form/short-form fixtures, compatibility decisions, style-profile versioning, and no silent cross-format assumptions | Planned |
| MMD-17 | Automatic/manual template matching and adaptation | Golden semantic beats, ranked candidates, explicit no-match behavior, manual overrides, and layout adaptation tests | Planned |
| MMD-18 | Reference-segment capture and template promotion | Timestamp-range fixtures, rights gate, editable reconstruction, preview comparison, and approval record | Planned |
| MMD-19 | Transcription/retrieval adapter evaluation | Provider language/privacy/cost matrix; yt-dlp personal-use boundary; isolated retrieval tests; no mandatory dependency | Planned |

Do not build a browser extension, install a downloader/transcription package, add a schema, or add a new runtime before the smallest supervised pilot demonstrates a concrete gap in the current contracts.


## 22. Reference-driven UGC and advertising creative adaptation

This workflow adapts an authorized reference into a controlled set of original advertising creatives. It is not a permission bypass, a testimonial generator, or a method for copying another creator's protected expression. The reference may inform high-level format structure (for example: hook, demonstration, objection, proof, offer, and call to action); footage, scripts, distinctive creative elements, identity, voice, trademarks, and product claims require their own rights and factuality checks.

### 22.1 Inputs and immutable source record

Require a production brief containing:
- Source video, source hash, duration, dimensions, frame rate, audio tracks, inspection coverage, and the exact permitted use.
- Rights/consent records for footage, music, voice, likeness, location, logos, and product assets. Public availability or high view counts do not establish reuse rights.
- The intended product, approved product imagery/packaging, supported product facts, target audience, market, offer, destination, and campaign objective.
- Approved script/claims, mandatory disclosures, prohibited claims, platform format, language, budget, and human approver.
- Optional authorized character reference sheets and permitted transformation boundaries.

Keep the source immutable. Store derived assets, prompts, generation parameters, outputs, and approvals in the target project's media workspace. Record provider/model/version and actual credit or spend evidence per generation; never put credentials or private assets in this repository.

### 22.2 Analyze before adapting

1. Inspect the complete source within the provider's supported duration and format limits; do not assume the transcript's reported 4–30 second limit applies to other providers.
2. Segment the video into hook, context, demonstration, reaction, objection handling, evidence, offer, and call to action where present. Record timestamps, framing, shot changes, spoken claims, captions, product visibility, and audio characteristics.
3. Separate observable structure from inferred persuasion intent. Record uncertainty and inspection coverage.
4. Identify which elements are reusable as abstract format conventions and which are protected or identity-specific. Do not reproduce the original creator's exact script, distinctive performance, voice, face, branding, or footage without authorization.
5. Reject references whose source quality, rights, product relevance, claim substantiation, or technical compatibility is insufficient. Prefer clean, well-lit, simple footage when the selected transformation provider is sensitive to cuts, occlusion, motion, or poor lighting.

### 22.3 Transformation contract

Represent each adaptation as an explicit change set against a fixed source and approved brief:

| Dimension | Required contract |
|---|---|
| Presenter/person | Original, synthetic, or licensed identity; consent/authorization; reference asset revision; permitted appearance and voice changes |
| Product | Exact approved SKU/variant, packaging reference, visible product attributes, and substantiated claims; spoken copy and visuals must agree |
| Environment | Target setting, lighting, geometry, background constraints, and any misleading-context risk |
| Language/market | Target locale, native-reviewed script, units/currency, cultural adaptation, caption and RTL requirements, and market-specific disclosures |
| Offer/CTA | Approved price, availability, discount, destination and validity period; never invent scarcity or urgency |
| Format | Duration, aspect ratio, resolution, FPS, safe areas, captions, audio, platform and provider constraints |

Before generation, produce a previewable transformation plan. Show the proposed character and product references when identity or product appearance changes. Human approval is required for new likeness use, material script/claim changes, paid generation beyond the approved budget, and external publication.

### 22.4 Controlled creative experiments

Use a versioned experiment matrix. Change one independent variable per comparison when the objective is to attribute performance:

- Presenter test: hold product, script, environment, offer, audience, placement and spend conditions constant.
- Environment test: hold presenter, product and script constant.
- Product test: only when comparing genuinely interchangeable, approved products; update the script and claims as required and do not pretend this isolates a single visual variable if the spoken content also changes.
- Localization test: treat translation and cultural adaptation as a market-level treatment, not a cosmetic language swap.
- Hook or CTA test: change only the selected segment while preserving the remainder.

A full factorial or multivariate design is allowed when explicitly planned, sufficiently sampled, and analyzed with an appropriate method; do not claim one-variable attribution for a multi-variable change. Assign stable variant IDs, preserve the complete input/configuration snapshot, randomize or balance delivery where the platform allows, and record audience, placement, spend, impressions, conversions, attribution window, and measurement limitations.

Do not choose a winner from views or likes alone. Select metrics from the campaign objective (for example qualified conversion rate, cost per acquisition, retention, or revenue), define minimum sample and stopping rules before launch, and account for platform delivery bias and uncertainty. Store campaign analytics only in the owning project/system; the generic repository contains schemas and synthetic fixtures, never client or account data.

### 22.5 Advertising integrity, identity and localization gates

- Never fabricate a real person's endorsement, testimonial, experience, or product use. Synthetic presenters must not be presented as real customers.
- Obtain documented authorization for real-person likeness and voice transformations. Do not imitate a creator or public figure to imply endorsement.
- Substantiate objective, comparative, health, safety, cosmetic, environmental, and performance claims before use. A claim appearing in a source video or product package is not proof. For example, claims such as "works after one use", "non-toxic", or "enamel safe" require evidence appropriate to the exact product and market.
- Keep claims, demonstrations, packaging, subtitles, and spoken copy consistent. Never add unsupported before/after results, fabricated evidence, fake scarcity, or misleading discounts.
- Preserve legally required disclosures and platform synthetic-media labels. Human legal/compliance review is required when the applicable policy or jurisdiction is uncertain.
- For each target language, use a qualified native reviewer for meaning, idiom, pronunciation, subtitles, timing, typography, and market-specific claims. For Persian/Arabic and mixed RTL/LTR layouts, verify bidi ordering, shaping, digits, punctuation, and font glyph coverage in the rendered output.
- Verify music, footage, fonts, product imagery, and generated output rights independently. Provider output rights do not grant rights to the input reference.

### 22.6 Generation, review and delivery evidence

Run a low-cost sample before generating a batch. Validate:
- Source-to-output transformation traceability and approved change set.
- Presenter identity consistency and authorization.
- Product/SKU/packaging fidelity and spoken/visual claim consistency.
- Temporal continuity, lip-sync where applicable, hands/teeth/product interactions, text legibility, lighting, background artifacts and audio quality.
- Captions, language/RTL layout, disclosures, platform safe areas, duration and technical media metadata.
- Actual provider credits/spend, retries, failures, cancellation, and output hashes.

The independent reviewer must not be the sole builder. Record findings against exact timestamps and output revisions. Reject or regenerate only within the approved retry/cost cap. Preserve failed outputs when needed for audit, but do not publish them. Final delivery includes the approved media, source/asset provenance, script and claim evidence, variant matrix, QA report, actual cost, and human approval. Publishing and ad-account actions remain separate, explicitly authorized operations.

### 22.7 Future implementation work

| Work item | Scope | Acceptance evidence | State |
|---|---|---|---|
| MMD-20 | UGC/adaptation brief and transformation contract | Backward-compatible schema/fixtures for source rights, dimensions, claims, locale, product, presenter and change set | Planned |
| MMD-21 | Controlled creative variant and experiment record | Synthetic fixtures proving stable variant identity, one-variable comparisons, multi-variable caveats, metrics and stopping rules | Planned |
| MMD-22 | Advertising integrity and localization review | Claim/endorsement/disclosure gates, authorized-likeness fixtures, native-language and RTL golden tasks | Planned |
| MMD-23 | Provider adapter preflight and supervised pilot | Current provider capability/terms review, duration/format tests, cost evidence, quality review and rollback | Planned |

Implementation sequence: extend the existing production brief/evidence contract only where fields are missing; add schemas and synthetic fixtures; validate rights, claims, and experiment invariants before provider integration; reuse the current media execution boundary; then run a human-supervised pilot with rights-cleared assets. Do not install a provider MCP or third-party skill merely because a video demonstrates it. A provider adapter is eligible only after source, license/terms, privacy, security, language, quality, cost, and failure-mode review.

Rollback restores the last approved brief, script, asset set, and media profile. Never overwrite source footage or approved outputs during experimentation.


## 23. Narration-led prompt-to-video production and reusable style archetypes

This section captures a repeatable workflow demonstrated by prompt-driven short-form and documentary production tutorials. It extends the existing reference-style, transcript-alignment, creative-asset, EDL, and rendering contracts. It does not create a second media pipeline, a provider-specific skill, or a requirement that one model can render a complete MP4.

### 23.1 Canonical production sequence

Use a staged, revisioned workflow rather than one opaque prompt:

1. **Discover an original concept.** Generate a bounded set of candidate topics from the requested audience, domain, duration, and format. Each candidate must include a concise hook, why it is interesting, the evidence needed, and likely visual feasibility. Reject duplicate, misleading, unsafe, or unsupported ideas.
2. **Research and approve the topic.** For factual/history/science/medical/engineering subjects, collect primary or authoritative sources and attach claim-level provenance. Distinguish verified facts, estimates, contested claims, and illustrative simplifications. Do not treat model-generated scripts as fact-checking.
3. **Write a format-specific script.** Define the hook, narrative beats, one main idea per beat, payoff, target duration, spoken language, pronunciation notes, and claim/source references. The script is a versioned source artifact; later stages must not silently change its wording.
4. **Create a storyboard and shot plan.** Map each sentence or semantic beat to a scene, visual purpose, subject/action, composition, camera, duration, transition, caption, and required source asset. A sentence may need multiple shots and multiple sentences may share one shot; do not enforce a fixed cut interval when meaning or pacing disagrees.
5. **Produce narration.** Select an authorized voice and model, generate audio, inspect pronunciation and delivery, and retain the exact script revision and generation settings. For a line replacement, regenerate only the approved segment where technically feasible; preserve surrounding audio, timing, room tone, and speaker identity only with authorization.
6. **Align the timeline to audio.** Treat the approved audio as the timing reference. Use speech/word timestamps, pauses, speaker turns, emphasis, and musical events where relevant. Persist offsets and uncertainty. Captions, scene changes, visual actions, and sound effects must align to the actual audio, not approximate character counts or assumed speaking rates.
7. **Generate visual scenes.** Apply an approved style profile to each storyboard shot. Prefer editable source/compositions and deterministic renderers when appropriate; use image/video generation only through a verified, authorized adapter. Preserve character, environment, object, lighting, and spatial continuity across shots.
8. **Assemble and mix.** Produce a reviewable EDL/timeline, place narration, music and SFX on separate tracks where possible, apply loudness/ducking/fades, and render a low-cost sample before the complete output.
9. **Verify and deliver.** Run technical probes, inspect representative frames and transitions, listen to the complete export, verify caption timing and factual claims, compare against the approved brief, and obtain human approval. Deliver the final export together with editable source, provenance and evidence.

Every stage consumes immutable, revisioned inputs and emits identifiable outputs. A failed stage must resume from the last valid artifact rather than silently regenerating or overwriting upstream work.

### 23.2 Style archetypes as data, not separate agents

The following archetypes are starting points for original visual profiles. They describe broad production grammar, not permission to reproduce a creator's protected expression, characters, logos, exact compositions, scripts, or assets.

| Archetype | Reusable visual grammar | Important verification |
|---|---|---|
| Minimal 3D stick-figure explainer | Consistent simple characters, expressive poses, readable 3D sets, warm key light, restrained camera changes | Character proportions, pose/action readability, scene continuity |
| Archival documentary | Licensed archival imagery, maps, paper textures, dates, annotations, restrained motion | Source/date accuracy, image rights, map and label fidelity |
| Pixelated 3D mechanical explainer | 3D cutaways, deliberately pixelated rendering, gauges, labels, mechanical sound cues | Mechanical plausibility, scale, units, gauge synchronization |
| Block-based town narrative | Original block-based characters, recurring locations, simple geography, expressive staging | Character identity, spatial continuity, story causality |
| Realistic anatomical/scientific 3D | Anatomical cutaways, close-up detail, controlled lighting, clear educational labels | Scientific accuracy, uncertainty, non-diagnostic framing where applicable |
| Cinematic investigative documentary | Reconstructed environments, evidence inserts, maps, silhouettes/mannequins, restrained grade | Clear separation of documented fact and reconstruction; no invented evidence |
| Retro illustrated history | Original illustrated characters, ink texture, period-informed palette and motion | Historical clothing/setting accuracy and original character design |
| Flat-vector science explainer | Original vector characters, diagrams, bold color systems, animated numbers and labels | Quantitative accuracy, legibility, diagram scale and accessibility |
| Geographic map explainer | Verified map/satellite sources, borders, routes, labels, flags and camera paths | Geospatial accuracy, border/date context, imagery licensing |
| Low-poly retro narrative | Low-poly environments, intentionally constrained geometry, retro texture and typography | Intentional style consistency, readable captions and source-image rights |

A style profile should be a structured, project-scoped artifact with: profile ID/version; reference provenance and permitted use; target format; palette and typography tokens; character/environment constraints; camera and shot grammar; materials/lighting; motion and transition rules; caption placement/timing; audio treatment; accessibility requirements; renderer/provider compatibility; known limitations; and golden reference frames. Keep private reference videos, learned client styles, likeness data, and proprietary assets in the project workspace, not in this generic repository.

### 23.3 Prompt contracts and artifact boundaries

Prompts are versioned inputs to a workflow, not the workflow's source of truth. Store reusable prompt templates separately from project values and generated outputs. Each prompt contract should declare:

- Purpose, stage, version, required inputs, optional inputs, and output schema.
- The exact script, audio, style-profile, storyboard, and asset revisions it consumes.
- Output path/workspace, format, duration, dimensions, frame rate, and audio requirements.
- Tool/model capability assumptions and fallback behavior.
- Rights, factuality, privacy, cost, retry, and approval constraints.
- Required self-checks and independently verifiable evidence.

Do not place a full script, audio attachment, private reference, API key, or project-specific preference into the generic template repository. Avoid giant all-in-one prompts when separate script, storyboard, generation, assembly, and verification stages provide better retryability and evidence.

### 23.4 Scene generation and continuity controls

- Generate a scene manifest before expensive rendering. Each scene has stable ID, narration time range, source sentence/beat, visual intent, subject/action, style-profile version, prompt revision, required assets, output candidates, selected output hash, and review state.
- Reuse approved character/environment reference sheets only when rights and consent permit. Record which references are authoritative and which are merely illustrative.
- Use scene-specific prompts derived from the same style profile. Do not rely on repeated free-form descriptions to maintain continuity.
- Preserve the audio/script timeline as the canonical duration. Generated clips may be longer or shorter; trim, extend, or re-stage only through an explicit timeline decision.
- For generated scenes, inspect first/last frames, transitions, object/character consistency, camera direction, text rendering, and visual artifacts. A model's own claim that it checked frames is not verification evidence.
- Captions should be derived from the approved transcript/script, respect reading speed and safe areas, and be validated for language shaping, bidi/RTL, punctuation, and line breaks.
- Use sound effects to reinforce meaningful events, not mechanically on every cut. Music must not obscure narration; apply measured loudness and ducking.
- For factual visuals, prefer verified source imagery and labeled reconstructions. Do not fabricate archive photographs, scientific measurements, maps, evidence, quotations, or product UI.

### 23.5 Tool and runtime assessment

The tutorial's claims that a specific chat model can create a complete MP4, that a voice website is free/no-account, or that a render takes a fixed number of minutes are demonstrations, not stable capability guarantees. At implementation time, probe the connected model/client for file upload, audio understanding, code execution, filesystem access, renderer availability, output-size limits, and artifact download. Record actual latency, quality, cost, and failure evidence.

Reuse the existing tool boundaries:
- ElevenCreative is an optional hosted creative adapter specified by the separate ElevenCreative integration contract; connection and OAuth remain user-authorized.
- Existing media execution and FFmpeg/ffprobe remain responsible for deterministic inspection, assembly, and technical verification where suitable.
- HTML/CSS/JavaScript/TypeScript/SVG remain suitable for editable graphics and code-driven animation; Python remains optional for analysis utilities.
- Image/video generation providers and external TTS sites remain optional adapters, never implicit dependencies of the generic pack.
- The agent must fall back to a storyboard/EDL plus editable source or a clear capability report when it cannot produce or verify the requested MP4.

Do not install an external voice site, MCP server, renderer, skill, package, or model merely because it appears in a tutorial. Evaluate provenance, license/terms, permissions, privacy/retention, supported languages, cost, compatibility, security, and a representative golden task first.

### 23.6 Bounded quality gates and failure handling

| Gate | Required evidence | Stop condition |
|---|---|---|
| Concept/script | Topic approval, source-backed claims, script revision and target duration | Unsupported or disputed material has no qualified review |
| Audio | Authorized voice, approved script hash, listen-through, pronunciation and timing evidence | Voice/likeness consent missing or speech quality unacceptable |
| Storyboard/style | Scene manifest, profile version, reference provenance and human-selected sample | Style conflicts, continuity failure, or factual visual ambiguity |
| Sample render | Representative scenes, audio sync, captions, technical probe and cost estimate | Critical artifact, timing, rights or accessibility defect |
| Full render | Output hash, ffprobe report, full listen-through, frame review, actual cost and logs | Failed technical check, budget breach or unreviewed critical defect |
| Delivery | Independent QA, revision-bound approval, editable assets and provenance bundle | Missing approval, unresolved high-severity issue, or incomplete evidence |

Retries must be bounded and idempotent. Poll an existing asynchronous generation instead of starting duplicates. Cache only outputs whose complete input fingerprint matches; invalidate dependent scenes when script, audio, style profile, prompt, source asset, model version, or rendering parameters change. Preserve source assets and approved revisions; rollback means selecting the previous approved artifact, not destructively replacing it.

### 23.7 Implementation sequence and acceptance

| Phase | Scope | Acceptance evidence | State |
|---|---|---|---|
| NPV-1 | Extend the existing production brief and scene-manifest contract for script/audio/style/timeline linkage | Schema fixtures, stable IDs, revision/hash linkage and invalid-case tests | Planned |
| NPV-2 | Add prompt-template and style-profile examples for the ten broad archetypes | Original sanitized examples, provenance/license metadata, schema validation | Planned |
| NPV-3 | Add narration-alignment and scene-timing adapter contract | Synthetic timestamp fixtures for speech, pauses, word captions and SFX; offset tests | Planned |
| NPV-4 | Add staged scene-generation adapter and sample-render gate | Mock provider tests, idempotency, cancellation, budget and retry tests | Planned |
| NPV-5 | Add independent visual/audio/factual QA and evidence bundle | Golden tasks, reviewer independence, regression thresholds and report fixtures | Planned |
| NPV-6 | Run a supervised end-to-end pilot | Rights-cleared source media, approved voice, actual provider/tool versions, measured cost/latency, human QA and rollback evidence | Planned |

Extend the existing Media Production schemas, skill, registry, installer and execution boundaries only where a demonstrated field or contract is missing. Do not create a new orchestrator, task ledger, provider router, renderer framework, language runtime, or parallel skill registry. These phases are specifications, not implemented runtime features.


### 23.8 Narration-locked 2D/2.5D animated explainers

Use this profile for faceless educational and financial-story videos built from recurring illustrated or simple 3D characters. It is a specialized production mode within the existing narration-led workflow, not a separate pipeline or skill.

1. **Approve research and script first.** Generate topic candidates with a hook, viewer payoff, visual feasibility, and source requirements. For factual stories, maintain a claim ledger linking every material statement to credible sources. Label estimates, uncertainty, reconstructions, and illustrative simplifications. A catchy hook never overrides factual accuracy.
2. **Freeze the narration source.** Keep the approved editorial script and clean spoken script as revisioned artifacts. Generate or record narration from that exact text. Store script revision/hash, audio hash, voice/model/settings, language, and pronunciation corrections. If the speaker changes wording, pauses materially, or re-records a segment, invalidate and regenerate dependent alignment artifacts rather than silently preserving stale timings.
3. **Align words and semantic events to the actual audio.** Prefer word-level start/end timestamps from a verified transcription/forced-alignment adapter; retain confidence and uncertainty. If only segment-level timestamps are available, do not fabricate word timing. Build a cue map that links timestamp ranges to spoken words, sentence/semantic beat IDs, emphasis, pauses, speaker turns, and meaningful sound events. Visual changes should follow semantic emphasis and story causality—not mechanically change on every word.
4. **Compile a scene and animation manifest.** Each scene has stable IDs, narration/audio range, source sentence and claim IDs, character IDs, pose/expression/action, props/labels, background, lighting, camera framing/movement, caption text, sound-effect cue, transition, style-profile version, and expected hold duration. Use reusable character rigs/components and explicit continuity constraints. Keep scene timing derived from audio/frame timestamps, never guessed from script word count alone.
5. **Use an explicit visual grammar.** Define character proportions, palette, typography, line weight, facial expressions, pose vocabulary, head/body idle motion, mouth movement where appropriate, prop behavior, lighting, camera rules, and background density in a project-scoped style profile. Use original or authorized designs; broad stylistic attributes may be learned from references, but do not copy protected characters, exact compositions, logos, scripts, or assets.
6. **Review before expensive rendering.** Generate storyboard frames and contact sheets for every scene/shot, including scene IDs and time ranges. Check that labels do not cover important objects, characters remain consistent, empty holds are intentional, visual density supports narration, captions are readable, and scene transitions make sense. Record defects against the storyboard revision and fix the plan before full rendering. A model's assertion that it reviewed its own output is not independent evidence.
7. **Render and verify the complete sequence.** Use the selected existing renderer and deterministic timeline where suitable. Mix narration, music, and SFX as separate controllable tracks; duck music under speech. Verify word/scene/caption/SFX alignment against the approved audio, frame count, duration, blank frames, clipping, missing assets, glyph shaping, loudness, and audio/video synchronization. Inspect the complete video and representative frames, not only the contact sheet.
8. **Preserve provenance and approvals.** Store project-specific scripts, audio, references, style profiles, generated assets, contact sheets, renders, and review notes in the project media workspace. Record source and output hashes, tool/model versions, actual render time/cost, retries, and human decisions. Final delivery and publication remain separately approved.

**Important timing rule:** word timestamps are synchronization evidence, not a command to animate every word. Use semantic beats, emphasis, and intentional holds to preserve visual clarity and pacing. Never alter approved narration to fit a generated animation without a reviewed script revision and regenerated audio/alignment.

#### Future acceptance work

Extend NPV-1, NPV-3, and NPV-5 rather than adding a second runtime:
- NPV-1 fixtures must cover script/audio revision linkage, stable scene/character IDs, and invalidation when narration changes.
- NPV-3 fixtures must cover word-level and segment-level timestamps, confidence/uncertainty, pauses, semantic cue mapping, and audio-offset/frame-rate conversion.
- NPV-5 golden tasks must include contact-sheet review defects (overlapping labels, inconsistent characters, excessive empty holds), complete-sequence audio/video checks, caption readability, and independent reviewer evidence.

These are planned acceptance requirements. No word-aligner, cartoon renderer, animation rig, TTS provider, or new language runtime is installed or claimed as implemented.


### 23.9 Documentary asset intake, isolated production sessions, and recoverable segments

This operational profile captures the documentary tutorial's useful production controls without treating its specific chat UI, ZIP workflow, session-saving percentage, or two-minute duration as universal platform behavior.

**Asset intake must be staged and auditable:**

1. Create a project-local intake manifest before collecting media. Give every required item a stable logical asset ID, scene/claim association, expected media type, descriptive filename, source URL or origin, creator/rights status, and whether it is required or optional.
2. Accept uploads in bounded batches when the provider limits attachments. Each batch records a batch ID, expected item count, received filenames, byte sizes, SHA-256 hashes, and ingest timestamp. A batch is not complete merely because the upload request succeeded.
3. Treat ZIP and other archives as untrusted. Extract only in a quarantined project workspace after rejecting absolute paths, traversal, symlinks/hardlinks, duplicate destinations, excessive member counts, decompression bombs, and files outside configured size/type limits. Never execute archive contents.
4. Match files by stable asset ID or an explicit manifest mapping; filenames are helpful labels, not the sole identity mechanism. Detect duplicates by content hash, preserve original bytes, and record any conversion as a derived artifact.
5. Keep intake and production as separate states. While batches are arriving, inventory and validate only; do not begin an expensive render until the operator explicitly starts production and all required assets are present or waived. Missing/ambiguous assets block only the dependent scenes where possible.
6. Keep unknown rights, consent, provenance, or factual status visible. A downloaded image is not automatically licensed for reuse, and generated/illustrative imagery must not be presented as historical evidence.

**Session and context boundaries:**

- Use one bounded production task/session per deliverable when that reduces unrelated history and makes recovery easier. Do not promise a fixed token or subscription saving.
- Durable state belongs in project artifacts, not chat history: approved brief, research claim ledger, script/audio revisions, asset manifest, scene manifest, style profile, EDL, decisions, checkpoints, and evidence.
- A fresh session must receive a compact, revision-bound handoff that points to those artifacts and states current stage, completed work, blockers, next action, budget, and approval status. Never require re-uploading unchanged source assets when the project workspace already contains verified copies.
- Session reset or context compaction must not erase approvals, source provenance, unresolved findings, or the exact artifact revisions being used.

**Segmented production and recovery:**

- Split long narration/render jobs at semantic scene or provider/runtime boundaries. Two minutes may be a starting heuristic for a constrained session, not a hard limit; select segment duration from measured runtime limits, memory, output-size constraints, and recovery cost.
- Each segment has a stable ID, source time range, script/audio hash, scene IDs, input fingerprint, renderer/provider version, output hash, status, and independent technical/visual/audio QA.
- Resume only from a validated checkpoint whose complete input fingerprint still matches. If script, narration, source assets, alignment, style profile, prompts, or render settings change, invalidate only dependent segments and downstream assembly artifacts.
- Assemble approved segments deterministically. Verify ordering, frame-rate/timebase compatibility, audio continuity, boundary gaps/overlaps, loudness, total duration, and final synchronization; inspect the assembled sequence, not only individual clips.
- Preserve partial outputs and logs on failure. Retries are bounded and idempotent; never overwrite the last approved render. A segment failure must not force regeneration of unrelated verified segments.

#### Additional acceptance work

| Work item | Scope | Acceptance evidence | State |
|---|---|---|---|
| NPV-7 | Staged, secure batch asset intake and completeness tracking | Archive traversal/symlink/bomb fixtures; hash/dedup tests; manifest-to-scene coverage; missing/duplicate/unknown-rights cases; explicit production-start gate | Planned |
| NPV-8 | Resumable segmented rendering and deterministic reassembly | Stable segment IDs/fingerprints; stale-input invalidation; crash/resume fixtures; boundary sync/loudness/duration tests; preservation of last approved output | Planned |

These requirements extend the existing NPV workflow and media workspace. They do not justify another chat orchestrator, project database, asset library, renderer, or provider integration.


## 24. Multi-reference creator-style profiling and reusable style sheets

This section adds the capability demonstrated by workflows that analyze several short-form reference videos, consolidate recurring editing rules, approve a reusable style sheet once, and apply that profile to later original productions. It extends the existing reference-style, frame-profiler, style-profile, EDL, motion-library, and renderer contracts. It does not introduce another skill registry, style database, renderer, or orchestration runtime.

### 24.1 Reference set and sampling strategy

- Accept approximately five representative reels as a practical starting point. Five is a sampling heuristic, not a hard minimum or proof of representativeness. Permit fewer authorized examples and request more when the style is inconsistent or references cover different formats.
- Record each reference's source, owner/authorization, permitted use, content hash, duration, dimensions, actual/variable frame rate, audio presence, language, and known editing context.
- Prefer references from the same creator, series, platform format, and production period. Flag references that appear to belong to another campaign or visual identity instead of silently averaging them.
- Use adaptive coarse-to-fine sampling: initial temporal coverage across every reference, then denser sampling around cuts, caption changes, graphic entrances/exits, camera changes, audio accents, and detected events. Record exact timestamps and inspected coverage; one frame per second is not sufficient for every fast-motion task.
- Reuse the isolated FFmpeg/ffprobe workbench for probing, extraction, contact sheets, and audio separation. OCR, visual-language interpretation, cut detection, optical flow, and audio analysis are optional adapters; report confidence and failure modes.
- Prefer user-supplied local files or an approved rights-compliant ingestion path. Never bypass platform access controls or use an unreviewed downloader. Do not use proxies, anti-detect browsers, account rotation, or automation to evade platform limits, identity checks, enforcement, or monetization rules. Do not automate views, likes, comments, subscriptions, or other engagement. Treat media and embedded metadata as untrusted input.

### 24.2 Evidence-backed style extraction

Create timestamped observations for each reference before synthesizing a shared profile. Measure or estimate:

- **Editing rhythm:** cut timestamps, shot-duration distribution, cuts per minute, pauses, speed changes, and pacing around semantic beats.
- **Typography and captions:** font-family candidates (not unsupported claims of exact identity), weight, size relative to frame height, line count, word highlighting, stroke/shadow, alignment, safe-area placement, and entrance/exit behavior.
- **Visual system:** sampled palette with confidence, background/surface treatment, contrast, shapes, borders, graphic density, layout/grid, and recurring visual hierarchy.
- **Motion grammar:** zoom/pan direction and magnitude, easing, entrance/exit patterns, transition duration, motion blur, tracking/anchoring, and synchronization with spoken emphasis.
- **Composition and camera:** shot scale, subject position, headroom, reframing, camera movement, overlays, split screens, and foreground/background treatment.
- **Audio treatment:** speech/music/SFX relationships, accent placement, loudness transitions, ducking, silence, and synchronization with visual events.
- **Recurring patterns:** broad production techniques supported by multiple timestamps. Do not reproduce logos, watermarks, exact graphic assets, scripts, footage, likenesses, or distinctive protected expression.

Mark every observation as measured, inferred, or unknown. Include reference ID, timestamp(s), confidence, and reviewer corrections. A raster frame rarely proves exact font identity, effect settings, keyframe curves, or editing software; retain candidates and uncertainty rather than inventing precision.

### 24.3 Cross-reference synthesis and conflict handling

Produce three layers:

1. **Shared style grammar:** recurring characteristics supported by multiple references, with frequency/range and evidence.
2. **Variant rules:** intentional differences by topic, format, scene type, emotional intensity, or platform. Preserve these as selectable variants rather than averaging them away.
3. **Uncertain/outlier observations:** one-off effects, ambiguous measurements, contradictory references, and weakly supported guesses. Keep them out of the default profile until reviewed.

Use transparent evidence-weighted synthesis. Do not let one visually striking reel dominate. Where references conflict, show alternatives and ask for a human decision; never silently decide which contradictory style is canonical.

### 24.4 Reusable style-sheet contract

Extend the existing project-scoped style-profile contract rather than creating a parallel format. Include:

- Stable profile ID, semantic name, schema version, revision, status (draft, approved, superseded, archived), and timestamps.
- Reference manifest with hashes, rights/consent state, provenance, source IDs, and analyzed timestamp ranges.
- Shared design tokens: palette, typography candidates, spacing/grid, scale units, safe areas, graphic primitives, and caption rules.
- Editing grammar: shot-duration and cut-density ranges, transition/easing vocabulary, zoom/movement envelopes, emphasis rules, and audio/visual synchronization conventions.
- Variant profiles and applicability constraints for aspect ratio, platform, duration, content category, and language.
- Observation-level evidence links, confidence, uncertainty, and reviewer decisions.
- Renderer/tool compatibility, required fonts/assets, known limitations, golden preview frames, and change history.

Keep approved profiles in the target project's private media workspace. The generic Brain/AI repository may contain only schemas, synthetic examples, and sanitized guidance. Do not commit learned creator profiles, private reference media, hashes exposing private assets, client brand tokens, or proprietary fonts/assets to the public template.

### 24.5 Approval and repeat production

1. Analyze the reference set and show contact sheets, per-reference observations, cross-reference synthesis, and the proposed style sheet.
2. Produce a short original-content proof render using the existing renderer and new assets. Compare representative frames and timing against approved observations.
3. Collect human corrections and resolve conflicts. Approval binds to the exact profile revision/hash and reference manifest.
4. Promote the approved profile to project-local reusable status. Future jobs explicitly select profile ID and revision; they must not silently use the latest profile.
5. Adapt the profile to the new approved script/storyboard, brand assets, target format, and semantic timing. Reuse broad grammar, not reference content or exact shot sequences.
6. Generate a low-cost sample, inspect it independently, and only then proceed to a full render within approved cost/time/retry budgets.
7. Record profile revision, production brief, EDL, renderer/tool versions, output hashes, QA findings, and approval with each production artifact.

Profile changes create a new revision. Never rewrite an approved profile in place or automatically learn from a render without review. A failed or rejected revision must not alter prior approved productions.

### 24.6 Third-party skill and application assessment

The following projects are research candidates, not installed dependencies:

| Candidate | Verified repository characteristics | Decision for this template |
|---|---|---|
| [claude-copy-style](https://github.com/jasonc00person/claude-copy-style) | MIT-licensed repository; local Node.js/FFmpeg workflow; optional yt-dlp ingestion; HyperFrames sample rendering; documented style card and short proof render. Its README explicitly excludes applying the style to existing footage and persistent preset reuse. | Reuse workflow ideas. Do not vendor or install a second skill; existing Media Production and Video Editing skills own this capability. Review scripts and downloader separately before local adoption. |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | Apache-2.0 repository; editable HTML motion projects, Motion.md, Studio timeline, and an agent skill. Its current installation guide defaults to hosted Streamable HTTP MCP with OAuth 2.1 and says not to install a local runtime for that cloud path. | Keep as an optional full-studio integration candidate. Do not connect its hosted MCP or send reference videos/assets until endpoint, data transfer, retention/residency, OAuth scopes, and account/cost implications are explicitly approved. Assess self-hosted operation separately. |

Do not run unpinned npx installers or copy third-party skills into a global skills directory. Before adoption, pin a reviewed release/commit, inspect scripts and transitive dependencies, check license/NOTICE and model/asset terms, run in a disposable isolated workspace, record network destinations and file writes, and perform a representative smoke test. Keep accepted adapters behind existing Media Production and AI Coding Hub boundaries. Avoid duplicate renderers or MCP tools.

The inspected OpenMotion README advertises English, Chinese, and Japanese documentation and a broader agent wall; its install guide lists UI language codes zh, en, ja, ko, fr, es, and pt. Neither claim establishes Persian/Arabic caption or generated-video quality. The Copy Video Style README does not publish a formal language compatibility matrix. Spoken-language, transcription, OCR, and UI localization are separate capabilities.

### 24.7 Language and implementation compatibility

No new programming language is required. Reuse Node.js/TypeScript/JavaScript for workflow orchestration, profile validation, timeline contracts, and adapters; HTML/CSS for composition; SVG for vector graphics; FFmpeg/ffprobe for media probing, extraction, transcoding, and verification; and Python only for optional analysis utilities.

Keep programming-language support distinct from spoken-language support. For Persian/Arabic and mixed RTL/LTR output, test shaping, bidi ordering, punctuation, numerals, mixed-script text, font glyph coverage, caption reading speed, and safe-area placement in rendered frames. Require native-speaker review and golden fixtures. For all other target languages, use the same language-specific golden-task approach; never infer support from README language or general model vision capability.

### 24.8 Implementation milestones and acceptance criteria

| ID | Scope | Acceptance evidence | State |
|---|---|---|---|
| MMD-24 | Multi-reference profile schema/fixtures and deterministic evidence links | Valid/invalid synthetic profile fixtures; stable IDs; hashes/revisions; rights metadata; no private media in fixtures | Planned |
| MMD-25 | Multi-reference sampling and synthesis workflow | Synthetic multi-reel fixture with cut/typography/motion/audio observations, conflict handling, coverage report, and confidence | Planned |
| MMD-26 | Approval and project-local profile reuse | Revision-bound approval, immutable prior revisions, explicit profile selection, and rollback tests | Planned |
| MMD-27 | Independent style-conformance evaluation | Golden reference/target pairs, timestamped visual comparison, human rubric, measurable thresholds, and regression report | Planned |
| MMD-28 | Optional OpenMotion/Copy Video Style compatibility pilot | Pinned source, license/security/privacy review, isolated smoke test, supported-agent matrix, data-flow review, and explicit go/no-go decision | Planned |

Implementation order: reconcile the existing profile schema and MMD roadmap; add synthetic contracts and validation; implement multi-reference analysis using the existing media workbench; implement project-local profile persistence and revision-bound approval; add independent golden-task evaluation; only then decide whether an external adapter provides enough measured benefit to justify integration.

**Current status:** specification and skill-routing extension only. No external skill, MCP server, package, account, credential, hosted endpoint, or video renderer was installed or connected. No real reference reels were analyzed. MMD-24–MMD-28 remain planned until acceptance evidence exists.

## 25. AI-presenter and continuous cinematic-sequence workflow

This section captures a specific production pattern: create a believable presenter/character sequence in which the environment, additional characters, camera movement, dialogue and sound evolve as one coherent story. It complements section 23's narration-led scene pipeline and the existing reference-style workflow. It does not assume that any provider can reliably generate a fixed 30-second clip or synchronized audio in one pass.

### 24.1 Sequence design

Use this workflow for AI presenters, authorized digital doubles, fictional hosts, cinematic explainers and short narrative scenes.

1. Define the audience hook and the single reveal or transformation that makes the sequence worth watching.
2. Write the complete short story before opening a generation tool: opening state, presenter action, reveal, environmental change, secondary-character entrance, camera move and ending.
3. Build a beat map with explicit time ranges, dialogue, actor blocking, environment state, camera path, audio cues and transition intent. A beat must be understandable without relying on the prompt writer's unstated assumptions.
4. Review the beat map and a low-cost storyboard/animatic. Validate dialogue length, physical plausibility, screen direction, spatial continuity and total duration.
5. Produce continuity references, record authorized voice/audio, and compile a chronological provider prompt from the approved artifacts.
6. Generate a short sample or full sequence according to verified provider limits and cost; inspect, correct, select takes and finish through the existing EDL/editor workflow.

### 24.2 Beat-map fields for continuous sequences

Each beat should include:

| Field | Requirement |
|---|---|
| beat_id | Stable ID within the sequence |
| start_ms, end_ms | Intended timing; non-overlapping unless an explicit overlap is required |
| story_purpose | Hook, explanation, reveal, reaction, transition or payoff |
| speaker_id, dialogue_line_id | Explicit speaker and structured dialogue reference |
| character_state | Position, facing, pose, wardrobe, props and action |
| environment_state | Location, landmarks, lighting and any intentional transformation |
| camera | Shot size, position, lens/look if relevant, movement path, focus and end state |
| audio_cues | Dialogue, ambience, music, SFX and silence with timing |
| reference_ids | Character, location, motion or style references and their intended authority |
| transition | How this beat enters/exits and what must remain continuous |
| review_checks | Identity, spatial continuity, timing, lip-sync, motion and factuality checks |

The sum of beat durations must fit the approved sequence duration within a documented tolerance. Dialogue must fit natural speaking speed; do not compress or rewrite approved words silently to satisfy a clip limit.

### 24.3 Character and location reference sheets

For an authorized principal presenter, prepare a compact character sheet with consistent face close-ups, front/side/three-quarter views and full-body/wardrobe references where needed. Keep identity, body proportions, clothing, accessories and lighting reasonably consistent. Use only the views needed for the planned shots; more images do not automatically improve identity fidelity.

For recurring locations, prepare a location sheet showing the same environment from useful angles. Record architectural/material details, fixed landmarks, geometry, layout, lighting, palette, weather and camera axes. Explicitly label which properties are invariants and which are allowed to transform during the story.

Secondary fictional characters may use text-only descriptions when they are incidental and the provider maintains them adequately. Add reference assets only when a recurring identity or observed continuity defect justifies the extra cost.

All recognizable likeness references require documented authorization for the intended generation and distribution. Store reference files and consent evidence in the project-private workspace, not in this template repository.

### 24.4 Dialogue and sound plan

Choose the audio path per speaker and per scene:

- Native speech/audio generation when the selected provider supports reliable dialogue timing, speaker distinction and required language.
- Recorded dialogue references when exact wording, a specific authorized voice, pronunciation or performance matters.
- Separate post-production audio when generated audio is inconsistent or precise mixing is required.

Maintain structured dialogue lines with stable IDs, exact text, speaker, intended delivery, timing and source/authorization. The model may co-generate music and effects, but the final edit must still be reviewed for intelligibility, unwanted artifacts, music masking, timing and loudness. Hybrid recorded and generated voices are permitted only with clear speaker attribution, rights and disclosure review.

### 24.5 Camera and environment motion references

When the desired camera move or spatial transformation is difficult to express in words, supply a short, rights-cleared motion reference or create an original animatic. Record the exact reference interval and describe the movement that should transfer: camera rotation, dolly, orbit, crane, object motion, geometry transformation, actor blocking or a combination.

A reference clip communicates motion; a character sheet communicates identity; a location sheet communicates environment. Do not expect one reference to solve all three. Attach only the relevant references and state their role in the prompt. If the generated movement remains wrong, isolate the failed dimension and replace or refine that reference rather than appending vague adjectives.

Never use a copyrighted film scene as a generation reference without the necessary rights. Public availability is not authorization. If no suitable licensed clip exists, use a self-authored animatic, a diagram or a motion-capture preview.

### 24.6 Chronological prompt compilation and one-pass claims

The provider prompt is generated from the approved beat map and continuity package. It must describe the sequence chronologically, including who is visible, who speaks, what changes, where the camera moves, and what must stay fixed. Preserve the source artifact IDs and prompt version in the generation manifest.

One-pass audio/video generation is an optional optimization, not a workflow dependency. Before using it, verify the provider's current maximum duration, audio-generation behavior, reference-image/video support, language/speaker constraints, output format and pricing. If the provider cannot support the complete sequence, split at approved beat boundaries and preserve continuity through shared references and explicit start/end states.

### 24.7 Quality gates and failure diagnosis

Review the complete sequence, not only attractive still frames. Check:
- Principal identity, wardrobe and body continuity.
- Location geometry, landmarks, lighting and spatial consistency.
- Character blocking, entrances/exits, screen direction and physical interaction.
- Camera path, timing, transitions and unintended geometry warping.
- Exact dialogue, speaker attribution, lip-sync, pronunciation and audio quality.
- Visual artifacts, generated text, factual accuracy, disclosures and rights.

Classify each defect before revising:
- Wrong story/timing → revise the beat map.
- Wrong identity/appearance → revise authorized character references.
- Wrong environment/layout → revise location references.
- Wrong camera/object motion → revise the motion reference or camera specification.
- Wrong speech/performance → revise the dialogue/audio path.
- Wrong edit/pacing/mix → revise the EDL and post-production, not the generation prompt.

Record defect timestamps, prompt/reference revisions, retry count, cost and outcome. Keep retries bounded. Human approval is required before expensive generation, external upload, publication or use of an identifiable person's likeness/voice.

### 24.8 Future implementation work

| Work item | Scope | Acceptance evidence | State |
|---|---|---|---|
| GENVID-1 | Beat-map schema and validator | Synthetic fixtures for timing, speaker references, camera paths, continuity and total-duration constraints | Planned |
| GENVID-2 | Character/location continuity manifest | Project-private reference manifest, consent/provenance metadata and stable invariant fields | Planned |
| GENVID-3 | Dialogue/audio cue contract | Native, recorded-reference and post-production fixtures with line/timestamp and speaker checks | Planned |
| GENVID-4 | Motion-reference manifest and prompt compiler | Rights-aware reference metadata and deterministic chronological prompt projection from approved beats | Planned |
| GENVID-5 | Provider capability and supervised sequence pilot | Current capability matrix, bounded cost/retries, rights-cleared samples and independent audiovisual QA | Planned |

Reuse the existing Media Production pack, media-production skill, Video Editing EDL, provider routing, media execution boundary and approval/evidence contracts. Do not add a separate agent team, provider integration, renderer, programming language, MCP server or account connection for this workflow. All GENVID work remains planned until schema tests, provider evidence and a supervised pilot pass.



## 26. External agent-video skills: capability and compatibility assessment

The supplied skills roundup identifies eight separate capabilities. They are useful reference implementations, not eight required dependencies and not a replacement for the existing Media Production pipeline. The assessment below is based on upstream README, package/runtime metadata, and repository LICENSE files inspected on 2026-12-10. Re-check the exact commit, dependency tree, release activity, security posture, model/asset terms, and platform compatibility before adoption.

| Upstream project | Distinct responsibility | Observed language/runtime and prerequisites | License observed | Integration decision |
|---|---|---|---|---|
| [huashu-motion](https://github.com/alchaincyf/huashu-motion) | Code-driven launch films, score/music-first beat timing, browser review/editor, frame-bound comments | Node.js >=22; JavaScript/TypeScript-oriented local CLI and renderer; agent-skill interfaces include Claude Code and other coding agents per README | MIT | **Highest-value launch-film candidate.** Evaluate as an optional renderer/production tool, not a second orchestrator. Compare its local renderer and review surface with the existing OpenMontage/HyperFrames path before adoption. |
| [rossark-motion-skill](https://github.com/rossark0/rossark-motion-skill) | Natural character, mascot, icon and SVG animation; project-local motion notes | React Native templates in TypeScript/TSX and SwiftUI templates in Swift; Python utilities for frame/contact-sheet analysis; shell tooling | MIT | **Useful specialist technique library.** Reuse the motion principles and project-local constraints where relevant. Its Swift examples do not justify a new Swift skill; route through existing mobile/language capability guidance. |
| [take-one](https://github.com/talsiach/take-one) | End-to-end short film/launch ad: strategy, concept, storyboard, voice, music, edit and review | Node.js >=18, Google Chrome, FFmpeg, Playwright; primarily Claude Code workflow; optional external image/video/voice provider accounts | MIT | **Broad creative pipeline candidate, but overlaps orchestration.** Do not run beside OpenMontage as a second production orchestrator. Evaluate only as a self-contained alternative for a bounded pilot, with provider spend and external data flow disabled until approved. |
| [reanimate](https://github.com/NiazMorshed2007/reanimate) | Frame-by-frame reference animation analysis, rebuild, side-by-side measurement and bounded correction | Bun >=1.1, Playwright/Chromium and downloaded FFmpeg; builds with the target project's CSS, Framer Motion, GSAP or Three.js; README reports macOS/Linux support and Windows untested | MIT | **Strong optional visual-regression/reference tool.** Restrict use to references the user is authorized to analyze; reproduce general motion principles, not protected brand identity or distinctive assets. Verify compatibility with the project's installed FFmpeg version; upstream examples may require FFmpeg flag updates. |
| [argo](https://github.com/shreyaskarnik/argo) | Turns Playwright scripts into narrated, scene-timed product-demo videos | TypeScript/Node.js CLI, Playwright, Chromium, FFmpeg; local Kokoro TTS or optional hosted TTS providers | MIT | **Best product-demo pilot candidate.** Reuse existing E2E flows as source scripts. Keep test credentials and private data out of recordings; use seeded demo data and a dedicated test account. |
| [explainroo](https://github.com/vincentsch/explainroo) | Scripted explainers with local voice, word alignment, scene rendering, captions and verification | Node.js >=20.11, Playwright/Chrome, FFmpeg; Kokoro local TTS and Whisper-based word timing; optional external voices; README lists English, Spanish, French, Italian, Brazilian Portuguese, Hindi, Japanese and Mandarin for Kokoro | MIT | **Best local explainer candidate.** Attractive for low recurring provider cost, but model downloads, machine storage, pronunciation, RTL shaping and Persian support need separate tests. German requires a different voice path according to its README. |
| [video-director](https://github.com/win4r/video-director) | Video treatment, timeline preflight and rendered-video QA (text size/contrast, flashes, cuts, freezes, loudness, contact sheets) | Python 3 with NumPy/Pillow; FFmpeg/ffprobe; Node + Playwright/Chromium for HTML rendering; supports HTML, Canvas, SVG, Three.js, GSAP and Remotion; README recommends Claude Opus 5.5 | MIT | **Strongest director/QA rubric candidate.** Reuse its measurable checks and evaluation ideas behind the existing Review Loop; do not hard-code its preferred model or duplicate the media workflow. |
| [earshot](https://github.com/Leonxlnx/earshot) | Sound-effect search/generation, audio description, soundtrack analysis and optional listening-based matching | Python >=3.10, CPU-only base; NumPy/SciPy/soundfile/soxr/numba; FFmpeg for some formats/video; optional MCP and listening extras (README reports ~1.1 GB model download and ~2.2 GB disk for listening extras) | MIT | **Valuable optional audio QA capability, with a resource/privacy gate.** Start with offline sound generation/description only. Do not enable optional LLM/listening upload paths until their data destinations are inspected; the README describes an optional Google upload path. |

### 26.1 Capability routing: choose one tool for one job

| Production need | Preferred existing owner / candidate | Do not do |
|---|---|---|
| Full production lifecycle, approvals, evidence and tool selection | Existing Media Production + Engineering OS + selected OpenMontage path | Add a second orchestrator by default |
| Code-driven launch film with music/beat design | Evaluate huashu-motion | Assume every product needs a launch-film renderer |
| Story-led ad or creative short film | Evaluate Take One as an alternative pipeline | Run Take One and OpenMontage as competing owners of one run |
| Mascot, icon or illustrated character animation | Existing project renderer + Rossark motion principles | Add Swift/React Native dependencies to a web project unnecessarily |
| Authorized reference animation reconstruction | Reanimate as an isolated comparison tool | Copy logos, brand assets, or protected visual identity without rights |
| Product walkthrough from real application behavior | Argo using approved Playwright tests | Record production data, real customer accounts or secrets |
| Narrated tutorial/explainer | Explainroo as a local-first candidate | Assume its listed languages prove Persian/Arabic or every locale works |
| Plan/render quality gate | Video Director checks + existing independent Review Loop | Let the builder be its own final reviewer |
| Sound design and audio inspection | Earshot as an optional local tool | Enable large model downloads or external audio upload without approval |

These are capability mappings, not claims that the tools were installed or that their output quality has been independently benchmarked. One production should have one task owner, one selected pipeline/orchestrator and one primary renderer; specialized tools may be invoked behind explicit, tested adapters.

### 26.2 Cross-cutting engineering patterns worth adopting

1. **Preflight before generation:** check runtime, executable versions, browser availability, model files, output directory, supported codecs, disk/RAM budget and provider permissions before starting.
2. **Plan before build:** create a brief, treatment, storyboard and frame/timeline manifest; validate the plan before expensive rendering.
3. **Deterministic capture:** use fixed viewport, frame rate, seed, test data, browser version and virtual/fixed clock where possible.
4. **Narration-led timing:** preserve source audio and word/phrase timestamps; align scenes, captions, highlights and browser actions to measured speech timing, not guessed durations.
5. **Audio is a first-class artifact:** inspect audio separately, align transient/beat peaks to visual events, verify loudness/true peak, intelligibility, clipping, silence and sync.
6. **Independent QA:** run plan checks before building and media checks after rendering; send the result to a reviewer that did not implement it. Findings must identify timestamp/frame, severity, evidence, and a concrete correction.
7. **Bounded correction loop:** compare source and result, fix the highest-impact defect, rerun targeted checks, cap retries, and report residual mismatch rather than claiming exact parity.
8. **Real application evidence:** for product demos, record a real test environment and real user flows. If a mock is used, label it as a mock; do not fabricate product capabilities or UI.
9. **Versioned artifacts:** preserve script, narration, alignment, storyboard, source project, EDL/timeline, tool versions, render settings, review notes, output hash and final approval together.
10. **Project-local installation:** third-party skills belong in the selected project scope only after review. Do not install every skill globally or copy third-party code into this generic repository.

### 26.3 Language and runtime support implications

No new language profile is justified by this roundup. Extend project capability discovery and route to existing language skills:

- **JavaScript/TypeScript + Node.js:** primary integration layer for Huashu Motion, Take One, Argo and Explainroo. Inspect each tool's exact Node engine range; do not assume one shared Node version satisfies all tools.
- **Bun + JavaScript/TypeScript:** Reanimate requires Bun >=1.1. Treat Bun as an optional runtime for that tool, not a replacement for a target project's Node runtime.
- **HTML/CSS/SVG/Canvas:** composition and vector output formats, not separate programming-language skills. Reuse frontend/design-system guidance and preserve accessible semantics where output is interactive.
- **React/React Native + TypeScript:** Rossark provides React Native motion templates; reuse existing React/mobile engineering guidance.
- **Swift + SwiftUI:** Rossark provides Swift templates; use the existing mobile engineering and language-support routes. Do not install Swift tooling into non-Apple targets.
- **Python:** used for media QA, frame analysis and Earshot utilities. Reuse python-engineering; isolate optional heavy ML/audio extras.
- **FFmpeg/ffprobe, Playwright/Chromium:** executable infrastructure, not programming languages. Reuse the existing Node.js + FFmpeg execution profile and browser-test infrastructure; pin versions and verify compatibility.
- **Remotion, GSAP, Three.js, Framer Motion:** optional composition/animation libraries. Select only when the target renderer and existing application stack justify them; avoid multiple overlapping animation/rendering systems.
- **Kokoro/Whisper and other TTS/alignment engines:** models/runtime capabilities, not language support guarantees. Maintain a separate spoken-language/locale test matrix for voice quality, word alignment, font coverage, shaping, bidi, captions and native-speaker review.

Programming-language support and spoken-language support must remain separate registries/evidence. A tool supporting TypeScript says nothing about Persian narration, Arabic captions or RTL layout.

### 26.4 Security, privacy, licensing and operational controls

- Pin the upstream repository commit and record its license before a pilot. The eight repositories' root LICENSE files inspected for this assessment identify MIT; this does not license their transitive dependencies, bundled fonts, model weights, voice models, music, recordings, or generated assets.
- Review install scripts and dependency lifecycle hooks before executing them. Prefer a disposable worktree/container with no secrets and no production network access.
- Keep browser recordings on synthetic or approved test data. Redact credentials, tokens, customer data, private URLs and internal hostnames from video, screenshots, logs and transcripts.
- Treat audio/video inputs and extracted metadata as untrusted. Enforce workspace-only paths, resource limits, timeouts, cancellation and no shell interpolation.
- Hosted TTS/image/video providers require a separate data-flow, retention, rights, price and explicit-spend review. A local-first README does not prove every optional mode is local.
- Verify source rights and consent independently for footage, voice, likeness, music, sound effects, logos and fonts. MIT software licensing does not grant rights to the media used with it.
- Do not use reference reconstruction to reproduce a competitor's protected brand identity or proprietary product UI. Capture the general motion behavior and create an original implementation.
- Keep final publication and external account actions behind the existing exact-payload human approval contract.

### 26.5 Adoption sequence and acceptance gates

| Priority | Candidate | First test | Acceptance evidence | Current state |
|---|---|---|---|---|
| P0 | Video Director QA rubric | Synthetic 15–30 second render | Timeline rejection tests, text/contrast/flash/loudness checks, independent reviewer agreement | Planned |
| P1 | Argo | One internal demo app with seeded data and an existing Playwright test | Reproducible browser recording, narration timing, redaction check, ffprobe and human review | Planned |
| P1 | Explainroo | One local explainer in English, then a Persian/RTL capability probe | Voice intelligibility, word alignment, font/shaping, render reproducibility, resource profile | Planned |
| P2 | Earshot | Short synthetic clip with known sound events | Correct event description/timing, loudness and sync; confirm no external upload | Planned |
| P2 | Huashu Motion | One product launch film using synthetic/approved assets | Local preflight, deterministic render, beat sync, review-room behavior, dependency/security audit | Planned |
| P3 | Rossark Motion | One existing mascot/icon in the target UI | Natural motion, reduced-motion behavior, no added runtime conflicts | Planned |
| P3 | Reanimate | One original or authorized animation reference | Timing/pixel comparison, compatibility with pinned FFmpeg/Bun/Chromium | Planned |
| P3 | Take One | One small story-led product film | No duplicate pipeline ownership, approved provider/cost/data-flow, independent review | Planned |

A candidate advances only when its isolated pilot passes. Failure or incompatibility returns the workflow to the existing renderer/skill path; it does not justify silently adding another permanent runtime.

### 26.6 Short-form topic strategy handoff

The first supplied transcript's topic ideas—science/psychology, how things work, and history—are useful editorial hypotheses, not a universal viral formula. Use the existing media-shorts skill for hook/format/analytics and the existing Personal Visibility strategy/research roles for audience and channel positioning. Reuse the channel-relative research and claim-ledger patterns documented by the YouTube production workflow; do not add a second analytics database or channel-research agent.

For each proposed topic, require:
- A defined audience, audience problem/curiosity, original angle, evidence sources and a clear educational payoff.
- A sample of comparable channels/videos with publication dates, channel size, views, format, topic, and known data gaps. Treat outliers as discovery signals, not forecasts.
- A script fact ledger for historical, scientific, psychological and technical claims; verify against primary/reliable sources before narration.
- A storyboard that maps each spoken beat to a visual explanation, not decorative animation alone.
- A series/long-form continuation only when the longer artifact adds real depth; related-video links are a distribution choice, not a revenue guarantee.
- An experiment plan with one principal variable per variant, platform-specific metrics, comparable reporting windows and a minimum sample. Judge a content system across a portfolio, not from one viral or failed post.

Do not encode the transcript's earnings examples, estimated channel income, cents-per-thousand-view figures, or 61-second duration as defaults or guarantees. Revenue varies with eligibility, qualified views, audience geography, music and content type, current platform rules and actual analytics. Shorts duration must follow the story and current platform constraints; the repository's current YouTube Shorts specification allows up to three minutes, so 61 seconds is not a universal eligibility threshold. Re-check official YouTube Partner Program and Shorts policies before implementation or publication. AI disclosure, originality, reused-content policy, music rights and advertiser suitability remain separate gates.

Official policy references to re-check at execution time:
- [YouTube Partner Program eligibility](https://support.google.com/youtube/answer/72851) — distinguish the current full ad-revenue thresholds from the lower expanded-YPP fan-funding entry tier and any announced future changes.
- [Expanded YouTube Partner Program](https://support.google.com/youtube/answer/13429240) — verify eligible-country availability and effective dates.
- [Three-minute Shorts classification](https://support.google.com/youtube/answer/15424877) — verify duration, aspect-ratio and claimed-content rules.
- [Shorts monetization policies](https://support.google.com/youtube/answer/12504220) — verify qualified/engaged views, original/reused content, music allocation and module acceptance.

Policy pages can announce future effective dates. Store the policy snapshot date and distinguish currently effective requirements from announced future requirements; never present a creator's arithmetic or anecdotal RPM as a platform rule.

### 26.7 Future implementation work

| Work item | Scope | Acceptance evidence | State |
|---|---|---|---|
| EXT-1 | External skill compatibility manifest (repository, pinned commit, license, runtime, capabilities, install scope, permissions, data flow) | Schema + fixtures; stale/unpinned and unreviewed sources rejected | Planned |
| EXT-2 | Video Director QA adapter | Synthetic render tests, machine-readable findings, independent reviewer handoff | Planned |
| EXT-3 | Argo/Playwright product-demo adapter | Seeded app recording, redaction, scene/narration alignment and output evidence | Planned |
| EXT-4 | Local explainer/audio evaluation | English + Persian/RTL golden samples, resource and privacy evidence | Planned |
| EXT-5 | Optional tool pilot framework | Isolated worktree/container, pinned versions, budget, cancellation, rollback and adoption report | Planned |
| EXT-6 | Shorts topic/monetization evidence template | Source-backed topic brief, claim ledger, policy snapshot and no-guarantee revenue model | Planned |

All EXT work remains planned. This assessment adds no third-party dependency, tool install, MCP server, renderer, provider connection, account, credential, or runtime behavior.
