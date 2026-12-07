# Video Editing pack

Provider-neutral workflows for inspecting footage, classifying its content, choosing an editing style, learning a reference edit, generating a deterministic edit list, executing supported local edits, and verifying delivery. Supports Claude, Codex, Cursor, Gemini and Grok through shared skill contracts; actual video/image input capabilities vary by runtime.

Pairs with the Media Production pack for semantic audio/action alignment and optional production providers, and Media Shorts for platform-specific short-form constraints.

## Three-axis classification

Do not collapse footage category, editing style and delivery format into one label.

- **Content category:** anime/animation, gameplay/esports, talking head, interview/conversation, podcast/panel, vlog, documentary, cinematic narrative, music/performance, sports/action, tutorial/screencast, education/explainer, reaction/commentary, travel/adventure, events, product/commercial, meme/social, news, review/unboxing, dance, fashion/beauty, cooking/food, automotive, nature/wildlife, archive/history and motion graphics.
- **Editing style:** anime AMV/velocity, emotional anime, dialogue scene, gameplay highlights/funny/tutorial, esports hype, clean or fast talking head, documentary interview, podcast multicam, vlog storytelling, cinematic trailer, observational documentary, music performance, sports replay, clean tutorial, product ad, meme-fast, minimal-natural and motion-design explainer.
- **Delivery format:** YouTube long-form, Shorts, Reels, Instagram feed, cinematic landscape, training/presentation or internal review; actual output dimensions/FPS/duration are explicit configuration.

Read `video-editing-taxonomy.json` and `video-editing-category-playbooks.md`. The classifier must select a primary category, optional secondary categories, style profile(s), delivery format, confidence and timestamped evidence. Anime does not automatically mean AMV; gameplay does not automatically mean highlight montage; a person speaking to camera does not automatically mean fast social captions.

## Skills

- `video-understanding-editing` — capability preflight, visual sampling, shot inventory, edit planning and verification.
- `video-edit-classifier` — classifies footage into the three axes and routes to category playbooks.
- `video-edit-replication` — learns a reference video's editing grammar and maps it onto different footage.
- `video-editing-workflow` — coordinates the complete workflow.

## Pack documents and configuration

- `video-observation-and-editing.md` — visual inspection and cinematic editing guidelines.
- `video-editing-category-playbooks.md` — category-specific guidance and style routing.
- `video-editing-taxonomy.json` — canonical content/style/delivery catalog.
- `video-edit-request.schema.json` and `video-edit-request.example.json` — project brief schema and starter example.
- `video-edit-profile.schema.json` and `video-edit-profile.example.json` — reference-derived style profile.
- `video-edit-list.schema.json` and `video-edit-list.example.json` — deterministic edit decision list contract and example.
- `video-edit-replication-workflow.md` — reference reverse-engineering workflow.
- `implementation-roadmap.md` — implementation status and remaining integration phases.
- `runtime/README.md` — Video Workbench commands and support boundary.
- `timeline-workflow.md`, `captions-subtitles-qa.md`, `colour-checklist.md`, `delivery-checklist.md` — editorial and delivery QA.

## Install

```bash
python3 installer/manage.py plan /path/to/project video-editing
python3 installer/manage.py install /path/to/project video-editing --apply
npx skills add Sohrabnazari/ai --skill video-understanding-editing -y -a claude-code
npx skills add Sohrabnazari/ai --skill video-edit-classifier -y -a claude-code
npx skills add Sohrabnazari/ai --skill video-edit-replication -y -a claude-code
npx skills add Sohrabnazari/ai --skill video-editing-workflow -y -a claude-code
```

The pack does not silently install FFmpeg or Node.js. Video Workbench requires Node.js 22+ and FFmpeg/ffprobe on PATH. See runtime/README.md.

## Recommended project setup

Copy templates only when the project files do not already exist:

```bash
mkdir -p .ai/config
cp .ai/vendor/packs/video-editing/video-edit-request.example.json .ai/config/video-edit-request.json
cp .ai/vendor/packs/video-editing/video-edit-profile.example.json .ai/config/video-edit-profile.json
```

Edit request stores content category, style, delivery and inspection evidence. Edit profile stores the learned reference style. Keep both project-local. Never overwrite an existing profile without review.

## Reference replication workflow

1. Inspect reference and target footage using the detected model/runtime capabilities.
2. Run Video Workbench probe, sample, scene detection and optional audio extraction.
3. Have the vision-capable agent inspect the generated frames/contact sheet and classify the footage with evidence.
4. Extract the reference's shot sequence, pacing, transitions, motion, audio, colour and graphics.
5. Populate and validate the edit request and reference-derived profile.
6. Map reference roles to target source ranges and generate an EDL.
7. Validate and execute supported operations through Video Workbench; use a supported NLE for complex edits.
8. Verify technical output and independently review visual/style fidelity.
9. Record deviations and update project-local profile only after review. Promote generic sanitized lessons through a reviewed PR.

## Safety and execution boundaries

- Preserve original media; output paths must be new and workspace-relative.
- Video Workbench uses fixed FFmpeg argument arrays with shell disabled, validates paths against the workspace, rejects overwrite and traversal, bounds output capture and applies process timeouts.
- Process untrusted media in an isolated non-root worker with no network egress and resource limits.
- The current FFmpeg executor supports trims, hard cuts, normalized crop/reframe, scale/pad, FPS normalization, constant speed, audio preservation/silence fill and MP4 output.
- It does not yet support crossfades, animated keyframes, motion tracking, titles/captions, LUTs, advanced compositing, diarization, transcription, or editable NLE project files. Use a real NLE/renderer for those tasks and report limitations accurately.
- Sampled frames are not full continuous video understanding. Scene detection is heuristic. AI classification and style judgments require a vision-capable model and human review.
- Keep project footage, transcripts, identities, brand assets, licenses and private style profiles out of this generic repository.
- Publishing is separate and always requires explicit approval.
