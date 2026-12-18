# Phase 11 — Media Production Pipeline

Six phases, separate from the platform's foundational delivery sequence.

| ID | Phase | Scope | Exit evidence | State |
|---|---|---|---|---|
| X1 | Research and license baseline | Assess tool roles, capabilities, licenses, and risks | Source-linked assessment and explicit boundaries | Complete |
| X2 | Architecture and contracts | Define ownership, lifecycle, schemas, skill, safe pack | Pack/skill validators and valid fixtures | Complete |
| X3 | HyperFrames renderer adapter | Preflight, version pinning, composition template, deterministic render | 10–15s local render, output hash, ffprobe/frame-count evidence | Planned |
| X4 | VoiceStudio voice adapter | Local preflight/API, model/license inventory, consent, language evaluation | Voice and transcription/dubbing smoke tests; English/Persian listening results | Planned |
| X5 | OpenMontage pipeline adapter | Pipeline selection, tool discovery, checkpoints, resume, approval mapping | Real pipeline execution through normalized lifecycle | Planned |
| X6 | End-to-end pilot and adoption decision | Combine pipeline, renderer, voice, rights, cost, and quality gates | Ahriman cinematic + technical demo, reproducible evidence, go/no-go | Planned |

```mermaid
flowchart TD
 X1[Research + licensing] --> X2[Architecture + contracts]
 X2 --> X3[HyperFrames adapter]
 X2 --> X4[VoiceStudio adapter]
 X3 --> X5[OpenMontage pipeline adapter]
 X4 --> X5
 X5 --> X6[End-to-end pilot + decision]
```

## Progress

- Phase/documentation delivery: **2/6 (33.3%)** by phase count.
- Runtime integration: **0/4 (0%)**; X3–X6 have not been executed.
- No app is installed, no adapter is connected, and no media render is claimed.

```mermaid
xychart-beta
 title "Phase 11 delivery status"
 x-axis ["Complete", "Planned"]
 y-axis "Phases" 0 --> 6
 bar [2, 4]
```

33.3% is a milestone-count indicator, not effort-weighted progress. Update only from evidence-backed phase states.

## X6 acceptance metrics
- Duration within ±1 second; correct dimensions, FPS, container, audio, and captions.
- No unlicensed footage/music/fonts or unconsented voice clones.
- Human approval at concept, script, asset, final-render, and publish checkpoints.
- Estimated vs actual cost, render time, retries, and manual interventions recorded.
- Re-run produces equivalent timing/frames for deterministic inputs.
- Persian quality reported separately from English.

## Stop conditions
- Keep integrations optional and independently disableable.
- If OpenMontage supports the required renderer/voice path, prefer the supported path over a parallel adapter.
- Stop if license, consent, or asset rights cannot be established.


## Creative motion-design workflow extension

The transcript-driven editing and code-first motion-design workflow is specified in [creative-motion-design-workflow.md](creative-motion-design-workflow.md). It extends X3's future renderer work without creating another platform phase, orchestrator, skill registry, or media runtime.

- MMD-1: pack guide and skill routing — documentation change in the current review branch.
- MMD-2: extend production brief/evidence only if a pilot proves missing fields — planned.
- MMD-3: project-scoped HTML/CSS/JS/SVG scene starter using the selected existing renderer — planned.
- MMD-4: revision-bound timestamped review notes — planned.
- MMD-5: supervised pilot with rights-cleared, non-sensitive assets — planned.
- MMD-6: golden-task evaluation and reviewed skill calibration — planned.

No renderer, transcription provider, review editor, or external skill is installed by this extension. Keep X3–X6 runtime status unchanged until corresponding evidence exists.


## External tool adoption backlog

This backlog is subordinate to X3–X6 and does not add another media-production phase.

