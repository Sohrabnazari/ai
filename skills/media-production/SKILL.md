---
name: media-production
description: Plan and coordinate agent-assisted video/audio productions with semantic analysis, cinematic editing, and optional renderers.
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
- Inspect the target project's Node version, package manager, Docker conventions and codec requirements before implementation.
- Pin and record the base image digest and FFmpeg/ffprobe versions for reproducible execution.
- Validate input paths and parameters, enforce workspace boundaries, resource limits, timeouts and cancellation.
- Verify outputs with ffprobe and hashes; a zero exit code with no valid outputs is not success.
- Persist checkpoints and artifacts in the target project's media workspace.
- Support cancellation/resume and preserve source assets.

## Video understanding and editing

When an agent must inspect existing footage or edit a supplied video, also use `video-understanding-editing` and the installed Video Editing pack's observation guidelines. Run `video-edit-classifier` to separate content category, editing style and delivery format; use the Video Workbench for safe probe/sampling/scene/audio extraction and supported EDL rendering.

- Detect whether the current runtime supports native video input, sampled images, audio analysis, or metadata only. Never assume every model/provider can see video.
- Classify each request on three independent axes: content category, editing style and delivery format. Do not equate anime with AMV, gameplay with highlights, or a talking head with fast social editing.
- If native video input is unavailable, use timestamped frame extraction/contact sheets with denser sampling around actions and disclose coverage gaps. Separate observations from interpretation.
- Build a shot inventory and a reviewable EDL before execution. Include source/timeline timestamps, evidence frames, action, participants, shot framing, camera movement, transition, speed, colour, sound, confidence, rights and approval state.
- Use the installed Video Workbench for its supported deterministic EDL subset (trims, hard cuts, normalized crop, scale/pad, FPS, constant speed, audio preservation and MP4 output). Use a detected NLE/renderer for advanced effects, transitions, keyframes, titles, captions, colour and editable project files. If no suitable backend exists, deliver an EDL and precise manual steps instead.
- Preserve original media and locked cuts. Render a preview, inspect high-risk events, verify metadata/audio sync/visual continuity, and record tool versions and hashes.
- Capture reusable editing lessons after human review; keep private footage, transcripts, identities, brand assets, and project-specific preferences in the project workspace.

## Transcript-driven editing and creative motion design

For spoken-word videos, explainers, product demos, and technical education, also read the installed pack's creative motion-design workflow.

- Use an approved transcription provider and preserve source-time timestamps and provenance.
- Propose an editorial decision list; do not silently cut ambiguous content or alter meaning.
- Extract a project-scoped design system from approved references and obtain style approval.
- Map transcript meaning to a storyboard/beat map before creating HTML/CSS/JavaScript/TypeScript/SVG compositions.
- For song- or narration-driven edits, follow the audio-to-action semantic alignment workflow: timestamp speech/lyrics and musical beats, classify literal actions versus negation/figurative language, inventory available shots, rank action/participant matches, align the visible action onset to the audio anchor, and produce a reviewable EDL. Never assume a matching shot exists or silently use an unrelated clip.
- Require human review for low-confidence, conflicting, rights-unknown, consent-sensitive, intimate, violent, or potentially misleading event-to-shot matches; preserve manual overrides and unmatched events.
- Reuse the selected existing renderer and FFmpeg profile; do not introduce a second pipeline or assume a provider-specific /animate skill.
- Build and reuse a project-scoped motion-graphics library with semantic categories, editable source, explicit inputs/timing, provenance, and preview renders; use the expanded creative-motion-design workflow for reference measurement, bounded design variants, transcript-to-graphic mapping, and human selection.
- After an approved representative edit, consolidate only sanitized repeatable rules into the existing skills and validate them against a fresh golden task. Optimize rendering only against a measured baseline with explicit cost/time limits, bounded concurrency, cancellation, quality non-regression, and rollback.
- Keep local, ephemeral cloud, and dedicated-worker rendering as execution profiles behind the existing worker/media boundaries; publishing remains a separate human-approved operation.
- Bind timestamped feedback to an exact artifact revision, implement bounded approved changes, and verify each accepted note.
- Keep project-specific style preferences in the project workspace. Promote generic skill improvements only through a reviewed PR and golden-task evaluation.
- Preserve editable source, media provenance, rights/consent evidence, technical render checks, and independent human review.

## Verify and hand over

Write run evidence using the pack schema: tool versions, image digest where applicable, smoke tests, output hashes, media probe, visual/audio/caption/rights reviews, cost, and human interventions. A production is not complete until required checks pass and the user approves the final artifact. Publishing is a separate approval.

The guide is a specification. It does not imply that transcription providers, HyperFrames, an editing UI, or any model/runtime are installed or production-verified.
