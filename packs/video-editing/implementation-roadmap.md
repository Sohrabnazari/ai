# Video editing implementation roadmap

**Scope:** the Video Editing pack and its reusable runtime. This roadmap is distinct from the broader Media Production X3–X6 integrations. It records actual capability boundaries and does not imply that external providers are installed.

## Delivery status

| Phase | Deliverable | Status | Evidence / remaining work |
|---|---|---|---|
| 1. Capability and source inspection | Runtime preflight, media metadata, source hashes and safe workspace boundaries | Implemented baseline | Video Workbench probe command; CI synthetic fixture |
| 2. Visual/audio observation | Timestamped frame samples, contact sheet, scene-change hints and audio extraction | Implemented baseline | Sample/scenes/extract-audio commands; agent still performs semantic interpretation |
| 3. Content classification | Content taxonomy, evidence/confidence contract, category routing | Implemented as agent skill/config | Classifier skill and taxonomy; real video classification still model/runtime dependent |
| 4. Editing grammar/profile | Reference-derived profile and category/style/delivery separation | Implemented specification/config | Edit profile schema, request schema and examples |
| 5. Target footage mapping | Shot inventory and reference-role mapping to source ranges | Agent workflow implemented | Human/agent review needed for semantic matches; no automatic semantic retrieval index |
| 6. EDL/timeline generation | Versioned machine-readable edit decision list | Implemented contract | EDL schema and deterministic renderer subset; timeline authoring is agent-produced |
| 7. Edit execution | Actual local render from EDL | Implemented baseline | FFmpeg executor: trims, hard cuts, normalized crop, static zoom, bounded shake/flash, basic colour/blur/vignette, scale/pad, FPS, constant speed, audio preservation/silence fill |
| 8. Compare and refine | Technical output probe, hashes, expected duration and review loop | Partially implemented | Automated technical verification exists; semantic/style similarity and visual QA remain human/vision-agent review |
| 9. Learn and distribute | Reviewed profile improvements and reusable skill updates | Workflow implemented | Project-local learning and reviewed PR governance; no automatic training or unreviewed global memory updates |

## Content taxonomy

Classification is deliberately multi-axis:

1. **Content:** anime/animation, gameplay/esports, talking head, interview, podcast/panel, vlog, documentary, cinematic narrative, music/performance, sports/action, tutorial/screencast, education/explainer, reaction/commentary, travel/adventure, event recap, product/commercial, meme/social, news, review/unboxing, dance, fashion/beauty, cooking/food, automotive, nature/wildlife, archive/history and motion graphics.
2. **Editing style:** anime AMV/velocity, emotional anime, dialogue scene, gameplay highlights/funny/tutorial, esports hype, clean or fast talking head, documentary interview, podcast multicam, vlog storytelling, cinematic trailer, observational documentary, music performance, sports replay, clean tutorial, product ad, meme-fast, minimal-natural and motion-design explainer.
3. **Delivery:** platform, aspect ratio, duration, resolution, FPS, languages and captions.

Content category does not dictate editing style. The user's intent or a reference video chooses style; delivery constraints choose output format.

## Current execution contract

- Node.js 22+ and FFmpeg/ffprobe are external prerequisites; the pack does not silently install binaries.
- Run in a non-root, isolated workspace. No network egress for untrusted media processing.
- Original media is immutable. Outputs are new files and never overwrite existing files.
- All paths are workspace-relative; shell execution and caller-supplied FFmpeg flags are not allowed.
- Unsupported EDL operations fail closed. Use a supported NLE/renderer for complex timelines.
- No publish/upload action is part of the CLI.

## Remaining integration phases

These are intentionally not marked complete by the FFmpeg baseline:

- **NLE adapter:** choose and test one supported editor/timeline integration (Resolve, Premiere, Final Cut or a provider-backed editor); preserve editable project files.
- **Advanced effects:** animated keyframes, motion tracking, crossfades/complex transitions, overlays, captions, LUT pipelines and compositing. Basic bounded flash/shake/zoom/colour/blur/vignette are implemented in the baseline.
- **AI semantic services:** optional transcription, diarization, beat detection, object/action detection and semantic footage search. Each provider requires license, privacy, cost and language evaluation.
- **Independent visual comparison:** compare reference and output with timestamped evidence, not a single opaque similarity score.
- **Golden-task pilot:** rights-cleared anime/animation, gameplay, talking-head, interview, tutorial and cinematic fixtures; category/style-specific expected decisions and human ratings.
- **Cross-provider evaluation:** verify Claude, Codex, Gemini, Cursor and Grok can consume the same generated evidence and EDL contract, with explicit differences in video/image input capabilities.

## Acceptance criteria for declaring the system production-ready

1. Category classification reports evidence, confidence and uncertainty.
2. Reference profile separates observed facts, estimates and conditional rules.
3. Target mapping links each EDL segment to source hash and reference role.
4. EDL validates and renderer rejects traversal, overwrite, unsupported filters and invalid ranges.
5. Render passes metadata, duration, audio and visual continuity checks.
6. Independent reviewer checks style transfer and category-specific quality.
7. Project-specific assets/config remain outside the generic repository.
8. User approves the final render before publishing.
