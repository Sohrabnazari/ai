# AI Video Studio workflow

**Status:** agent-facing production specification. The studio workflow and configuration contract are documentation-level deliverables until renderer, asset, voice, and end-to-end pilot gates pass.

## 1. Goal

Provide an English-default conversational workflow in Claude Code or Codex for producing original, editable vertical videos from a topic or supplied brief. Other coding agents may use the same provider-neutral contract, but Claude and Codex are the primary documented entry points.

The user should be able to describe the idea naturally in English by default, select another output locale when needed, and receive a finished, faceless video without appearing on camera, manually editing a timeline, or writing code. The agent proposes concepts, hooks, scripts, visual direction, and a storyboard. After approval, it discovers rights-cleared assets, creates procedural/vector scenes, or invokes an explicitly configured generation provider. It composes narration in the selected output language, animation, captions, sound design, music, cover art, and a final render. It inspects the actual media, applies timestamped feedback in the selected conversation language, and delivers editable source plus verified exports. The user-facing workflow must not expose renderer commands or require the user to understand the internal production pipeline.

This capability is inspired by the public Diyacode Reels Studio feature description: conversational production, faceless educational storytelling, five visual directions, scene construction, narration, subtitles, music, cover, and vertical export. It does not copy branding, scripts, proprietary assets, prompts, or source implementation.

## 2. Reuse existing platform authorities

This extends Media Production. It is not a new platform plane.

| Concern | Canonical owner | Studio behavior |
|---|---|---|
| Task identity, approvals, audit, dependencies | Engineering OS | Consume the approved production task; no second task ledger |
| Models, providers, subscription/API routing, quotas, budgets | AI Coding Hub / provider routing | Use existing routing; never hardcode credentials or silently switch billing |
| Reusable agent instructions | Existing media-production skill | Extend it; no duplicate animate/studio skill |
| Production pipeline and checkpoints | OpenMontage if selected and verified | Use supported manifests/stages; no parallel orchestrator |
| Composition/rendering | One verified renderer per run | Prefer supported OpenMontage renderer; HyperFrames remains optional |
| Media inspection, extraction, transcode | Node.js + FFmpeg/ffprobe profile | Reuse the fixed-argument isolated execution boundary |
| Short-form platform requirements | media-shorts | Re-check platform limits and safe areas before release |
| Editing and delivery QA | video-editing | Reuse captions, colour, timeline, and delivery checklists |
| Assets and final media | Target project's media workspace | Keep private source media, transcripts, generated assets, and renders out of this public template |
| Verification | Media evidence + independent Review Loop | Verify the exact artifact revision |

The installed creative-motion-design-workflow.md remains the canonical visual-design and motion-graphics authority. Reuse its project-scoped motion library, reference reconstruction, semantic beat mapping, editable scene components, sample-to-full-render gates, and review contracts rather than creating a second design system or asset library. Current OpenMontage, HyperFrames, VoiceStudio, and FFmpeg integration statuses remain as recorded in roadmap.md. A specification or valid fixture is not a working adapter or production render.

## 3. Output profile

The first target is a faceless educational short-form video. The same workflow can support explainers, product education, technical tutorials, history, science, finance, food, and brand storytelling.

Default vertical profile:
- Canvas: 1080 × 1920, 9:16.
- Frame rate: 30 FPS unless the approved brief requires another supported rate.
- Container: MP4; codec/profile comes from the verified renderer and delivery requirements.
- Audio: narration-led mix with ducked background music and sound effects.
- Captions: burned-in captions plus a separate subtitle file where supported.
- Text: safe-area aware, legible at phone size, and checked for clipping.
- Duration: determined by story and platform limits; do not pad scenes arbitrarily.
- Deliverables: final video, editable project/source, caption file, cover image, caption/copy draft, asset manifest, and run evidence.

Do not infer that a format is currently accepted by a platform. Re-check official platform specifications before release and record the lookup date.

## 4. Visual style system

Provide five original, editable presets. They are starting points, not instructions to imitate a named creator.