| Priority | Candidate/work | Next action | Acceptance evidence | State |
|---|---|---|---|---|
| P0 | Existing Media Production workflow | Keep current pack, skill, FFmpeg/ffprobe guidance and MMD workflow as the single reusable entry point | Existing pack/skill validation remains green; no duplicate orchestrator or renderer | Current baseline |
| P1 | ffmpeg-skill versus Node.js + FFmpeg Docker profile | Complete the isolated baseline and compare a pinned ffmpeg-skill release against it | Contract coverage, path confinement, protocol restrictions, timeout/cancellation, deterministic outputs, ffprobe verification, independent security review and resource/cost comparison | In progress — baseline smoke passed locally and in CI; third-party package comparison pending |
| P2 | Official Higgsfield Editorial Motion Graphics MCP | Use only as an opt-in hosted provider when the requested creative task requires it | Workspace owner approval, credit cap, data-flow/retention review, output-rights review and successful small sample | Optional; no connection |
| P3 | ghost-editor | Revisit for talking-head reel production only after Linux compatibility or a supported host is demonstrated | Dependency/security review, data-sharing disclosure, sample reel and measured quality/resource use | Deferred |
| P3 | claude-shorts | Revisit only if long-form segment extraction remains a proven gap | Comparative benchmark against canonical pipeline; no duplicate renderer or dependency set without measurable benefit | Deferred |
| Reject | Vendor OpenMontage or add another full media platform | Keep existing adapter boundary and upstream license review | No new platform required; any future integration must pass license and compatibility review | Not planned |

### P1 FFmpeg comparison protocol

1. Pin an exact ffmpeg-skill release; do not install an unpinned latest version into the shared agent environment.
2. Run its installer and tools only in a disposable environment. Inspect package contents and MCP tool permissions before enabling it.
3. Use synthetic media generated locally; no private footage or external URLs.
4. Restrict reads/writes to a temporary fixture root, disable network egress, run non-root, and apply CPU, memory, disk and time limits.
5. Exercise probe, cut, join, captions/overlay, audio handling, verify, invalid input, path traversal attempts, protocol/playlist rejection, timeout and cancellation.
6. Compare outputs and evidence against the existing Node.js + FFmpeg contract. Check whether it can be used as an execution backend without becoming a second orchestrator.
7. Ask an independent reviewer to inspect the exact pinned source, security boundary, test evidence and maintenance burden.
8. Adopt one canonical implementation only if it materially reduces maintenance or improves safety/verification. Otherwise retain the current documented profile.

No user workstation or Brain/AI installation, third-party skill install, MCP connection, API key, or paid generation is part of this change. The repository CI workflow builds a disposable test image with FFmpeg for the synthetic smoke test only.

### P1 baseline smoke evidence — 2026-12-04

- Reproducible test: tests/media/ffmpeg-smoke.mjs.
- The existing tests/media/validate.py schema/fixture validator is now part of .github/workflows/validate.yml.
- CI-only container: tests/media/Dockerfile.smoke, invoked by .github/workflows/media-ffmpeg-smoke.yml.
- Local execution passed on Node.js 22.16.0, FFmpeg 7.1.5 and ffprobe 7.1.5.
- Generated a 3-second synthetic 320×240, 30 fps video with AAC audio; ffprobe confirmed the streams and duration.
- Extracted exactly three JPEG frames; ffprobe confirmed 320×240 output and the test recorded a SHA-256 digest.
- Confirmed paths containing spaces, non-shell argument execution, invalid-input rejection, and timeout termination.
- Re-ran successfully as an unprivileged local user. Docker execution is delegated to the new GitHub Actions workflow; its result must pass before the container smoke is considered verified.
- This is baseline evidence only. The third-party ffmpeg-skill package has not been installed or executed, and the production Node adapter/image remains unimplemented.


## AI Video Studio extension

The conversational short-form studio composes the existing media-production, media-shorts, video-editing, and creative-motion-design capabilities. It does not create another orchestrator, visual library, provider registry, or renderer. The detailed product and agent contract is in [video-studio-workflow.md](video-studio-workflow.md).

### Evidence-backed status

