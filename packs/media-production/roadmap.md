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
| P1 | ffmpeg-skill versus Node.js + FFmpeg Docker profile | Run a bounded, isolated comparison using a pinned release and synthetic media | Contract coverage, path confinement, protocol restrictions, timeout/cancellation, deterministic outputs, ffprobe verification, independent security review and resource/cost comparison | Planned; no installation |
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

No external tool installation, MCP connection, API key, paid generation, or local Brain/AI change is part of this documentation update.
