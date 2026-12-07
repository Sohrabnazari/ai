# Video Editing pack

Guidelines for inspecting source footage, analyzing reference edits, creating reusable edit profiles, planning cinematic edits, and taking a video from rough cut to delivery. Tool-agnostic across DaVinci Resolve, Premiere, Final Cut, CapCut, supported timeline APIs, and FFmpeg.

Pairs with `media-production` (semantic analysis, rendering and provider contracts) and `media-shorts` (vertical platform specs).

## Documents

- `video-observation-and-editing.md` — visual inspection modes, timestamped frame evidence, shot inventory, cinematic language, continuity, pacing, transitions, sound, colour, edit decisions, and verification.
- `video-edit-replication-workflow.md` — reverse-engineer a reference video's editing grammar, compile a profile, map target footage, execute an EDL and compare the result.
- `video-edit-profile.schema.json` — schema for portable, evidence-backed reference edit profiles.
- `video-edit-profile.example.json` — starter project configuration template.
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
npx skills add Sohrabnazari/ai --skill video-edit-replication -y -a claude-code
```

The pack supports Claude, Codex, Cursor, Gemini, and Grok through provider-neutral instructions. Each agent must detect its actual video-input and editing-tool capabilities; skills do not grant video vision or install an editor.

## Reference replication workflow

1. Supply a reference video and target footage.
2. Run `video-understanding-editing` to inspect both with honest capability reporting.
3. Run `video-edit-replication` to create a timestamped reference breakdown and edit profile.
4. Copy `video-edit-profile.example.json` from `.ai/vendor/packs/video-editing/` to the project-local `.ai/config/video-edit-profile.json` if that file does not exist. Never overwrite an existing profile without review.
5. Populate and validate the profile against `video-edit-profile.schema.json`.
6. Map target footage to reference shot roles and produce an EDL/timeline manifest.
7. Execute through a supported NLE/timeline adapter or supported FFmpeg operations.
8. Compare the render against the profile and report deviations before approval.

The profile describes editing decisions, not a guarantee of pixel-identical recreation. It distinguishes observed, estimated, conditional, and unknown settings.

## Safety and editing invariants

- Work on copies of source media; keep project and media backed up.
- Verify licenses and consent for footage, music, fonts, voices, and generated assets.
- Treat untrusted media as hostile input; isolate processing and validate paths.
- Never claim full-video inspection from sampled frames or claim an edit was executed when only an EDL was produced.
- Keep project-specific profiles and media inside the project; promote only sanitized reusable guidance to this repository.
- Preserve source media, version locked cuts, and obtain approval before upload or publishing.
