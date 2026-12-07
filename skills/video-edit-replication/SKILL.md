---
name: video-edit-replication
description: Reverse-engineer a reference video's editing style into a structured profile, then reproduce and verify those editing decisions on different footage.
---

# Video edit replication

Use this skill when the user provides a reference video and asks to recreate its editing style, structure, pacing, effects, or visual language using other footage. This skill complements `video-understanding-editing`; it does not replace capability preflight or the cinematic editing guidelines.

## Outcome

Produce a reusable, versioned **edit profile** and an executable edit plan. When a supported editor or renderer is available, apply the profile to the target footage and verify the rendered result. Replicate the reference's editing grammar—not its copyrighted footage, exact creative expression, logos, or protected assets.

## 1. Capability and asset preflight

1. Follow `video-understanding-editing` to establish whether the runtime can inspect native video, sampled frames, audio, metadata, or only user-provided stills.
2. Identify the reference video, target footage, optional project/timeline, output requirements, and permitted editing operations.
3. Identify actual editing backends: supported NLE/timeline API, project-file adapter, or FFmpeg for supported deterministic operations.
4. Record limitations. Do not claim to have watched a full video from sparse frames or to have edited media without a real execution path.
5. Preserve source files, hash inputs, work in a project-local workspace, and never overwrite originals or locked edits.

## 2. Classify both reference and target

Use `video-edit-classifier` and the installed taxonomy. Record content category, editing style and delivery format independently for both videos. A style mismatch can be intentional: do not copy the reference content category when only its editing grammar is being reused.

## 3. Reverse-engineer the reference

Inspect the reference at shot level and at key temporal events. Create a timestamped reference breakdown containing:

- Overall structure: hook, setup, build, climax, resolution, ending.
- Shot sequence: source time, shot size, angle, composition, subject/action, camera movement, duration.
- Edit rhythm: average/median shot duration, duration distribution, cut density, beat alignment, pauses and holds.
- Transition grammar: straight cuts, match cuts, cut-on-action, J/L cuts, dissolves, wipes, speed ramps, flashes, and their frequency/placement.
- Motion treatment: push/pull, digital zoom, tracking, shake, speed changes, freeze frames, reframing and crop animation.
- Subject emphasis: face/eye/detail close-ups, reaction shots, inserts, focus hierarchy and motivated zoom start/peak/release.
- Audio grammar: dialogue/music/SFX layers, ducking, beat markers, impacts, risers, silence, fades, sync offsets.
- Colour and image treatment: exposure, contrast, saturation, temperature, skin tone, grain, vignette, blur and any identifiable look.
- Typography and graphics: font characteristics, placement, animation, caption style, safe areas and timing.
- Output characteristics: aspect ratio, resolution, frame rate, codec, loudness target if measurable.

Separate directly observed properties from estimates. Attach evidence timestamps and confidence to every important decision. Do not infer hidden editor settings from appearance alone; record them as estimated or unknown.

## 4. Compile a reusable edit profile

If the target project's `.ai/config/video-edit-profile.json` does not exist, copy `.ai/vendor/packs/video-editing/video-edit-profile.example.json` to that path; never overwrite an existing profile without review. Validate it against `.ai/vendor/packs/video-editing/video-edit-profile.schema.json`. Keep the populated profile project-local unless the user explicitly asks to publish a generic, sanitized profile.

The profile must distinguish:

- **Invariant style rules:** pacing range, transition grammar, colour intent, typography system, framing preferences.
- **Conditional rules:** use a close-up only when the subject/action warrants it; apply a speed ramp only where the reference's motion grammar calls for it.
- **Measured targets:** shot-duration distribution, cut density, aspect ratio, FPS, audio levels and timing tolerances.
- **Unavailable/uncertain properties:** values that cannot be reliably measured or recreated.
- **Adaptation rules:** how to preserve the style when target footage lacks an equivalent shot, angle, action, or asset.

Never turn one observed occurrence into a universal rule. Record frequency and context, not only the technique name.

## 5. Map target footage to the reference grammar

1. Inspect target footage independently and build a timestamped shot inventory.
2. Match target shots to reference roles (hook, reveal, action, reaction, insert, transition, resolution), not merely similar-looking frames.
3. Rank candidates using semantic/action match, participant and object match, composition, motion direction, quality, duration/handles, rights, and continuity.
4. Build a mapping table: reference segment → intended role/style → selected target source range → adaptation → confidence.
5. If no equivalent shot exists, use a clearly documented fallback (reframe, alternate angle, hold, graphic, or omit). Never fabricate a false event or participant.
6. Preserve chronology and action continuity unless the reference clearly uses intentional non-linear structure.

## 6. Generate a reproducible edit specification

Before rendering, produce a frame-accurate EDL or equivalent timeline manifest. It must include:

- Source asset IDs and hashes.
- Source in/out and timeline in/out in frames or rational time base.
- Track/layer, playback speed, crop/scale/keyframes, and transforms.
- Shot role and reference segment being emulated.
- Transition type and duration.
- Audio source, gain automation, fades, ducking and sync offsets.
- Colour/effect parameters and reversible settings where possible.
- Captions/graphics content, style, position and timing.
- Profile version, confidence, deviations, rights state and approval state.

Use deterministic values where possible. Avoid vague instructions such as “make it cinematic” when measurable settings can be recorded.

## 7. Execute and adapt

- Prefer an editable native project/timeline when a supported NLE adapter exists.
- Use FFmpeg only for operations it supports reliably; do not claim it generated an editable multi-track NLE project.
- Preserve the reference profile and source media as read-only inputs.
- Apply the profile's conditional rules to the available footage; do not force a technique where it damages clarity, continuity, or meaning.
- Keep generated outputs versioned and make the edit reproducible from the profile, EDL, source hashes, tool versions and commands.
- For supported hard-cut, crop/reframe, scale/pad, FPS and constant-speed operations, execute with `runtime/video-workbench.mjs render --workspace . --edl .ai/config/video-edit-list.json`. Run its `verify` command and inspect the render. For advanced effects or editable multi-track project files, use a supported NLE/renderer. If no suitable backend exists, return the profile, EDL and exact manual steps. State **edit planned**, not **edit executed**.

## 8. Compare, verify and refine

Compare the result with the reference at both global and segment level:

- Structure and story-role sequence.
- Shot-duration distribution and cut density.
- Transition types and placement.
- Framing, subject scale, movement and zoom timing.
- Audio event/beat alignment, loudness and sync.
- Colour/look consistency, captions and graphics.
- Technical output properties and continuity.

Use objective measurements when available, but do not optimize a metric at the expense of story or visual quality. Provide a deviation report: matched, adapted, omitted, uncertain, and blocked. Review the full render when playback is available; otherwise disclose the sampling coverage. Iterate only on explicit findings, preserving each revision.

## 9. Learn without leaking project data

After human review:

1. Record which profile rules transferred successfully and which failed.
2. Add counterexamples, tolerances and improved conditional rules.
3. Keep private reference videos, source footage, transcripts, client details, proprietary assets and project-specific brand settings inside the project.
4. Promote only sanitized, reusable techniques to the generic pack through a reviewed PR.
5. Version profiles and retain a change log; never silently overwrite the original reference analysis.

## Completion states

Report exactly what was achieved: **reference analyzed**, **profile created**, **target mapped**, **edit planned**, **edit executed**, **render verified**, or **human approved**. Include profile path/version, inspected timestamps, output paths, backend, deviations, verification evidence and remaining work.