| ID | Work | Acceptance evidence | State |
|---|---|---|---|
| VS-UI | Local browser configuration interface | Offline structure/syntax tests and profile validation; manual browser, responsive, keyboard and accessibility review | Implemented; automated checks pass; manual QA remains |
| VS-1 | Agent workflow, profile schema/template, action tag | Pack/skill/action-tag validators and valid fixture | Implemented; CI passed |
| VS-2 | Storyboard schema/template and scene contract | Positive/negative fixture tests; stable timing and asset references | Implemented; CI passed |
| VS-3 | Renderer scene starter for vertical output | 10–15s reproducible scene render, editable source, frame/hash/ffprobe evidence | Partial: 15s three-scene 1080×1920 offline composition, per-scene colors, title fade/slide, two fade-through-black transitions, frame hashes and ffprobe evidence; isolated CI smoke passes. Layered scene components, asset support, audio/captions and reviewed pilot remain |
| VS-4 | Rights-aware asset catalogue | Local manifest validation plus safe, rights-aware source adapter | Partial: local path/hash/license/consent validator implemented; external catalogue adapter remains |
| VS-5 | Voice and caption integration | Provider preflight, consent gate, language listening results, subtitle sync evidence | Partial: SRT/VTT compiler and timing checks implemented; TTS/transcription adapters and language QA remain |
| VS-6 | End-to-end studio pilot | Full 30–60s vertical reel, independent review, reproducibility, cost/time and failure evidence | Not started; depends on VS-3/4/5 and pipeline decision |
| VS-7 | Revision workflow and golden-task evaluation | Timestamped revision fixture, accepted-note verification, cross-provider evaluation | Not started; depends on a working pilot |

**CI status at 2026-12-18:** commit `b67f4ddad25b79ec79647538a97a10c27eb683d5` passed the full repository validation workflow and isolated Media FFmpeg smoke (workflow runs 3294 and 75). The smoke generated a 15-second, 1080×1920, 30 fps MP4 from three scenes; exercised two title animations and two fade-through-black transitions; checked three distinct representative frame hashes and ffprobe metadata; and rejected invalid animation targets, colors, transitions and timeline data. This verifies the offline scene-composition foundation only. It does not verify rich layered/object animation, external assets, hosted provider integration, generated assets, narration quality, or a customer-ready video. Subsequent documentation-only changes describe this tested implementation.

### Remaining implementation plan

The order below is deliberate. Keep each milestone independently testable and do not claim a later stage is complete because an earlier contract or mock passed.

| Order | Milestone | Implementation scope | Required exit gate |
|---|---|---|---|
| 0 | Stabilize and review current branch | Complete manual UI review; inspect latest CI and full diff; preserve the PR #362 dependency; after #362 merges, retarget #379 to `main` and rerun CI | #362 merged first; #379 combined diff reviewed; all required checks green |
| 1 | VS-3A — Scene composition foundation | Define a versioned scene graph/timeline contract; implement reusable 2D scene primitives, typography, backgrounds, transforms, easing, camera-like pans/zooms, transitions and deterministic timing using the existing renderer boundary | Synthetic 10–15s 1080×1920 video with at least 3 distinct scenes, 2 transitions, editable source, extracted frames, ffprobe metadata and hashes |
| 2 | VS-3B — Motion and render reliability | Add layered composition, keyframes, easing, safe-area guides, font loading/fallback, audio-track composition and graceful capability fallbacks; retain a low-resolution preview path | Golden-frame tests; deterministic timeline tests; cancellation/timeout/partial-output cleanup; isolated render smoke; independent visual review |
| 3 | VS-4 — Asset source adapter | Define provider-neutral search/import interface; support user-provided files first, then optional configured stock/catalogue sources; capture source URL/ID, creator, license, permitted use, attribution, expiry, consent and content hash; require approval before paid acquisition or external upload | Offline fake-adapter contract tests plus one opt-in real-source smoke; unknown/expired/restricted rights block rendering; path and provenance security review |
| 4 | VS-5A — Voice and transcription adapters | Discover capabilities through existing provider routing; define TTS/transcription request/result contracts, language/voice metadata, cost/quota preflight, consent and privacy checks; add deterministic fake provider for CI | Offline contract tests; no-secret fixture; explicit consent tests; provider timeout/retry/cancellation tests; one approved English voice sample with human listening review |
| 5 | VS-5B — Audio and subtitle synchronization | Align approved narration to captions; compose voice/music/SFX; add loudness/peak checks and subtitle timing; verify fonts, line wrapping, safe areas and mixed-script rendering | Audio/video sync and subtitle golden tests; complete listen-through; English quality report. Persian/RTL remains a separate release gate requiring shaping/frame inspection and native-speaker review |
| 6 | VS-6 — End-to-end supervised pilot | Execute one 30–60s faceless video from brief through script, storyboard, approved assets, narration, captions, render and delivery; first use synthetic/free assets, then optional paid providers only after budget approval | Playable MP4, editable project, script/storyboard, SRT/VTT, cover, asset/license manifest, run evidence, hashes, ffprobe report, cost/time/retry metrics and independent human QA |
| 7 | VS-7A — Revision loop | Store artifact revisions and timestamp/scene-bound notes; translate natural-language feedback into bounded changes; preserve prior revisions; rerender affected scenes where safe or the full composition otherwise | Fixture-driven revision tests; accepted notes verified against exact output revision; rollback to prior artifact; no destructive overwrite |
| 8 | VS-7B — Golden-task evaluation and release readiness | Build a small benchmark set across explainer, product, educational and storytelling tasks; score factuality, hook/script quality, visual consistency, pacing, audio, caption readability, rights, render reliability and editability | Repeated evaluation with documented rubric and failure thresholds; independent reviewer signs off; release checklist complete before calling the studio customer-ready |

