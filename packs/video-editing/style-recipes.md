# Edit style recipes

Five reusable short-form edit styles, each with a spec, an FFmpeg-first recipe and what the user must supply. Derived from reference clips by stills, metadata and cut detection only; audio was not analysed, so beat and music notes are assumptions to confirm per project.

## Preflight (every style)

- Check the toolchain before promising a style: `ffmpeg -hide_banner -buildconf` must list `libass`, `libfreetype`, `libfribidi` and `libharfbuzz` (RTL text), and `ffmpeg -filters` must list the filters the recipe uses.
- Record source facts with `ffprobe -show_entries format=duration:stream=codec_type,width,height,r_frame_rate`.
- Find cuts in a reference with `select='gt(scene,0.25)',showinfo`. Dark footage under-reports cuts; confirm from stills.
- Make a contact sheet to review a reference cheaply: `fps=1,scale=-2:360,tile=5x3` (1 frame per 5 s for clips over 30 s).
- Render a preview first (`-t 2` or `-frames:v 1`), then the full export. Final export: H.264, `-pix_fmt yuv420p`, 30 fps, `-movflags +faststart`, audio `loudnorm=I=-14:TP=-1`.
- Drive cuts from a JSON edit decision list (clip, in, out, text) so the agent edits data, not filter strings.
- Use footage, music and fonts the user owns or has licensed. Never commit source media or renders to the template repository.

## 1. VHS archival montage with synced captions

Spec: square 1:1, archival or home-video footage, cuts every 2 to 4 s, retro tape look (colour fringing, noise, faded colour, soft image), on-screen display text such as `PLAY ▶`, a small channel watermark, large letter-spaced uppercase monospace captions in the lower third that change phrase by phrase with the speech, and a glitch or overexposure transition between sections.

Recipe:
1. Trim and concat from the edit list; `crop=ih:ih` for 1:1.
2. Captions: transcribe (Whisper or faster-whisper, optional install) or take a user SRT; convert to ASS with a monospace OSD-style font, uppercase, `Spacing` 4 to 6, outline 2; burn with `subtitles=`.
3. Look chain: `rgbashift=rh=-3:bh=3,noise=alls=12:allf=t,eq=saturation=0.8:gamma=1.05,gblur=sigma=0.6`, plus a scanline overlay PNG or a faded-film LUT via `lut3d`.
4. OSD and watermark: `drawtext` with `enable='between(t,a,b)'`.
5. Glitch: a short segment with animated `rgbashift` amount and an `eq=brightness` spike, or `xfade=transition=pixelize`.
6. Optional beat sync: decode audio to PCM and detect onsets with numpy (spectral flux); snap cuts to onsets.

User supplies: footage, audio, OSD font, caption text or approval to run transcription.

## 2. Quote card with slow push-in (RTL ready)

Spec: vertical 9:16 on black, one shot or still in a band in the upper middle, slow continuous push-in over the whole clip (about 1.0 to 1.6x), a multi-line quote above the image that stays for the full clip, small creator credit at the image corner, no cuts.

Recipe:
1. Still: `zoompan=z='min(zoom+0.0015,1.6)':d=<frames>:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x405`. Video: `scale` then a `crop` whose size shrinks with `t`.
2. Canvas: `pad=720:1280:0:<y>:black`.
3. Quote: render through ASS, not `drawtext`, so libass shapes Arabic-script text and fribidi orders RTL lines. Right-align for RTL, set line breaks by hand. Credit via `drawtext`.
4. Test one frame first; mixed RTL text with Latin words or digits can reorder.

User supplies: media, quote text, credit, a font that covers the script (for Persian, for example Vazirmatn). Do not assume a Persian-capable font is installed.

## 3. POV meme with letterboxed clips

Spec: vertical 9:16 on black, white sans-serif caption at the top (`POV: ...`), small watermark on the footage, footage in a band slightly above centre, hard cuts between two or more scenes every 3 to 4 s, dark cinematic grade, music bed.

Recipe:
1. Trim and concat from the edit list, hard cuts only.
2. `scale=720:-2,pad=720:1280:0:<y>:black`.
3. Caption with `drawtext` (or ASS when it wraps); watermark with `overlay`.
4. Audio: one bed, `afade` in and out, `loudnorm`.

User supplies: clips and timings (or approval to pick from scene detection), caption, watermark, music.

## 4. Animated technical explainer (generated, not edited)

Spec: vertical 9:16 motion graphics on a dark UI. A title, two or more stacks of colour-coded cards (for example sender and receiver protocol layers), a token that moves through the stacks step by step, a glow on the active card, an info panel (address, size bars), and a one-line caption per step.

Recipe:
1. Build one HTML/CSS/JS page; each step is a keyframe object (active card, token label, panel values, caption).
2. Make time deterministic: expose `window.seek(frame)` or read `?t=`; no wall-clock animation.
3. Render frames with Playwright at the delivery size, then `ffmpeg -framerate 30 -i %05d.png -c:v libx264 -pix_fmt yuv420p`.
4. Optional SFX and music with `amix`.
5. Remotion is an alternative when a React timeline is wanted; it adds an npm install.

User supplies: the content per step (or approval for the agent to draft it), colours, font. Fact-check technical content before publishing.

## 5. Fixed cut-out subject over flashing backgrounds

Spec: 4:5 frame with a caption band on black at the top. One subject stays fixed in the centre while the background behind it changes to a different shot every 3 to 6 frames, with short holds that likely mark musical phrases, ending in a fade to black.

Recipe:
1. Foreground matte, cheapest first: `chromakey` when the subject was shot on green; otherwise a segmentation model (rembg or MediaPipe selfie segmentation, optional install plus a model download, CPU is fine at 480p). Output PNG with alpha or `qtrle` mov.
2. Background edit list: many short slots, placed on audio onsets, held during the gaps.
3. Composite: background `scale`/`crop`, `overlay` the matte, `pad` the caption band, `drawtext` caption, `fade=t=out` over the last second.

User supplies: foreground clip, background clips, music, caption, approval to install a segmentation package. This is the most expensive style; skip it on a tight budget.

## Cost order

Cheapest to most expensive: 3, 2, 4 (design iteration), 1 (transcription), 5 (segmentation). All recipes are plain FFmpeg plus scripts and run the same locally or in a cloud session.