| Preset ID | Direction | Scene grammar | Motion language |
|---|---|---|---|
| isometric | Clean isometric 3D | Modular objects, simple environments, diagram-like layouts | Slow orbit, controlled dolly, object assembly |
| diorama | Miniature world | Layered terrain, small buildings, people/props, atmospheric depth | Parallax, push-in, reveal |
| clay | Soft clay-inspired | Rounded forms, tactile materials, soft shadows | Gentle squash/stretch, stop-motion-inspired timing |
| paper | Layered paper craft | Cutout shapes, stacked layers, visible paper texture | Layer reveal, fold, slide, shadow parallax |
| flat | Flat motion graphics | Typography, icons, diagrams, charts, vector scenes | Kinetic typography, wipes, shape transitions |

These five labels are high-level studio presets. Compile the selected preset into the existing project-scoped style profile and motion-graphics library defined by creative-motion-design-workflow.md; do not create a second visual library. A style profile defines:
- Semantic palette tokens: background, surface, primary, secondary, accent, text, muted.
- Typography roles: display, heading, body, caption, with font source and license.
- Shape, stroke, shadow, texture, lighting, and depth conventions.
- Camera movement vocabulary and allowed transition families.
- Caption hierarchy, line length, contrast, safe area, and animation.
- Timing rules, easing, transition duration, and motion intensity.
- Accessibility alternatives: reduced motion, contrast, readable text, and non-colour cues.

A project may define up to eight named palettes initially. This is a configuration limit, not a bundled asset claim. Fonts must be explicitly installed/licensed or supplied by the user. No font or visual asset is silently downloaded.

### Style extraction from a reference video

When a user supplies an owned or licensed reference:
1. Record its hash, provenance, permission, and intended use.
2. Extract representative frames using the existing FFmpeg frame-extraction profile.
3. Analyze composition, palette, typography, spacing, material, depth, camera, pacing, transitions, and caption treatment.
4. Separate observed traits from model guesses and record confidence.
5. Produce a new project-scoped style profile using broad visual principles.
6. Ask the user to approve the profile before generating a full sequence.
7. Do not reproduce protected logos, characters, proprietary assets, exact scene sequences, or a living creator's distinctive identity. A reference is for high-level direction, not cloning.

## 5. End-to-end workflow

### Stage 0 — Start and configure

The first-run conversation and all agent-facing instructions are English by default. Output language is a project-level setting; users may request Persian or another supported locale. Accept English requests by default, mixed-language technical terms, and voice/transcript input when a configured transcription provider is available. Use another conversation language only when explicitly requested. The first-run conversation gathers only blocking details. Infer sensible defaults and ask one concise question when a decision prevents progress. Do not make the user fill out a long production form or learn a timeline editor.

Create a project-scoped studio profile containing:
- project/channel name and audience;
- topic domain, language(s), tone, and factual-source expectations (default to the explicitly selected project output language);
- selected style preset and palette;
- typography and caption rules;
- platform/output profile and target duration;
- narration mode (provided audio, approved TTS provider, or no voice);
- music/sound policy and allowed asset sources;
- budget ceiling, generation permissions, and approval checkpoints.

Never store provider tokens, cookies, account identifiers, or raw authentication state. Use opaque references to existing secret management when needed.

### Stage 1 — Ideation and script

1. Generate a small set of distinct, audience-relevant concepts.
2. For each, provide a one-sentence promise, target viewer, opening hook, narrative arc, and visual feasibility.
3. Recommend one concept with a clear rationale.
4. Draft natural spoken narration in the requested language.
5. Structure it as hook, setup, explanation, payoff, and optional CTA.
6. Add sources for factual claims; mark uncertainty and request review.
7. Estimate runtime using a realistic speaking pace.
8. Prepare voice direction separately from spoken text.

Never fabricate facts, citations, customer results, product screens, statistics, quotes, or testimonials. Keep the script editable and versioned.

**Approval checkpoint:** concept and script before voice generation or paid asset generation.

### Stage 2 — Storyboard and shot plan

Use the existing creative-motion-design workflow's semantic beat map and scene-review process as the canonical visual contract. The studio storyboard schema is a lightweight production envelope for profile linkage, frame timing, asset references, and renderer-neutral camera/animation intent; it does not replace the richer scene/motion library. Each scene includes:
- stable scene ID and script/voice segment reference;
- start/end frame or time range;
- purpose and viewer takeaway;
- composition and subject hierarchy;
- visual metaphor or factual diagram;
- style tokens and lighting/material direction;
- required assets and rights status;
- camera framing, movement, and focus;
- object/character animation and timing;
- on-screen text and caption treatment;
- transition in/out and sound cue;
- renderer capabilities required;
- review risk and factual validation.

