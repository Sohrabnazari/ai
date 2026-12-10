---
name: media-production
description: Plan and coordinate agent-assisted video/audio productions with optional OpenMontage, HyperFrames, VoiceStudio, and Node.js/FFmpeg execution.
---

# Media production workflow

Read the installed pack README, architecture, integration contract, provider assessment, roadmap, the Node.js + FFmpeg Docker execution profile, and the native NLE project adapter workflow before choosing or implementing a media pipeline.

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

## Verify and hand over
Write run evidence using the pack schema: tool versions, image digest where applicable, smoke tests, output hashes, media probe, visual/audio/caption/rights reviews, cost, and human interventions. A production is not complete until required checks pass and the user approves the final artifact. Publishing is a separate approval.


## Transcript-driven editing and creative motion design

For spoken-word videos, explainers, product demos, and technical education, also read the installed pack's creative motion-design workflow.

- Use an approved transcription provider and preserve source-time timestamps and provenance.
- Propose an editorial decision list; do not silently cut ambiguous content or alter meaning.
- Extract a project-scoped design system from approved references and obtain style approval.
- Map transcript meaning to a storyboard/beat map before creating HTML/CSS/JavaScript/TypeScript/SVG compositions.
- Reuse the selected existing renderer and FFmpeg profile; do not introduce a second pipeline or assume a provider-specific /animate skill.
- Bind timestamped feedback to an exact artifact revision, implement bounded approved changes, and verify each accepted note.
- Keep project-specific style preferences in the project workspace. Promote generic skill improvements only through a reviewed PR and golden-task evaluation.
- Preserve editable source, media provenance, rights/consent evidence, technical render checks, and independent human review.

The guide is a specification. It does not imply that transcription providers, HyperFrames, an editing UI, or any model/runtime are installed or production-verified.


## Native NLE project editing

When the task requires an editable CapCut, Premiere Pro, DaVinci Resolve, or other NLE project, read the installed pack's native NLE project adapter workflow.

- Keep the existing EDL as canonical editorial intent; native project files are adapter outputs.
- Inspect exact NLE/project versions and supported capabilities before writing.
- Back up and write to a new project revision; never mutate the only original.
- Require the NLE to be closed before direct project-file mutation.
- Verify the generated project by reopening it in the target NLE and checking media links, timeline, effects, sync and export.
- Treat CapCut project-file editing as unsupported until a versioned, lawful, tested round-trip adapter exists.
- Capture human corrections against exact project revisions and keep private style profiles in the project workspace.
