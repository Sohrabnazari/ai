---
name: video-editing-workflow
description: Classify video content, learn reference styles, plan and execute supported edits, and verify captions, colour and delivery.
---

# Video editing workflow

Read the installed Video Editing pack README, taxonomy, category playbooks, implementation roadmap and runtime README before starting.

1. Run video-understanding-editing capability preflight. State whether inspection is native-video, sampled-frame, audio-assisted or metadata-only.
2. Run video-edit-classifier. Keep content category, editing style and delivery format as separate axes. Record evidence, confidence and secondary categories; never infer the edit style from content alone.
3. Use the Video Workbench for safe metadata probing, timestamped frame sampling, heuristic scene boundaries and optional audio extraction. Its paths are workspace-relative; do not construct shell commands from user input.
4. For a supplied reference video, use video-edit-replication. Extract a reference-derived profile and map target footage to reference narrative roles.
5. Produce a frame-accurate edit list using video-edit-list.schema.json. Validate source ranges, workspace paths, dimensions, FPS, transforms, speed and supported transitions before rendering.
6. Execute the supported EDL subset with runtime/video-workbench.mjs. Use an actual NLE/renderer for crossfades, animated keyframes, motion tracking, titles/captions, advanced audio mixing, colour grading or editable project files.
7. Run technical verification, inspect the full output when playback is available, and report visual/style deviations separately from technical pass/fail.
8. Run captions-subtitles-qa.md, colour-checklist.md and delivery-checklist.md when applicable.
9. Preserve source files, render evidence and version history. Get explicit approval before destructive replacement, paid generation, upload or publishing.

## Routing

- Anime/animation: anime AMV/velocity, emotional character, dialogue scene or cinematic trailer playbook as explicitly requested.
- Gameplay/esports: highlights, funny/meme, tutorial or competitive hype playbook.
- Talking head: clean presenter or fast social style.
- Interview/conversation: documentary interview and meaning-preserving speaker continuity.
- Podcast/panel: multicamera active-speaker and reaction coverage.
- Tutorial/screencast: UI-legibility and step-integrity workflow.
- Other categories: select the matching category playbook and style overlay.
- Delivery platform and aspect ratio are configured independently of the content category.

## Completion states

Report **classified**, **inspected**, **profile created**, **EDL validated**, **render executed**, **technical render verified**, and **human approved** separately. A render process exit code is not visual quality approval. Never claim unsupported effects or continuous video inspection.
