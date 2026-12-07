# Video observation and cinematic editing guidelines

**Status:** reusable editing specification. This document guides agents that inspect footage and prepare or execute edits. It does not imply that a video model, NLE, renderer, or editor integration is installed.

## 1. Purpose and operating modes

The goal is to turn source footage into a coherent, intentional edit while preserving evidence, editability, and source media.

Agents must declare one of these modes before work:

| Mode | What the agent can actually do | Permitted claim |
|---|---|---|
| Native video inspection | Current model/tool accepts video and analyzes temporal content | Video inspected using the named capability |
| Sampled-frame inspection | Extract and inspect still frames with timestamps | Selected frames/scenes inspected; gaps disclosed |
| Audio-assisted inspection | Analyze audio/transcript and align it with visual samples | Audio and sampled visuals analyzed separately |
| Metadata-only | Probe technical metadata without visual access | Technical metadata inspected; no visual-content claims |
| Edit plan | Produce storyboard, shot list, EDL or manual instructions | Edit planned, not executed |
| Executed edit | Operate a real editor/renderer and create a new output | Edit executed; verification reported separately |

Do not equate frame sampling with watching the entire video. A model's general image capability does not prove that it can ingest video. Detect capabilities at runtime and use a supported path.

## 2. Inspection procedure

### 2.1 Technical preflight

Record:
- Source path/asset identifier and SHA-256.
- Duration, container, video/audio codecs, resolution, pixel aspect ratio, display rotation, FPS/time base, audio sample rate and channel layout.
- Variable vs constant frame rate where detectable.
- Existing subtitles, embedded metadata, and multiple audio streams.
- Rights, consent, provenance, and any restrictions on faces, voices, or sensitive scenes.

Keep originals immutable. Create proxies only when needed and record their relationship to the original.

### 2.2 Visual sampling

If native video inspection is unavailable:
1. Detect scene changes and shot boundaries.
2. Extract a representative frame per shot, plus opening/closing frames.
3. Add denser samples around fast actions, transitions, facial expressions, text, and important audio anchors.
4. Generate contact sheets and a timestamp-to-frame index.
5. Inspect individual full-resolution frames for small details; contact sheets are for navigation, not final verification.
6. State the sampling interval and what may have been missed.

A uniform sample every few seconds is only a starting point. It can miss a blink, impact, hand gesture, short reaction, or a fast camera move. Increase temporal density around those events.

### 2.3 Shot inventory

For every usable shot, record:

| Field | Description |
|---|---|
| Source time | Start/end and representative evidence timestamps |
| Shot size | Extreme wide, wide, full, medium, close-up, extreme close-up |
| Angle | Eye-level, high, low, overhead, POV, over-shoulder, Dutch |
| Camera | Static, pan, tilt, push, pull, tracking, handheld, zoom, rack focus |
| Subject/action | Observable people/objects/actions, onset, peak, end, direction |
| Composition | Subject position, eyeline, headroom, lead room, negative space |
| Quality | Focus, exposure, motion blur, stability, occlusion, compression |
| Narrative use | Hook, context, build, reveal, climax, reaction, resolution, transition |
| Constraints | Rights, consent, continuity, crop limits, unusable ranges |

Separate observation from interpretation. For example, “the person looks down and closes their eyes” is an observation; “the person is ashamed” is an interpretation and needs contextual support.

## 3. Cinematic language reference

### 3.1 Shot size and purpose

| Shot | Use |
|---|---|
| Extreme wide / establishing | Establish location, scale, isolation, geography |
| Wide / full | Show body movement, entrances, exits, choreography, action geography |
| Medium | Conversation, gestures, interaction, body language |
| Close-up | Emotion, dialogue, reaction, character emphasis |
| Extreme close-up | Eyes, tears, lips, hands, object details; use selectively |

Avoid arbitrary zooming. A close-up should reveal information or direct attention, not merely fill the screen.

### 3.2 Framing and composition

- Maintain headroom and lead room; leave space in the direction a subject looks or moves.
- Preserve eyeline continuity across dialogue cuts.
- Use over-the-shoulder and reverse shots to clarify who speaks and who listens.
- Use POV when the audience should see what a character sees; include a clear subject/reveal when needed.
- Use negative space to communicate distance or isolation when supported by the story.
- Do not crop away the action, hands, important objects, subtitles, or necessary context.
- Check every crop at the final delivery aspect ratio, not only in the source aspect ratio.