Create storyboard previews/contact sheets before a full render. Flag missing assets, unsupported effects, contradictory visual directions, and uncertain cost/runtime.

**Approval checkpoint:** storyboard, style, and asset plan.

### Stage 3 — Asset discovery and creation

Use this order:
1. User-provided assets with documented rights.
2. Existing project assets whose license and provenance are recorded.
3. Search a configured asset catalogue with explicit license metadata.
4. Create original vector/2D assets or procedural geometry.
5. Invoke an approved image/3D generation provider when configured and approved.

Asset catalogue requirements:
- stable asset ID, source URL or project-relative path, author/provider, retrieval date;
- license identifier/reference and commercial-use/redistribution constraints;
- attribution text where required;
- consent/release status for identifiable people or voices;
- file hash, media type, dimensions/format, and model provenance if generated;
- allowed use and restrictions.

Never advertise a fixed number of bundled models. The reference product advertises a large model library, but this repository must not claim or vendor one until independently sourced, counted, license-audited, and maintained.

For 3D scenes, prefer a verified existing model or simple procedural geometry. Three.js and other 3D libraries remain optional candidates; adopt one only after renderer compatibility, performance, determinism, output quality, and license checks. Do not make GPU or local model weights mandatory. A 2.5D, SVG, CSS, or flat-scene fallback remains available.

Unknown/restricted rights block the asset. Generated output is not proof that the underlying model or source assets are licensed for the intended use. The pack's offline validator checks local path confinement, symlinks, file hashes, license/usage flags, attribution, consent references, and generated-model provenance. Run it before rendering:

```bash
python3 .ai/vendor/packs/media-production/tools/media_asset_catalogue.py validate .ai/media/studio/asset-catalogue.json --workspace .
```

The validator never downloads, copies, executes, or uploads assets. External asset search/catalogue adapters remain separate and unimplemented.

### Stage 4 — Narration and audio

For Persian output, verify natural phrasing, pronunciation of names and technical terms, correct Persian/Arabic character forms, punctuation, and speaking rhythm. Do not assume a generic multilingual voice is suitable: listen to the complete generated narration before approving it. Keep narration text in Unicode and preserve a separate normalized subtitle representation where the renderer requires it.

Support three explicit modes:
- provided-audio: user supplies a recording or approved voice file.
- provider-tts: invoke a configured, eligible TTS provider through existing provider routing.
- none: music/sound design and captions without narration.

For TTS:
1. Check provider availability, model capability, language quality, privacy/retention, terms, cost, and quota.
2. Generate from the approved script and voice direction.
3. Preserve the exact script version and provider/model/version metadata.
4. Listen to the result; verify pronunciation, pauses, emphasis, clipping, and language quality.
5. Revise only approved text/audio sections and retain history.

Voice cloning requires explicit, recorded consent from the voice owner. Do not imitate a real person's voice without authorization. Persian and other language support must be verified with native-speaker listening tests; do not infer quality from a provider's language list.

Audio mix:
- narration remains intelligible and dominant;
- background music is licensed and ducked under speech;
- sound effects support meaning and do not obscure words;
- loudness/true-peak targets are chosen for the delivery platform and verified;
- no copyrighted commercial music is copied from a reference video.

### Stage 5 — Scene composition and animation

Delegate detailed visual grammar, editable motion components, reference analysis, and scene composition to creative-motion-design-workflow.md and its project-scoped motion library. The studio layer supplies the approved topic/script/storyboard, asset references, narration timing, and output profile. Keep source files, generated assets, scene data, and final renders separate.

Principles:
- use explicit frame/time values; no wall-clock timers for synchronization;
- centralize palette, typography, spacing, safe-area, and motion tokens;
- use reusable components for recurring objects and transitions;
- keep 3D scene state deterministic for fixed seeds and inputs where possible;
- document nondeterministic provider outputs and preserve source artifacts;
- ensure fonts and glyph shaping work for the target script, including RTL;
- avoid text baked into generated images when editable captions are possible;
- keep scene duration, camera paths, and audio cues in machine-readable storyboard data;
- do not create a second orchestrator or renderer.

