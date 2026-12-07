# Reference video edit replication workflow

**Status:** reusable workflow specification. This document defines how an agent learns an edit grammar from a reference video and applies it to different footage. It does not itself provide video vision, an NLE adapter, or a renderer.

## Objective

Reproduce the *editing decisions* of a reference video using permitted target footage. The deliverable is a structured edit profile, target-shot mapping, frame-accurate EDL/timeline, and (when a real backend is available) a verified render.

Do not copy the reference's source footage or protected assets unless the user has rights and explicitly supplies them for that purpose. Keep source media immutable.

## Workflow

### A. Analyze reference

Use the video-understanding skill and declare the actual inspection mode. Build a timestamped breakdown of:

| Dimension | Capture |
|---|---|
| Structure | Hook, setup, build, climax, resolution, ending |
| Shots | In/out, duration, shot size, angle, composition, subject/action |
| Rhythm | Cut density, duration distribution, holds, pauses, beat alignment |
| Transitions | Type, duration, frequency, placement, motivation |
| Motion | Push/pull, zoom, tracking, shake, speed ramps, freeze frames |
| Emphasis | Face/eye/detail inserts, reaction shots, crop and keyframe timing |
| Audio | Dialogue/music/SFX layers, beat/impact markers, ducking, fades, sync |
| Look | Exposure, contrast, saturation, temperature, skin tones, grain, vignette |
| Graphics | Typography, caption style, placement, animation, timing |
| Delivery | Aspect ratio, resolution, frame rate, codecs, loudness where measurable |

Record evidence timestamps and confidence. Mark hidden or non-identifiable settings as unknown; do not fabricate editor parameters.

### B. Build the edit profile

Store the profile in the target project's `.ai/config/video-edit-profile.json`. Validate it against `video-edit-profile.schema.json`.

A profile contains:

- Reference identity/provenance and analysis coverage.
- Delivery and timeline properties.
- Style rules and conditional triggers.
- Measured pacing and transition targets.
- Framing, zoom and motion rules.
- Audio, colour, caption and graphic treatments.
- Adaptation rules for missing or incompatible footage.
- Verification tolerances and a deviation log.

Separate **invariants**, **conditional rules**, **measured targets**, and **uncertain estimates**. Example: “use an eye close-up when gaze/eyes are narratively emphasized and a usable face shot exists” is conditional; “zoom every time the word eye occurs” is not a valid general rule.

### C. Map the target footage

Inspect target clips independently. Map each reference segment to a target shot with equivalent narrative function, action, participants, composition and movement. Include source in/out, confidence, adaptation and fallback. If no suitable shot exists, document the gap rather than forcing a misleading match.

### D. Compile the edit

Create a frame-accurate EDL or native timeline manifest. Include media hashes, time bases, source/timeline ranges, tracks, transforms/keyframes, speed, transitions, audio automation, colour/effects, captions, profile version, confidence and approval state.

Use an editable NLE project for complex multi-track work when a supported adapter exists. Use FFmpeg only for supported deterministic operations. If no backend is available, deliver the profile, EDL and manual instructions; do not claim an edit was executed.

### E. Verify and refine

Compare the render against the reference's editing grammar—not pixel-for-pixel image similarity. Review:

- Story-role order and segment coverage.
- Shot-duration distribution and cut density.
- Transition grammar and placement.
- Framing, zoom, movement and action continuity.
- Audio beat/event alignment, sync, fades and loudness.
- Colour consistency, captions, graphics and output specs.

Produce a deviation report: **matched**, **adapted**, **omitted**, **uncertain**, or **blocked**. Re-render after each focused correction and retain version history.

## Replication quality gates

1. Reference analysis has timestamped evidence and declared inspection coverage.
2. Profile validates against the JSON schema.
3. Target mapping identifies every selected source range and any missing role.
4. EDL is deterministic and references immutable source hashes.
5. Execution backend and actual operations are recorded.
6. Render is technically probed and visually/audio reviewed to the extent tools permit.
7. Deviations and unresolved issues are explicit.
8. Human approval is required before publishing or destructive replacement.

## Reusable learning

After review, update the project profile with validated improvements. Promote only sanitized generic techniques, counterexamples and test fixtures to this repository. Do not commit project footage, transcripts, faces/voice data, client details, proprietary assets or private brand configuration.
