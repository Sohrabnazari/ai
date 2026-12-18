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

The conversational, editable short-form studio workflow is specified in [video-studio-workflow.md](video-studio-workflow.md). It composes the existing media-production, media-shorts, video-editing, and creative-motion-design capabilities. It does not create another orchestrator, visual library, or renderer.

| ID | Work | Acceptance evidence | State |
|---|---|---|---|
| VS-UI | Local browser configuration interface | Offline UI structure and JavaScript syntax tests, profile schema validation, import/export action presence, manual responsive/accessibility review | Implemented in PR #379 branch; CI/review pending |
| VS-1 | Agent workflow, profile schema/template, action tag | Pack/skill/action-tag validators and valid fixture | Implemented as contracts; CI evidence recorded on PR #379 |
| VS-2 | Storyboard schema/template and scene contract | Positive/negative fixture tests; stable timing and asset references | Implemented as contracts; CI evidence recorded on PR #379 |
| VS-3 | Renderer scene starter for vertical output | 10–15s reproducible render, editable source, frame/hash/ffprobe evidence | In progress: offline title-card renderer and synthetic CI smoke; full scene renderer/pilot remains open |
| VS-4 | Rights-aware asset catalogue adapter | License/consent provenance tests and safe search smoke | In progress: offline local manifest validator implemented; external search adapter remains planned |
| VS-5 | Voice and caption integration | Provider preflight, consent gate, language listening results, subtitle sync evidence | In progress: offline SRT/VTT compiler and timing checks implemented; TTS/transcription provider integration remains planned |
| VS-6 | End-to-end studio pilot | Full 30–60s vertical reel, independent review, reproducibility, cost/time and failure evidence | Planned; depends on X5 |
| VS-7 | Revision workflow and golden-task evaluation | Timestamped revision fixture, accepted-note verification, cross-provider evaluation | Planned |

VS-UI adds an offline browser interface for profile configuration and agent-brief export; it does not run generation or rendering. VS-1/VS-2 are implemented as contracts and documentation. VS-3 now includes a limited offline title-card renderer and synthetic CI smoke; the full scene renderer and supervised pilot remain open. VS-4 includes an offline local rights/consent/path/hash validator; external catalogue search remains planned. VS-5 includes an offline SRT/VTT compiler; TTS/transcription provider integration and native-speaker quality evidence remain planned. VS-6 end-to-end production and VS-7 revision/evaluation workflow remain planned. Existing X1-X6 status is unchanged.