A renderer must support requested effects or the scene must degrade gracefully to an approved simpler treatment. Do not silently substitute an unrelated effect.

### Implemented offline renderer starter (limited capability)

The pack includes `tools/video-studio-renderer.mjs`, a small Node.js/FFmpeg starter used to prove the vertical storyboard-to-MP4 boundary without paid providers, a GPU, network access, or external media. It creates deterministic 1080×1920 title-card scenes from an approved storyboard, concatenates them, adds a silent AAC track, probes the final MP4, and returns SHA-256 and stream metadata.

Run it from the consuming project after installing the pack:

```bash
node .ai/vendor/packs/media-production/tools/video-studio-renderer.mjs \
  --storyboard .ai/media/studio/storyboard.json \
  --output .ai/media/studio/preview.mp4 \
  --workspace .
```

This is a renderer smoke starter, not the finished studio renderer. It deliberately rejects scene asset references and animation instructions. It does not generate imagery, 3D geometry, narration, music, subtitles, cover art, editable motion components, or guarantee RTL shaping. Use it only for deterministic placeholder previews; VS-3 remains in progress until scene components, transitions, caption rendering, and an independently reviewed 10–15 second pilot are implemented.

### Stage 6 — Captions, music, and composition

- Derive caption timing from approved transcript/word timestamps or validated narration alignment.
- Compile an approved caption-track JSON file into SRT or WebVTT with `video-studio-captions.mjs`; validate ordered, non-overlapping timestamps and phone-readable line lengths before render.
- Keep caption text editable and preserve language/script metadata.
- Validate RTL ordering, punctuation, ligatures, diacritics, mixed Latin/numeric tokens, line breaks, and font fallback.
- Place titles and captions inside platform safe areas.
- Synchronize cuts, camera movement, sound cues, and emphasis with narration beats.
- Mix voice, music, and effects through the selected pipeline.
- Produce separate subtitle files where supported and a burned-in version when requested.
- Create a cover from an actual approved scene or original composition; do not misrepresent it as a final-video frame if it is not.

### Stage 7 — Render and verify

Preflight exact versions and capabilities before rendering. Pin renderer/runtime versions and container digest when applicable. Run untrusted media processing in a non-root, resource-limited, isolated environment with network egress disabled.

Machine checks:
- output exists, is non-empty, and has the expected hash;
- ffprobe confirms container, video/audio streams, dimensions, frame rate, duration, codec, and audio sample rate;
- actual duration and frame count are within approved tolerance;
- audio begins/ends correctly and is synchronized;
- captions exist, are readable, and have valid timestamps;
- no missing assets, corrupt frames, unexpected black/blank frames, or severe clipping;
- scene boundaries and transitions render without missing fonts or glyphs;
- safe areas, aspect ratio, and cover dimensions are correct;
- output/source/evidence paths remain inside the declared project workspace.

Human review:
- watch the complete export at normal speed;
- inspect a representative frame from every scene and all transitions;
- listen to the complete audio mix;
- verify factual claims, visual implications, captions, spelling, and pronunciation;
- review asset rights and consent;
- approve or reject the exact artifact revision.

A successful process exit code is not proof of a valid video. No production is complete without media probe, output hashes, visual/audio/caption/rights checks, and human approval.

### Stage 8 — Revision and delivery

Bind feedback to an exact artifact revision:
- artifact ID, revision, timestamp/frame, scene ID;
- scope (visual, camera, text, caption, narration, audio, timing, global style);
- observation, requested change, priority, reviewer, status;
- linked source change and subsequent verification.

Resolve conflicting notes before implementation. Apply only bounded approved changes. Re-render affected scenes when supported; otherwise render the complete composition. Verify accepted notes against the new revision.

Deliver:
- final MP4;
- editable composition and scene source;
- storyboard and approved script;
- audio and subtitle source files;
- cover image;
- caption/description/hashtags draft;
- asset/license/provenance manifest;
- run evidence with tool versions, hashes, costs, retries, QA results, and human decisions.