### 3.3 Motivated camera movement

| Technique | Good use | Avoid |
|---|---|---|
| Push-in | Realization, emotional emphasis, detail reveal | Constant movement without a reason |
| Pull-out | Isolation, scale, reveal of context | Hiding important action |
| Pan/tilt | Reveal or follow a subject/object | Losing the subject or creating disorientation |
| Tracking | Follow walking, running, vehicles, choreography | Direction changes that break geography |
| Handheld | Urgency, immediacy, instability | Unmotivated shake in calm scenes |
| Rack focus | Redirect attention between foreground/background | Focus changes that obscure the story |
| POV | Subjective perspective and discovery | Confusing POV with objective coverage |
| Dutch angle | Deliberate tension or instability | Applying it as generic decoration |
| Dolly zoom | Strong psychological disorientation | Using it where no emotional/narrative justification exists |

Distinguish a real camera move from a digital crop/scale animation. If the source is static, describe the effect as a simulated push-in or pull-out.

### 3.4 Face and detail emphasis

- Mention of eyes, gaze, looking, blinking, tears, or seeing can motivate an eye close-up.
- Mention of a smile, laugh, expression, or reaction can motivate a face close-up.
- Mention of hands, touch, holding, writing, or an object can motivate a hand/object insert.
- Mention of lips, whispering, or singing can motivate a mouth close-up only when lip detail is relevant and synchronization is available.
- Use a two-shot or reaction shot when the relationship between characters matters.
- Animate a digital zoom with a deliberate start, peak, and release; keep the subject's eye line stable and preserve resolution.
- Do not use a keyword alone as proof that a particular visual is correct. Respect negation, metaphor, speaker, context, and chronology.

## 4. Action continuity and matching

For action sequences, identify:
1. **Preparation:** subject gets ready or begins movement.
2. **Initiation:** action visibly starts.
3. **Peak/impact:** decisive moment.
4. **Follow-through:** movement continues or resolves.
5. **Reaction:** subject or environment responds.

Select in/out points that preserve enough of these phases for the action to read. Do not cut before the impact or show an unrelated reaction that implies a false cause.

Continuity checks:
- Screen direction and movement vectors.
- Eyeline and spatial geography.
- Position of hands, props, vehicles, and other objects.
- Match-on-action across camera angles.
- Consistent time, lighting, costume, and scene state.
- Correct action distinctions (hit vs miss vs block; kiss vs hug; look vs glance; enter vs exit).
- Avoid repeated use of the same shot unless repetition is intentional.

## 5. Pacing and story structure

Shape the sequence around the content rather than imposing a fixed template:

1. **Hook:** immediate visual or narrative reason to continue.
2. **Setup:** establish who/where/what is necessary for comprehension.
3. **Build:** introduce new information and increase movement, density, or stakes.
4. **Tension:** delay a reveal, hold a reaction, or simplify the sound/image.
5. **Climax:** strongest action, reveal, or emotional beat.
6. **Resolution:** allow the result or reaction to register.
7. **Ending/callback:** resolve the promise or return to an earlier visual motif.

Pacing controls include shot duration, cut frequency, motion intensity, camera movement, sound density, silence, and visual complexity. Increase intensity progressively rather than making every cut fast. Let important expressions and story information breathe.

## 6. Transitions and temporal effects

| Technique | When to use | Review risk |
|---|---|---|
| Straight cut | Default; changes information cleanly | Abrupt continuity mismatch |
| Cut on action | Continue movement across shots | Direction/phase mismatch |
| Match cut | Connect similar shape, movement, or composition | Forced visual analogy |
| J-cut / L-cut | Carry dialogue or sound across a visual cut | Wrong speaker/context |
| Dissolve | Passage of time, memory, or gentle transition | Unclear chronology |
| Whip pan | Fast motivated movement between shots | Excessive blur/disorientation |
| Speed ramp | Emphasize acceleration or impact | Broken motion/lip sync |
| Slow motion | Readable action or emotional detail | Interpolation artifacts or false timing |
| Freeze frame | Emphasize a decisive moment | Unnatural duration |
| Flash/glitch/zoom transition | Specific stylistic effect | Overuse and distraction |

Use the simplest transition that communicates the intended relationship. Do not add a transition to every cut.

## 7. Audio and sound design

