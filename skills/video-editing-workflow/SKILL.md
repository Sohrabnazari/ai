---
name: video-editing-workflow
description: Guide a video edit from ingest to delivery with a timeline workflow and checklists for captions and subtitles QA, colour and final delivery, tool-agnostic across NLEs and FFmpeg. Use when editing a video from raw footage to a delivered file, or when checking captions, subtitles, colour or a final export.
---

# Video editing workflow

Read the installed `video-editing` pack files before starting.

1. Follow `timeline-workflow.md`: ingest copies, set project to the delivery spec, assemble, cut, mix audio, add graphics.
2. Run `captions-subtitles-qa.md` on every captioned deliverable.
3. Run `colour-checklist.md` with scopes, not by eye alone.
4. Run `delivery-checklist.md` and watch the full export once.
5. For vertical platform specs use the `media-shorts` pack; for rendering pipelines use `media-production`.

Work on copies, version every locked cut, verify licenses for all assets, treat untrusted media as hostile input and never build shell commands from file names or metadata. Get explicit approval before upload or publishing.