Publishing/scheduling is separate from file delivery and requires explicit approval for the exact media, caption, account, and destination. The studio does not autonomously publish.

## 6. Conversational interface

Natural language is the primary interface. Examples:
- "Create a 45-second Reel about how a CPU works."
- "Give me five video ideas for this channel."
- "Use the isometric style and the blue palette."
- "Make the hook shorter and the first scene more surprising."
- "Show me the storyboard before rendering."
- "Use my uploaded narration; don't generate a voice."
- "Replace the third scene with a miniature factory."
- "Make captions larger and keep them inside the safe area."
- "At 00:17, the camera moves too quickly; slow it down."
- "Render a low-resolution preview first."
- "Export the final vertical MP4, cover, SRT, and caption draft."

The agent summarizes current project state, identifies the exact stage, lists blockers, and requests approval only at defined checkpoints. It should not ask users to repeat facts already present in the brief or project files.

## 7. Agent task boundaries

Use the existing agent workforce and create task-scoped assignments only.

| Role | Owns | Required output |
|---|---|---|
| Producer | Brief, schedule, budget, approvals, dependencies | Approved production plan |
| Creative director | Style, palette, visual consistency | Versioned studio profile |
| Scriptwriter/researcher | Script, hook, sources, voice direction | Approved script and claim/source map |
| Storyboard artist | Beats, scenes, camera, transitions | Validated storyboard |
| Asset curator | Search, provenance, license, consent | Asset manifest |
| Scene engineer | Editable scene source and animation | Source files and scene render evidence |
| Audio producer | Narration, timing, mix, SRT alignment | Audio and caption evidence |
| Compositor | Timeline, transitions, final render | Rendered output and tool evidence |
| Independent QA | Technical, visual, audio, caption, rights review | Revision-bound QA report |

Parallelize research, independent asset creation, and isolated scenes only when file ownership is explicit. One integration owner controls shared design tokens, timeline, audio mix, and final assembly. The implementer cannot approve its own final delivery.

## 8. Provider and renderer selection

No vendor is mandatory. Resolve capabilities from existing provider/tool registries and runtime preflight.

| Capability | Candidate boundary | Adoption rule |
|---|---|---|
| Pipeline/stage coordination | OpenMontage | Existing candidate; adapter remains unimplemented until X5 evidence |
| HTML/CSS/JS composition | HyperFrames | Existing optional candidate; X3 smoke/render evidence required |
| Voice/TTS/transcription | Existing configured hosted provider or VoiceStudio | Check availability, language quality, terms, consent, privacy, and cost |
| Frame extraction/probe/transcode | Node.js + FFmpeg/ffprobe | Reuse existing isolated execution profile |
| 3D scenes | Procedural geometry or optional Three.js | Pilot only; no mandatory dependency |
| 3D/image asset discovery | Configured, rights-aware catalogue | No bundled library or model-count claim without audit |
| AI image/video generation | Existing eligible provider routing | Approval for paid generation and external data transfer |

Use one pipeline orchestrator and one renderer per run. OpenMontage may own its own rendering path; do not force HyperFrames into it unless a compatibility test demonstrates a benefit. Never hardcode a model alias, API key, account, quota, or price.

## 9. Browser interface and installation

The installable browser UI lives at `studio-ui/index.html`. After installing the `media-production` pack, open `.ai/vendor/packs/media-production/studio-ui/index.html` directly in a browser. It provides controls for:

- Project topic, audience, locale, tone, hook, key points, script mode, and CTA.
- Reels/Shorts/TikTok destination, target duration, and frame rate.
- Five visual styles, visual source, palette, animation intensity, pacing, and transitions.
- Narration mode and voice direction, music source/mood/level, and sound effects.
- Caption style/position/burn-in/sidecar format, delivery files, asset sources, and generation budget.
- Live illustrative preview, profile JSON import/export, and a copyable Claude Code/Codex production brief.

The UI is a local configuration builder, not a renderer or generation service. It has no server, account, network calls, database, external scripts, or credential fields. The preview is illustrative. Export the profile to the target project's private `.ai/media/studio/` workspace and attach it to the agent brief. The agent must inspect provider and renderer availability, validate the profile, and follow all approval gates.

