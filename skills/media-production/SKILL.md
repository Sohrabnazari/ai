---
name: media-production
description: Plan and coordinate agent-assisted video/audio productions with optional OpenMontage, HyperFrames, VoiceStudio, and Node.js/FFmpeg execution.
---

# Media production workflow

Read the installed pack README, architecture, integration contract, provider assessment, roadmap, and the Node.js + FFmpeg Docker execution profile before choosing or implementing a media pipeline.

## Invariants
- Engineering OS owns task state, approvals, and evidence. The project repository owns assets and final media.
- External tools are optional. Do not claim installation or integration until preflight and smoke tests pass.
- Verify licenses for app code, model weights, voices, fonts, footage, music, and outputs separately.
- Voice cloning requires explicit permission from the voice owner.
- Keep secrets and private media out of the template repository.
- Obtain approval before paid generation, uploads, publishing, or destructive cleanup.
- Treat untrusted media as hostile input. Use isolated, resource-limited execution with network egress disabled.
- Never execute shell commands assembled from media paths, metadata, or user input.

## Plan
1. Create a production brief from the pack schema.
2. Define scenes, duration, output profile, languages, narration, and audio direction.
3. Inventory assets with source, license, and consent state; unknown rights block use.
4. Preflight each selected tool and record exact versions and resource requirements.
5. Estimate cost/time; request approval when the estimate exceeds the brief cap or cannot be determined.
6. Select one orchestrator and one renderer; avoid duplicate pipelines.
7. Present concept, script, storyboard, toolchain, budget, and checkpoints before execution.

## Execute
- OpenMontage is the pipeline candidate; inspect current pipeline manifests and tool registry.
- HyperFrames is an optional frame-accurate HTML/CSS/JS renderer.
- VoiceStudio is an optional local voice/dubbing utility; verify model terms and language quality.
- For low-level media inspection, frame extraction or transcoding, use the documented Node.js + FFmpeg Docker profile. Node orchestrates a fixed FFmpeg executable through argument arrays; do not introduce a second pipeline manager.
- Compile approved subtitle cues to SRT/VTT with `tools/video-studio-captions.mjs`; do not infer timestamps from unverified model output.
- The installed pack includes an offline Video Studio title-card renderer starter at `tools/video-studio-renderer.mjs`. Use it only for deterministic placeholder previews; it rejects asset references and animation and does not provide narration, music, captions, or RTL shaping. Do not present its output as a finished Reel.
- Inspect the target project's Node version, package manager, Docker conventions and codec requirements before implementation.
- Pin and record the base image digest and FFmpeg/ffprobe versions for reproducible execution.
- Validate input paths and parameters, enforce workspace boundaries, resource limits, timeouts and cancellation.
- Before rendering, validate the project's asset catalogue with `media_asset_catalogue.py`; unknown/restricted rights, missing consent, path escapes, symlinks, hash mismatches, and missing generated-asset provenance block the run.
- Verify outputs with ffprobe and hashes; a zero exit code with no valid outputs is not success.
- Persist checkpoints and artifacts in the target project's media workspace.
- Support cancellation/resume and preserve source assets.

## Verify and hand over
Write run evidence using the pack schema: tool versions, image digest where applicable, smoke tests, output hashes, media probe, visual/audio/caption/rights reviews, cost, and human interventions. A production is not complete until required checks pass and the user approves the final artifact. Publishing is a separate approval.


## Transcript-driven editing and creative motion design

For spoken-word videos, explainers, product demos, and technical education, also read the installed pack's creative motion-design workflow.

