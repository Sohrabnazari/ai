# Phase 11 — Media Production Pipeline

Six phases, separate from the platform's foundational delivery sequence.

| ID | Phase | Scope | Exit evidence | State |
|---|---|---|---|---|
| M1 | Research and license baseline | Assess tool roles, capabilities, licenses, and risks | Source-linked assessment and explicit boundaries | Complete |
| M2 | Architecture and contracts | Define ownership, lifecycle, schemas, skill, safe pack | Pack/skill validators and valid fixtures | Complete |
| M3 | HyperFrames renderer adapter | Preflight, version pinning, composition template, deterministic render | 10–15s local render, output hash, ffprobe/frame-count evidence | Planned |
| M4 | VoiceStudio voice adapter | Local preflight/API, model/license inventory, consent, language evaluation | Voice and transcription/dubbing smoke tests; English/Persian listening results | Planned |
| M5 | OpenMontage pipeline adapter | Pipeline selection, tool discovery, checkpoints, resume, approval mapping | Real pipeline execution through normalized lifecycle | Planned |
| M6 | End-to-end pilot and adoption decision | Combine pipeline, renderer, voice, rights, cost, and quality gates | Ahriman cinematic + technical demo, reproducible evidence, go/no-go | Planned |

```mermaid
flowchart TD
 M1[Research + licensing] --> M2[Architecture + contracts]
 M2 --> M3[HyperFrames adapter]
 M2 --> M4[VoiceStudio adapter]
 M3 --> M5[OpenMontage pipeline adapter]
 M4 --> M5
 M5 --> M6[End-to-end pilot + decision]
```

## Progress

- Phase/documentation delivery: **2/6 (33.3%)** by phase count.
- Runtime integration: **0/4 (0%)**; M3–M6 have not been executed.
- No app is installed, no adapter is connected, and no media render is claimed.

```mermaid
xychart-beta
 title "Phase 11 delivery status"
 x-axis ["Complete", "Planned"]
 y-axis "Phases" 0 --> 6
 bar [2, 4]
```

33.3% is a milestone-count indicator, not effort-weighted progress. Update only from evidence-backed phase states.

## M6 acceptance metrics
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
