# Delivery checklist

- Resolution, frame rate, codec, bitrate and container match the target spec (see `media-shorts/platform-specs.md` for vertical platforms).
- Audio: stereo AAC 48 kHz, loudness near -14 LUFS (or the delivery spec), true peak below -1 dBTP.
- Watch the full export once end to end; check start, end, transitions, captions, no black or flash frames.
- File name: `project_title_platform_vNN_YYYYMMDD.ext`; checksum recorded.
- Metadata: title, description, language, captions file, licence credits, sponsorship and AI-content disclosures.
- Rights verified for footage, music, fonts, voices and logos.
- Source project and media archived; the exported master is kept.
- Approval recorded before any upload or publish; never publish automatically.
- Export commands use argument arrays, never shell strings built from file names or metadata.
