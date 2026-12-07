# Video Editing pack

Guidelines for inspecting source footage, planning cinematic edits, and taking a video from rough cut to delivery. Tool-agnostic across DaVinci Resolve, Premiere, Final Cut, CapCut, supported timeline APIs, and FFmpeg.

Pairs with `media-production` (semantic analysis, rendering and provider contracts) and `media-shorts` (vertical platform specs).

## Documents

- `video-observation-and-editing.md` — visual inspection modes, timestamped frame evidence, shot inventory, cinematic language, continuity, pacing, transitions, sound, colour, edit decisions, and verification.
- `timeline-workflow.md` — ingest, assembly, fine cut, audio, graphics, and versioning.
- `captions-subtitles-qa.md` — caption accuracy, synchronization, readability, and RTL review.
- `colour-checklist.md` — colour management, correction, matching, and delivery checks.
- `delivery-checklist.md` — final packaging and delivery verification.

## Install

```bash
python3 installer/manage.py plan /path/to/project video-editing
python3 installer/manage.py install /path/to/project video-editing --apply
npx skills add Sohrabnazari/ai --skill video-editing-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill video-understanding-editing -y -a claude-code
```

The pack supports Claude, Codex, Cursor, Gemini, and Grok through provider-neutral instructions. Each agent must detect its actual video-input and editing-tool capabilities; the skill does not grant video vision or install an editor.

## Safety and editing invariants

- Work on copies of source media; keep project and media backed up.
- Verify licenses and consent for footage, music, fonts, voices, and generated assets.
- Treat untrusted media as hostile input; isolate processing and validate paths.
- Never claim full-video inspection from sampled frames or claim an edit was executed when only an EDL was produced.
- Preserve source media, version locked cuts, and obtain approval before upload or publishing.
