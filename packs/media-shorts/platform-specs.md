# Platform format and safe-area specs

Values below are working defaults as of 2026-12. Verify against the current official help page and record the check date in the production brief.

## Shared master
- Aspect ratio 9:16, 1080x1920 px, H.264 or HEVC in MP4/MOV, AAC audio, 30 fps (60 fps only if the source is 60 fps), sRGB/Rec.709.
- Keep one master with burned-in-free picture; export captions separately where the platform supports upload of caption files, otherwise burn in.
- Loudness target about -14 LUFS integrated, true peak below -1 dBTP.

## Per platform

| Item | YouTube Shorts | Instagram Reels | TikTok |
| --- | --- | --- | --- |
| Ratio | 9:16 (square allowed) | 9:16 | 9:16 |
| Length | up to 3 min | up to 3 min | up to 10 min; short hooks perform best under 60 s |
| Cover/thumbnail | frame pick or custom upload | cover crops to 4:5 in the profile grid | frame pick or upload |
| Captions | auto-captions plus uploaded SRT | auto-captions, sticker captions | auto-captions, text overlays |
| Title/caption limit | title 100 chars | caption 2,200 chars | caption 4,000 chars (check current) |
| Link policy | link in description or pinned comment | bio link only | bio link, no clickable caption links |

## Safe areas (1080x1920)
Platform UI overlays text, buttons and handles. Keep critical content inside the shared safe box:
- Top margin: 160 px free of text (status bar, search/camera icons).
- Bottom margin: 420 px free of text and faces (caption, handle, audio ticker).
- Right margin: 140 px free (like, comment, share rail).
- Left margin: 60 px.
- Shared safe box: x 60..940, y 160..1500.
- Put on-screen captions around y 1000..1350, above the bottom overlay.

## QA before export
- Preview on a phone in each platform's own draft/preview mode and check nothing is covered.
- Check the first frame is a usable cover without text cut off.
- Check the hook lands inside the first 2 seconds with sound off.
