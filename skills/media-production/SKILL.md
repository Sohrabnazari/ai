---
name: media-production
description: Plan and coordinate agent-assisted video/audio productions with optional OpenMontage, HyperFrames, FFmpeg, and VoiceStudio integrations.
---

# Media production workflow

Read the installed pack README, architecture, integration contract, provider assessment, and roadmap first. When extracting frames, read `packs/media-production/frame-extraction.md` from the installed media-production pack.

## Invariants
- Engineering OS owns task state, approvals, and evidence. The project repository owns assets and final media.
- External tools are optional. Do not claim installation or integration until preflight and smoke tests pass.
- Verify licenses for app code, model weights, voices, fonts, footage, music, and outputs separately.
- Voice cloning requires explicit permission from the voice owner.
- Keep secrets and private media out of the template repository.
- Obtain approval before paid generation, uploads, publishing, or destructive cleanup.
- Preserve source media. Never apply enhancement, upscaling, or other transformations unless the user explicitly requests them.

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
- FFmpeg is a low-level media utility for probing, decoding, extracting, converting, and rendering; it is not an orchestrator.
- For simple frame extraction, use the pack's minimal no-filter guide. Do not add scale, sharpening, blending, LUT, denoise, interpolation, or color filters unless explicitly requested.
- Treat CUDA as an optional decode optimization. Verify the selected decoder and retain a CPU fallback; do not assume every CUDA hardware-frame transfer format is supported.
- VoiceStudio is an optional local voice/dubbing utility; verify model terms and language quality.
- Persist checkpoints and artifacts in the target project's media workspace.
- Support cancellation/resume and preserve source assets.

## Verify and hand over
Write run evidence using the pack schema: tool versions, smoke tests, output hashes, media probe, visual/audio/caption/rights reviews, cost, and human interventions. A production is not complete until required checks pass and the user approves the final artifact. Publishing is a separate approval.