- Use an approved transcription provider and preserve source-time timestamps and provenance.
- For reference-driven stylized animation, follow the frame-level reference profiling section in `creative-motion-design-workflow.md`: record actual inspection coverage, calibrate automated motion/cut/image metrics against manually reviewed frames, and report metric limitations. Do not equate low phase-correlation displacement with a static camera.
- Propose an editorial decision list; do not silently cut ambiguous content or alter meaning.
- Extract a project-scoped design system from approved references and obtain style approval.
- Map transcript meaning to a storyboard/beat map before creating HTML/CSS/JavaScript/TypeScript/SVG compositions.
- Reuse the selected existing renderer and FFmpeg profile; do not introduce a second pipeline or assume a provider-specific /animate skill.
- Build and reuse a project-scoped motion-graphics library with semantic categories, editable source, explicit inputs/timing, provenance, and preview renders.
- Apply the reference-style cloning workflow for format-matched references, adaptive coarse-to-fine sampling, evidence-backed template extraction, automatic/manual semantic matching, timestamp-range capture, and a separate reviewable rough-cut pass.
- For frame-sensitive stylized animation, calibrate camera, cut, motion, color, edge, and geometry measurements against manually reviewed frames; report coverage and known metric limitations.
- Treat yt-dlp as unapproved for commercial/production use and Deepgram as an optional hosted transcription candidate only after privacy and language-quality evaluation.
- Use the expanded creative-motion-design workflow for bounded design variants, independent creative critique, continuity-aware shot treatments, transcript-to-graphic mapping, narration-led script/audio/scene alignment, reusable style archetypes, and human selection.
- For faceless illustrated/2D/2.5D explainers, also follow section 23.8: freeze the approved narration revision, use measured word/segment alignment, map semantic cues to scene/character/camera/lighting/SFX actions, review storyboard contact sheets before full render, and independently verify the complete sequence. Do not animate mechanically per word or trust self-review claims. Stage analysis, storyboard, sample, and full render behind explicit quality/cost gates. Treat prompt-to-MP4 claims and free voice-site claims as runtime-specific demonstrations; probe actual capabilities and verify every output independently.
- For a creator-style preset derived from multiple reels, follow sections 24.1–24.8 of the creative motion-design workflow: analyze each authorized reference independently, synthesize shared rules and variants with evidence/confidence, obtain revision-bound approval, and reuse the approved project-local profile. Treat Copy Video Style and OpenMotion as optional reviewed candidates, not automatic installs or new orchestration/rendering owners. Check cloud data-flow and language/RTL support before any connection.
- After an approved representative edit, consolidate only sanitized repeatable rules into the existing skills and validate them against a fresh golden task. Optimize rendering only against a measured baseline with explicit cost/time limits, bounded concurrency, cancellation, quality non-regression, and rollback.
- Keep local, ephemeral cloud, and dedicated-worker rendering as execution profiles behind the existing worker/media boundaries; publishing remains a separate human-approved operation.

- For UGC/ad adaptation, read section 22 of the creative motion-design workflow. Require source-use rights, authorized likeness/voice, exact product/SKU references, substantiated claims, disclosures, and native-language review. Produce a transformation contract and stable variant IDs; isolate one variable per comparison unless a planned multivariate design supports attribution. Do not fabricate testimonials, endorsements, product results, scarcity, or claims. Keep publishing and ad-account actions separately approved.
- Bind timestamped feedback to an exact artifact revision, implement bounded approved changes, and verify each accepted note.
- For documentary projects, follow section 23.9 of the creative workflow: stage asset batches against a stable manifest, quarantine and safely inspect archives, verify hashes/completeness/rights, and wait for an explicit production-start decision. Treat uploaded files as untrusted input.
- Keep long productions resumable across bounded sessions: hand off revision-bound project artifacts rather than relying on chat history, render at measured semantic/runtime boundaries, and reassemble only independently verified segments. Two-minute chunks and per-video chats are heuristics, not universal requirements or guaranteed token-saving claims.
- Keep project-specific style preferences in the project workspace. Promote generic skill improvements only through a reviewed PR and golden-task evaluation.
- Preserve editable source, media provenance, rights/consent evidence, technical render checks, and independent human review.

The guide is a specification. It does not imply that transcription providers, HyperFrames, an editing UI, or any model/runtime are installed or production-verified.


