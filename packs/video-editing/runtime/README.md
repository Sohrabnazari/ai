# Video Workbench runtime

A dependency-free Node.js CLI that orchestrates FFmpeg and ffprobe for safe, deterministic media inspection and a limited edit-list renderer. Requires Node.js 22+ and FFmpeg/ffprobe on PATH. It does not install either dependency.

Run from the target project root after installing the Video Editing pack:

```bash
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs help
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs probe --workspace . --input media/source.mp4 --json-out .ai/media/source-probe.json
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs sample --workspace . --input media/source.mp4 --out-dir .ai/media/source-frames --interval 1 --max-frames 48
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs scenes --workspace . --input media/source.mp4 --threshold 0.35 --json-out .ai/media/source-scenes.json
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs extract-audio --workspace . --input media/source.mp4 --output .ai/media/source-audio.wav
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs render --workspace . --edl .ai/config/video-edit-list.json
node .ai/vendor/packs/video-editing/runtime/video-workbench.mjs verify --workspace . --input output/edited.mp4 --expect-width 1080 --expect-height 1920
```

All input/output paths must be relative to the explicit workspace. Inputs are resolved through real paths and must remain inside that workspace. Outputs must not already exist. The process uses fixed executable names, argument arrays, shell disabled, bounded log capture, timeouts, and cleanup of its own temporary directory.

## Commands

| Command | Result |
|---|---|
| probe | ffprobe metadata, stream summary and source SHA-256 |
| sample | timestamp-indexed JPEG samples and a contact sheet |
| scenes | heuristic FFmpeg scene-change timestamps |
| extract-audio | mono 16 kHz PCM WAV for a separate transcription/audio-analysis step |
| render | execute the supported EDL subset and emit render evidence |
| verify | inspect output metadata and optional expected dimensions/duration |

## Current render support

- Source trims and ordered hard cuts.
- Normalized crop/reframe and static digital zoom.
- Bounded procedural shake and timed white flash.
- Basic brightness, contrast and saturation adjustments; Gaussian blur and vignette.
- Scale and pad to the output canvas.
- Frame-rate normalization.
- Constant playback speed from 0.5x to 2x; approximate ramps can be authored as adjacent segments.
- Preserve source audio or add silence when a clip has no audio.
- H.264 video + AAC audio MP4 output.
- ffprobe verification, source/output hashes and render evidence.

Not supported by this baseline: crossfades, arbitrary animated keyframes, motion-tracked zoom, stabilization, complex compositing, LUT pipelines, denoising, captions/titles, multichannel audio mixing, proxy generation, editable Premiere/Resolve/Final Cut project files, AI scene understanding, speaker diarization or transcription. Use an actual NLE/renderer for those operations. The agent must not represent a planned unsupported effect as executed.

## EDL

See `video-edit-list.schema.json`. The workspace root is passed on the CLI and is authoritative; never trust an EDL to select a wider filesystem root. Sources and output paths are workspace-relative. The current executor supports hard cuts only. Unsupported transitions fail closed.

Example:

```json
{
  "schema_version": "1.0.0",
  "project": {"id": "sample-cut", "workspace": "."},
  "output": {
    "path": "output/short.mp4",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "video_codec": "libx264",
    "audio_codec": "aac"
  },
  "segments": [
    {
      "source": "media/source.mp4",
      "start_seconds": 4.0,
      "end_seconds": 8.5,
      "speed": 1.0,
      "transition": "cut",
      "crop": {"x": 0.2, "y": 0.0, "width": 0.6, "height": 1.0}
    }
  ]
}
```

## Verification boundary

The integration suite generates synthetic media and verifies probe, sampling, scene detection, audio extraction, EDL rendering, output metadata, path traversal rejection and no-overwrite behavior in a non-root container with no network. A passing synthetic test is not a quality review of user footage. A human or video-capable review agent must inspect the full rendered output where possible.