- Preserve dialogue intelligibility and source sync.
- Separate dialogue, music, ambience, and effects when the source permits.
- Use J/L cuts to create continuity, not to obscure who is speaking.
- Synchronize impact sounds to visible contact; synchronize whooshes to actual movement.
- Use risers before a supported reveal or musical drop, not as constant background decoration.
- Use silence or reduced ambience deliberately to focus attention.
- Duck music under dialogue and maintain headroom; check loudness and true peaks against the delivery target.
- Do not fabricate diegetic sounds that materially misrepresent what happened.
- Verify lip sync and audio/video offsets after speed changes or frame-rate conversion.

## 8. Colour, lighting, typography

1. Correct exposure and white balance before applying a creative look.
2. Match shots in the same scene; preserve plausible skin tones.
3. Apply looks non-destructively and record LUT/profile names and versions.
4. Use contrast, saturation, temperature, grain, vignette, and halation with restraint.
5. Check SDR/HDR colour management and legal range.
6. Keep titles and captions inside platform safe areas, with correct language shaping and reading speed.
7. Review captions at actual delivery size, including RTL scripts where relevant.

## 9. Audio-semantic and emotion-aware edit decisions

When matching a song, dialogue, or narration to footage:
- Extract timestamped words/segments, speakers, semantic actions, polarity, modality, and literal/figurative meaning.
- Identify who performs the action, who receives it, and which objects/locations matter.
- Analyze candidate footage independently; do not assume the desired shot exists.
- Rank candidates by action, participants, context, visual clarity, temporal fit, continuity, rights, and style.
- Treat emotion as a contextual hypothesis, not a fact inferred from a single word or facial expression.
- Keep unmatched events visible in the edit plan instead of forcing an unrelated shot.
- Use musical beats as timing support, not a reason to cut every beat.
- Require review for ambiguous, sensitive, intimate, violent, or potentially misleading matches.

## 10. Editing plan and execution contract

Before execution, create an EDL or equivalent with:
- Source asset and source hash.
- Source in/out and timeline in/out.
- Frame rate/time base and audio offset.
- Shot purpose and evidence timestamps.
- Action/event, speaker/participant, and confidence.
- Framing, movement, speed, transition, colour, audio treatment.
- Rights/consent state, review status, and approval reference.

Use a supported NLE/timeline interface for editable multi-track work. Use FFmpeg for operations it can reliably perform, such as trim, concat, crop, scale, filters, speed, audio mixing, and transcoding. Do not claim a full NLE edit if only an FFmpeg render or EDL was produced.

Never overwrite originals or a locked cut. Create versioned outputs and retain a rollback path.

## 11. Verification checklist

### Visual
- [ ] Story is understandable without relying on unsupported inference.
- [ ] Shot selection matches the intended action and participants.
- [ ] Screen direction, eyelines, props, and scene continuity are consistent.
- [ ] Important action onset, peak, follow-through, and reaction are visible.
- [ ] Crops preserve faces, hands, objects, captions, and platform safe areas.
- [ ] Zooms and camera effects are motivated and do not expose poor resolution.
- [ ] No unintended black/frozen frames, flashes, clipping, or broken transitions.
- [ ] Colour and exposure are consistent across adjacent shots.

### Audio
- [ ] Dialogue, music, ambience, and effects are balanced.
- [ ] Lip sync and action/effect synchronization are correct.
- [ ] No clipping, abrupt unintended gaps, or distracting noise.
- [ ] Loudness/true-peak target is met.

### Technical and editorial
- [ ] Output duration, resolution, FPS, codecs, and audio streams match the brief.
- [ ] Captions are accurate, synchronized, readable, and correctly shaped.
- [ ] Full render was watched when playback was available; otherwise sampling coverage is disclosed.
- [ ] EDL decisions match the rendered result.
- [ ] Source and output hashes, tool versions, logs, and warnings are recorded.
- [ ] Human approval is recorded where required.

## 12. Reusable learning capture

For each reviewed project, document:
- What the brief asked for and the target audience/platform.
- Which inspection mode and sampling density were used.
- Which editing techniques worked, and why.
- Timestamped before/after examples using rights-cleared evidence.
- What failed: missed action, wrong participant, timing drift, continuity issue, excessive effects, poor crop, audio mismatch.
- Reusable rules and counterexamples.
- Toolchain and versions, plus known limitations.
- Golden test cases and objective acceptance criteria.

Keep brand-specific settings, private footage, raw transcripts, faces/voice data, credentials, and client information out of generic skills. Promote only reusable, reviewed guidance.