- For AI-presenter or continuous cinematic-sequence generation, read section 25 of the creative motion-design workflow. Create an approved story and timestamped beat map, authorized principal-character references, stable location references, structured dialogue/audio cues, and rights-cleared motion references before compiling a chronological provider prompt. Diagnose failures by beat, identity, environment, motion, audio or edit layer; do not endlessly lengthen prompts. Treat one-pass audio/video generation as provider-capability-dependent, and require full-sequence continuity, audiovisual QA, rights/consent, bounded spend and human approval.


## Optional external video-tool routing

When the task matches one of the specialized tools assessed in section 26 of the installed creative-motion-design workflow, read that section before proposing an installation. The existing media-production skill remains the default entry point. Select at most one pipeline/orchestrator and one primary renderer for a production; specialist QA/audio/reference tools may be separate only when their boundaries are explicit. Do not install all candidates or add them globally by default.

- Launch film/music-first workflow: evaluate Huashu Motion.
- Mascot/illustration animation: reuse Rossark motion principles and the target project's existing UI/mobile stack.
- Story-led creative film: evaluate Take One only as an alternative to the existing pipeline.
- Reference animation reconstruction: evaluate Reanimate only for authorized references.
- Product walkthrough: evaluate Argo with seeded data and approved Playwright tests.
- Local narrated explainer: evaluate Explainroo, including spoken-language and RTL golden tests.
- Plan/render QA: reuse Video Director checks through the existing independent review boundary.
- Sound effects/audio analysis: evaluate Earshot with resource and no-upload checks.

Every candidate requires a pinned upstream revision, license/dependency/security review, runtime preflight, isolated pilot, cost/resource budget, output verification and human approval. A tool appearing in the assessment is not permission to install or connect it.


## AI Video Studio

For a request to create a new Reel, Short, TikTok, faceless explainer, or animated educational video, read the installed pack's video-studio-workflow.md and use its profile/storyboard schemas and templates.

- Use English for agent instructions, documentation, examples, schema descriptions, CLI output, errors, logs, and production conversation by default. Claude Code and Codex are the primary entry points. Treat output language as a project-level locale setting; accept Persian or other requested languages without changing the implementation language.
- Default to faceless production and automated timeline composition. Use English narration/captions unless the project selects another output locale. The user must not need to appear on camera, manually edit a timeline, or write code.
- If the installed browser UI is available, open `.ai/vendor/packs/media-production/studio-ui/index.html` and let the user select the project options. Import an existing profile when supplied; otherwise create one through the UI or the canonical schema/template.
- Treat the UI's exported profile as user intent, not proof of available tools. Validate it against `schemas/studio-profile.schema.json`; inspect actual renderer/provider support before production.
- Start with a project-scoped studio profile; choose one of the five high-level presets (isometric, diorama, clay, paper, flat) and compile it into the canonical creative-motion-design workflow's project style profile and motion library.
- Work in stages: concept/script, storyboard, asset plan, narration, scene composition, captions/audio, preview, QA, revision, delivery.
- Ask for approval at creative and paid-generation checkpoints; do not jump directly from topic to a costly full render.
- Use the existing motion library, semantic beat map, and renderer boundary. Do not create a competing visual library, orchestrator, renderer, or duplicate skill.
- Use rights-aware asset discovery and record provenance. Run the offline `media_asset_catalogue.py validate` command before rendering. Unknown/restricted rights block use; do not claim a bundled 3D model count.
- Use existing provider routing for hosted generation/TTS. Never hardcode provider credentials or silently change billing mode.
- For localized videos, run locale-specific typography, script shaping, bidi/RTL, punctuation, safe-area, subtitle, and pronunciation checks against actual rendered frames. Persian RTL support is not implied by the English renderer starter.
- Deliver editable source, MP4, subtitles, cover, caption draft, asset manifest, and run evidence.
- Validate the exact output with ffprobe, hashes, full playback, scene/frame review, audio/caption/rights checks, and independent human approval.
- Publishing is separate and always requires explicit human approval.

The studio now includes a local configuration UI, profile import/export and agent-brief export, plus a limited offline title-card renderer starter. This does not imply that a full scene renderer, voice adapter, asset catalogue, GPU runtime, or end-to-end video production has been implemented. Follow the X1-X6 roadmap and record evidence before claiming runtime support.