~~~bash
python3 installer/manage.py plan /path/to/project @video-studio
python3 installer/manage.py install /path/to/project @video-studio
python3 installer/manage.py install /path/to/project @video-studio --apply
npx skills add Sohrabnazari/ai --skill media-production -y -a claude-code
~~~

The installer remains dry-run by default. Review conflicts and resolved dependencies before applying. The pack installs documentation, schemas, templates, offline tools, and the browser UI; it does not install external applications, models, API credentials, MCP servers, or GPU runtimes.

## 10. Implementation phases and status

~~~bash
python3 installer/manage.py plan /path/to/project @video-studio
python3 installer/manage.py install /path/to/project @video-studio
python3 installer/manage.py install /path/to/project @video-studio --apply
npx skills add Sohrabnazari/ai --skill media-production -y -a claude-code
~~~

The installer remains dry-run by default. Review conflicts and resolved dependencies before applying. The pack installs documentation and templates only; it does not install external applications, models, API credentials, MCP servers, or GPU runtimes.

## 10. Implementation phases and status

This is a new studio workflow built on the existing X1–X6 Media Production roadmap. It does not reset or overstate those milestones.

| ID | Work | Acceptance evidence | State |
|---|---|---|---|
| VS-UI | Local browser configuration interface | Offline UI structure/syntax tests, profile schema validation, import/export behavior, responsive/accessibility review | Implemented in this branch; CI/review pending |
| VS-1 | Agent workflow, profile schema/template, action tag | Pack/skill/action-tag validators and valid fixture | This PR |
| VS-2 | Storyboard schema/template and scene contract | Positive/negative fixture tests; stable timing and asset references | Planned |
| VS-3 | Renderer scene starter for vertical output | 10–15s reproducible render, editable source, frame/hash/ffprobe evidence | In progress: offline title-card renderer and synthetic CI smoke; full scene renderer/pilot remains open |
| VS-4 | Rights-aware asset catalogue adapter | License/consent provenance tests and safe search smoke | In progress: offline local manifest validator implemented; external search adapter remains planned |
| VS-5 | Voice and caption integration | Provider preflight, consent gate, language listening results, subtitle sync evidence | In progress: offline SRT/VTT compiler and timing checks; TTS/transcription integration remains planned |
| VS-6 | End-to-end studio pilot | Full 30–60s vertical reel, independent review, reproducibility, cost/time and failure evidence | Planned; depends on X5 |
| VS-7 | Revision workflow and golden-task evaluation | Timestamped revision fixture, accepted-note verification, cross-provider evaluation | Planned |

Report progress separately:
- Documentation/contracts: VS-1 is complete only after validators pass and the PR is reviewed.
- Runtime adapters: no new runtime implementation is claimed by this PR.
- Rendered production evidence: none until VS-3 through VS-6 pass.
- Publishing: always a separate human-approved operation.

## 11. Testing strategy and acceptance criteria

### Offline tests (no live database, paid API, or GPU required)

- Validate studio profile and storyboard schemas with valid and invalid fixtures.
- Validate action tag references to real packs and skills.
- Validate manifest source/destination paths and safe installer dry-run behavior.
- Validate style preset IDs, palette token completeness, output dimensions, and allowed platform values.
- Validate scene IDs, unique ordering, positive duration, non-overlapping frame ranges, asset references, and caption timing.
- Validate that unknown/restricted asset rights and missing voice consent block production.
- Validate that profiles contain no secret-like fields or raw provider credentials.
- Validate that no runtime adapter is marked implemented merely because a schema fixture is valid.

### Runtime tests (only after the adapter exists)

- Run synthetic-media smoke tests in a pinned, non-root container.
- Test missing binary, unsupported codec, malformed media, path traversal, symlinks, oversized input, timeout, cancellation, and partial-output cleanup.
- Verify fixed-argument process invocation, no shell interpolation, workspace confinement, egress disabled, and CPU/memory/disk/time limits.
- Render a 10–15 second sample with deterministic scene timing, narration, captions, and music.
- Probe metadata, extract frames, compute hashes, and visually inspect every scene.
- Test RTL/Persian glyph shaping, mixed-script text, and native-speaker voice quality independently.
- Test resume/retry behavior and ensure source files and prior revisions remain intact.
- Run an independent read-only review of the exact implementation and evidence.

