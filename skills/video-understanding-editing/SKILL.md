---
name: video-understanding-editing
description: Inspect video footage through verified visual sampling, plan cinematic edits, and execute approved edits with available video tools or a reviewable EDL.
---

# Video understanding and editing

Use this skill when an agent must inspect an existing video, understand its visual content, recommend or perform edits, or turn a reference video into reusable editing guidelines. It is provider-neutral: Claude, Codex, Gemini, Cursor, Grok, and other agents must use only capabilities actually available in their current runtime.

When footage category or editing style is unknown, run `video-edit-classifier` after collecting evidence. When the task is to reproduce a reference video's editing style on different footage, continue with `video-edit-replication` after completing reference and target inspection.

## 1. Capability preflight — never pretend to see or edit

Before analysis, identify the available input and execution capabilities:

1. Can the current model/runtime accept video directly, including temporal sampling, or only still images?
2. Can it inspect uploaded/local files, call a frame-extraction tool, or use a browser/player?
3. Is FFmpeg/ffprobe available? Is a supported NLE (DaVinci Resolve, Premiere, Final Cut, CapCut) or timeline API available?
4. Can the agent write project files and render outputs in the permitted workspace?
5. What are the file size, duration, codec, frame rate, resolution, audio tracks, and orientation?

State the actual mode in the work plan:
- **Native video inspection:** only when the current model/tool explicitly accepts and analyzes the video.
- **Sampled-frame inspection:** extract timestamped frames/contact sheets and inspect them as images. This is not continuous video understanding.
- **Audio-assisted inspection:** separately transcribe/analyze audio and align it with sampled visual evidence.
- **Metadata-only:** ffprobe or file metadata only; do not make claims about visual content.
- **Edit-plan-only:** produce a storyboard/EDL when no safe editing backend exists.
- **Executed edit:** only after a real supported editor/renderer has changed the media and the output has been verified.

Never claim to have watched the full video if only sampled frames were inspected. Record sampling interval and blind spots. If direct video access is unavailable, explain the limitation and use sampled frames where feasible.

## 2. Ingest and preserve sources

1. Read the brief and confirm target platform, aspect ratio, duration, resolution, FPS, language, style, destination, and edit permissions.
2. Work from immutable source copies; hash originals and record provenance, licenses, and consent.
3. Probe each file with ffprobe. Record duration, dimensions, frame rate, pixel format, codecs, audio streams, rotation, and time base.
4. Use safe generated filenames and validated paths. Never interpolate user-controlled filenames or metadata into shell commands.
5. Keep private footage, transcripts, thumbnails, contact sheets, proxies, and renders in the target project's media workspace, not a generic skill repository.

## 3. Build visual evidence before editing

When direct video understanding is unavailable or insufficient:

1. Detect scene boundaries and extract representative frames. Include the first/last frame, scene changes, and additional frames around important actions.
2. Create contact sheets with readable timestamps and a separate frame index mapping each image to source time.
3. For fast actions, extract denser frames around the event; sparse sampling can miss impacts, blinks, gestures, or brief expressions.
4. Inspect the selected frames and record only observable facts: visible people, actions, objects, setting, composition, camera movement, lighting, focus, and continuity.
5. Mark uncertainty explicitly. Do not infer identity, intent, relationships, or off-screen events without evidence.
6. If audio matters, analyze it separately and align transcript/word timestamps with visual timestamps. Preserve offsets and synchronization uncertainty.

The visual review report must include:
- Source file/hash and technical metadata.
- Inspection mode (native video, sampled frames, audio-assisted, or metadata-only).
- Frame timestamps, sampling strategy, and coverage gaps.
- Scene/shot inventory and evidence references.
- Observations, inferences, confidence, and unresolved questions separated.

## 3.1 Video Workbench runtime

When Node.js 22+ and FFmpeg/ffprobe are available, use the installed pack runtime instead of inventing one-off shell commands:

```bash
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs probe --workspace . --input media/source.mp4 --json-out .ai/media/source-probe.json
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs sample --workspace . --input media/source.mp4 --out-dir .ai/media/source-frames --interval 1 --max-frames 48
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs scenes --workspace . --input media/source.mp4 --threshold 0.35 --json-out .ai/media/source-scenes.json
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs extract-audio --workspace . --input media/source.mp4 --output .ai/media/source-audio.wav
```

- Probe records stream metadata and source SHA-256.
- Sample creates timestamp-indexed frames and a contact sheet. Sampling timestamps are targets, not proof of continuous inspection.
- Scene detection is a heuristic; validate boundaries and add denser sampling around fast action.
- Audio extraction does not transcribe or identify speakers. Use an approved transcription/audio provider separately if needed.
- Keep generated frames, audio, reports and private media inside the project workspace.

## 4. Analyze the edit, not just the footage