### Parallel work and dependencies

- VS-3A/3B are the critical path for visual production. Do not start a second renderer or introduce a mandatory 3D framework; extend the existing renderer boundary and choose optional libraries only after a measured pilot.
- VS-4 can progress in parallel with VS-3 using fake/offline adapters. Real catalogue access is optional and must remain disabled until a source passes rights, privacy and security review.
- VS-5A can progress in parallel with VS-3/4 through deterministic fake providers. Real provider calls are opt-in, budget-capped and approval-gated.
- VS-5B depends on the voice/transcription contracts and renderer support for audio/captions.
- VS-6 depends on usable VS-3, VS-4 and VS-5 capabilities plus a single pipeline/orchestration decision. Reuse existing X5/OpenMontage evaluation; do not build a parallel orchestrator.
- VS-7 depends on a real pilot artifact and stable revision identifiers.

### Product and safety gates

1. **Conversation:** English is the default agent interaction language. Users provide a topic and preferences; the agent infers reasonable defaults and asks only for blockers.
2. **Approval:** require human approval for concept/script, rights-sensitive assets, paid generation or external transfer, final render, and any publication. Publication is not part of the automatic render workflow.
3. **Rights and consent:** stop on unknown asset rights, missing attribution where required, missing voice/likeness consent, or incompatible provider terms.
4. **Security:** process untrusted media in non-root, resource-limited, network-restricted workers; confine paths; avoid shell interpolation; enforce timeout, cancellation and cleanup.
5. **Honest degradation:** if a requested visual/audio capability is unavailable, explain the limitation and request approval for a simpler treatment. Never silently substitute.
6. **Localization:** English is the first quality target. Persian/RTL is not considered supported until glyph shaping, ZWNJ, punctuation, mixed-script line breaks, safe areas and native-speaker voice/caption quality pass rendered-output review.
7. **Delivery:** final delivery is revision-bound and includes the MP4, editable source, script/storyboard, subtitle sidecars, cover, asset/license manifest and machine/human QA evidence. Missing deliverables must be disclosed.
8. **Cost control:** estimate before paid generation, enforce an approved budget ceiling, record actual usage/cost/retries, and stop on quota or budget exhaustion.

### Definition of customer-ready

The studio may be described as customer-ready only after a real 30–60s pilot passes technical media validation, full visual/audio/caption review, rights and consent review, independent QA, reproducibility checks, revision handling, and cost/time reporting. A passing schema, UI test, synthetic title-card smoke, or successful provider API response alone is insufficient.

### Rollback and failure handling

- Keep each adapter independently disableable and provider-neutral.
- Preserve source media, project files, previous artifact revisions and run evidence.
- Write outputs to a new revision-specific path; never overwrite the last approved artifact.
- On timeout, cancellation, provider failure, invalid media or rights failure, stop safely, clean only temporary partial outputs, and report the exact failed stage.
- Revert studio-only code through a reviewed commit; do not delete consuming-project media or shared media-production capabilities.
- Do not merge or publish without explicit human authorization.

Existing X1–X6 status remains unchanged. Video Studio milestones do not imply that HyperFrames, VoiceStudio, or OpenMontage adapters are installed or connected.