### Definition of done

- The @video-studio action tag resolves only to registered packs and real skills.
- A coding agent can follow the installed workflow from topic to approved brief, script, storyboard, asset plan, and handoff.
- The studio profile is schema-validated and contains no credentials.
- A real renderer/voice/asset adapter is never claimed until smoke and compatibility evidence passes.
- The eventual end-to-end pilot produces a playable vertical video with editable source, captions, audio, cover, and evidence.
- Every asset has provenance/rights status; every voice clone has explicit consent.
- Technical checks and independent human review are bound to the exact final artifact.
- Publishing requires separate explicit approval.

## 12. Risks, dependencies, and rollback

Risks:
- Upstream renderer or pipeline interfaces may change.
- 3D scenes may be expensive or slow; use simple/2.5D fallbacks and preview gates.
- Provider TTS/image/video capabilities, terms, quotas, and pricing change; discover at runtime.
- RTL captions and Persian voice quality may fail despite schema-valid output.
- Asset catalogues may expose ambiguous licenses or non-commercial restrictions.
- Large media files can exhaust disk or worker capacity.

Mitigations:
- Keep every provider/renderer optional and version-pinned.
- Estimate costs and request approval before paid generation.
- Preserve source media, editable source, revisions, and evidence.
- Use bounded resource limits, cancellation, and safe temporary directories.
- Stop on unknown rights, consent, or unsupported capabilities.
- Keep the existing X1–X6 baseline and revert only studio-specific additions if a regression is found.

Rollback:
1. Do not delete user media or project-local source during rollback.
2. Revert studio-only manifest and action-tag additions through a reviewed commit.
3. Use existing pack installer rollback only when its lockfile and hashes confirm managed files are unchanged.
4. Preserve run evidence and failure reports for diagnosis.
5. Do not remove shared media-production capabilities or existing X1–X6 work as part of studio rollback.


## 12. English-default conversational UX and localization contract

The intended product promise is: the user talks naturally to Claude Code or Codex in English by default, does not need to appear on camera, manually edit a timeline, or write code, and receives a finished video. Output localization is independent: Persian and other languages are optional project settings and must pass locale-specific QA. Treat this as a user-experience target, not a claim that every runtime adapter is already implemented.

- **Input:** English natural-language brief by default; optional localized brief, optional reference video/image, optional brand assets, and optional narration/voice sample with documented consent.
- **Conversation:** keep questions minimal; infer defaults; present concise concepts, scripts, storyboard approvals, errors, logs, and technical documentation in English. Technical implementation details stay behind the studio workflow.
- **Reference analysis:** when a user supplies a reference they own or may lawfully use, extract broad design attributes (palette, composition, pacing, transitions, typography, camera language). Do not copy exact scenes, logos, characters, proprietary assets, or a creator's distinctive identity.
- **No-camera mode:** default to faceless visual storytelling: diagrams, objects, typography, procedural scenes, licensed stock, and approved generated visuals. Never fabricate a real person's likeness or voice.
- **No-manual-editing mode:** the agent composes the timeline and performs revisions from natural-language feedback such as “Make this scene shorter” or “Make the subtitles easier to read”. The user may optionally open editable source, but this is not required for normal use.
- **Localization:** support Persian RTL layout, glyph shaping, ZWNJ, punctuation, mixed-script text, line breaking, and safe-area-aware captions only through a renderer that passes actual frame-level golden tests. Do not claim locale support from schema acceptance or font availability alone.
- **Voice:** use English TTS by default only when a configured provider passes quality, terms, privacy, quota, and cost checks. Other spoken languages, including Persian, require separate native-speaker listening tests. If quality is insufficient, request user audio or deliver a no-narration alternative.
- **Delivery:** provide MP4, editable project/source, SRT or VTT subtitles, cover, post caption, asset/license manifest, and verification evidence. Clearly disclose any unavailable deliverable.
- **Honesty:** until VS-3 through VS-6 have reproducible evidence, describe this as a documented workflow/specification, not a functioning one-prompt-to-video runtime.