For each shot, identify:
- Shot size: extreme wide, wide, full, medium, close-up, extreme close-up.
- Angle and perspective: eye-level, high, low, overhead, POV, over-the-shoulder, Dutch.
- Camera behavior: static, pan, tilt, push-in, pull-out, tracking, handheld, zoom, rack focus.
- Subject/action: who or what is visible, action onset, peak, resolution, direction, and reaction.
- Composition: subject placement, negative space, foreground/background, eyeline, headroom, lead room.
- Visual quality: focus, exposure, motion blur, stability, occlusion, compression, and usable handles.
- Narrative role: hook, setup, transition, build, reveal, climax, reaction, resolution, callback.
- Emotional tone only when supported by contextual evidence.

## 5. Produce a reviewable edit plan

Create a frame-accurate EDL before execution. Include source in/out, timeline in/out, frame rate/time base, track, shot purpose, evidence timestamps, transitions, framing/movement, speed, audio/colour treatment, rights/consent, confidence and approval state.

Use a supported NLE/timeline interface for editable multi-track work. Use FFmpeg only for operations it can reliably perform. If no backend exists, provide an EDL/manual instructions and report **edit planned**, not **edit executed**.

Ask for approval before destructive edits, paid generation, upload, publication, or operations outside the approved workspace.

## 6. Cinematic editing guidelines

Apply effects only when they improve meaning, continuity, or emotional impact:

- **Framing:** establish with wide shots; use medium shots for interaction; close-ups for expression; extreme close-ups for meaningful details such as eyes, tears, hands, lips, or objects.
- **Face/detail emphasis:** when narration or lyrics explicitly mention eyes, gaze, blinking, tears, or seeing, consider a motivated crop/push-in to the eyes. Tie zoom start/peak/release to the phrase; preserve image quality and eyeline. Do not zoom on every spoken word or infer a visual match from a keyword alone.
- **Camera language:** push-in for emphasis or realization; pull-out for isolation/reveal; tracking for movement; POV for subjective experience; rack focus to redirect attention; Dutch angle only for intentional instability.
- **Action continuity:** preserve screen direction, eyelines, movement vectors, and action phases. Use match-on-action for continuous movement; align impact cuts to actual impact, not merely an assumed beat.
- **Pacing:** vary shot duration; build intensity through a deliberate progression; let emotional reactions and important reveals breathe. Do not cut on every beat.
- **Transitions:** prefer motivated cuts, match cuts, cut-on-action, J/L cuts, and restrained dissolves. Use whip pans, flashes, glitch, zoom transitions, and speed ramps sparingly and only when motivated.
- **Speed:** use slow motion to emphasize readable motion or emotion; speed ramps require clean handles and must not distort action or lip sync.
- **Sound:** keep dialogue intelligible; align impact/whoosh/riser effects to visible events; preserve ambience and intentional silence; avoid clipping and excessive loudness.
- **Colour:** correct exposure and white balance before applying a consistent look; match shots and protect skin tones. Keep LUTs/looks reversible.
- **Typography/captions:** preserve safe areas, reading speed, language shaping, contrast, and synchronization.
- **Story arc:** shape hook, setup, build, tension, climax, resolution, and ending/callback where the brief supports it.

Avoid effect stacking. Every effect must have a stated purpose and be reviewable.

## 7. Review, render, and verify

- Render a low-cost preview first; inspect scene boundaries and high-risk action/audio anchors.
- Watch the full rendered output when playback capability exists. If only sampled frames can be checked, say so and record coverage.
- Verify with ffprobe: output exists, duration, dimensions, FPS, codecs, streams, and expected frame count.
- Check audio/video sync, cuts, black/frozen frames, clipping, crop safety, captions, transitions, action continuity, and colour consistency.
- Compare output against the EDL and confirm every approved note was addressed.
- Record tool/model versions, commands or operations, source/output hashes, logs, warnings, and human decisions.
- Keep a rollback path to the previous project revision and never replace source media.

## 8. Learn and document reusable editing skills

After a completed and reviewed edit:

1. Capture the brief, observed footage patterns, decisions, rejected alternatives, and timestamped feedback.
2. Separate reusable technique from project-specific brand settings, personal data, and licensed assets.
3. Turn reusable techniques into concise guidelines with: when to use, when not to use, prerequisites, steps, examples, failure modes, and verification.
4. Add golden examples using synthetic or rights-cleared footage. Store expected observations and edit decisions, not private media.
5. Update the existing skill or pack rather than creating duplicate skills. Submit reusable improvements through a focused PR.
6. Never promote an unverified model guess or one-off preference as a universal rule.

## Completion contract

Report one of these states precisely: **inspected**, **edit planned**, **edit executed**, **render verified**, or **human approved**. Include what was actually observed, which timestamps/frames were inspected, what files were changed, which tools ran, validation results, limitations, and remaining approvals. A successful command alone does not prove a good edit.
