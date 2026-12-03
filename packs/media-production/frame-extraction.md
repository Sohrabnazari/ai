# FFmpeg frame extraction

Status: reusable operator guidance. No FFmpeg adapter or runtime detector is implemented by this document.

## Purpose

Extract original video frames for inspection, annotation, or downstream analysis without intentionally applying visual effects. This workflow is deliberately separate from rendering, enhancement, restoration, upscaling, denoising, sharpening, interpolation, or color grading.

## Preconditions

1. Confirm the source path and the requested start/end timestamps.
2. Create the output directory before invoking FFmpeg.
3. Record `ffmpeg -version` and `ffmpeg -hwaccels` when hardware decoding is requested.
4. Confirm the input stream and dimensions with `ffprobe` when the source is unfamiliar.
5. Keep source media read-only; write extracted frames to a project-owned output directory.

## Minimal CUDA decode example

The following PowerShell command requests CUDA decoding but leaves frames in a software-accessible format for the image encoder. It deliberately omits `-hwaccel_output_format cuda` and an explicit `hwdownload` filter: those are unnecessary for a filter-free extraction and can fail when the requested hardware-frame transfer format is unsupported.

```powershell
New-Item -ItemType Directory -Force -Path "C:\Users\Sohra\OneDrive\Desktop\test" | Out-Null

ffmpeg -hwaccel cuda -ss 00:25:00 -t 00:02:00 -i ".\2155810_1080p.mp4" -vsync 0 "C:\Users\Sohra\OneDrive\Desktop\test\frame_%04d.png"
```

For a two-minute interval, use `-t 00:02:00` (duration) rather than relying on an end-position interpretation. Put `-ss` before `-i` for fast input seeking. If frame-accurate seeking at the boundary is more important than seek speed, place `-ss` after `-i` and verify the first output timestamp.

No `-vf` or `-filter:v` is present. Do not add `scale`, `unsharp`, `tblend`, `lut`, `eq`, denoise, interpolation, or other processing filters unless the user explicitly requests them. PNG is lossless for the decoded frame samples; it does not restore detail already absent from the source.

## CPU fallback

If CUDA decoding is unavailable or fails on the host, remove the hardware-acceleration option. Do not keep a broken CUDA path merely to label the workflow GPU-accelerated.

```powershell
ffmpeg -ss 00:25:00 -t 00:02:00 -i ".\2155810_1080p.mp4" -vsync 0 "C:\Users\Sohra\OneDrive\Desktop\test\frame_%04d.png"
```

## Hardware-frame transfer rule

Do not assume that `hwdownload,format=rgb24` or `hwdownload,format=yuv420p` is universally valid. The software pixel formats accepted by `hwdownload` depend on the hardware frames context, decoder, driver, and FFmpeg build. If a later workflow genuinely needs a CPU filter graph, inspect the supported transfer formats for that exact host and choose a supported format before adding conversion filters. Keep that processing workflow separate from the simple extraction command above.

## PowerShell and output notes

- PowerShell does not use backslash as a line-continuation character. Use one line or PowerShell's backtick; avoid trailing spaces after a backtick.
- Ensure the output directory exists before extraction.
- Use a unique output directory or filename pattern to avoid overwriting prior frames.
- Omit `-q:v` for PNG output; it is not a meaningful PNG quality control.
- Add an explicit frame-rate selection only when the user asks for sampled frames. Otherwise, preserve the source frame cadence with `-vsync 0` (or the supported equivalent `-fps_mode passthrough` on the installed FFmpeg version).

## Verification and evidence

1. Confirm FFmpeg exits successfully and that the output directory contains frames.
2. Probe representative outputs and compare their dimensions with the source video.
3. Check the first and last frame against the requested interval; seeking behavior can differ by codec and keyframe placement.
4. Record the exact command, FFmpeg version, source identity/hash, requested interval, output count, image format, and any warnings.
5. Do not claim that extraction was GPU-accelerated unless the FFmpeg log confirms the CUDA decoder was selected.
6. Do not claim enhancement, upscaling, or restoration. This workflow intentionally performs none.

## Agent implementation contract

- Ask only for missing source path, time interval, output format, or destination when required.
- Inspect the installed FFmpeg version and available acceleration before choosing flags.
- Prefer the minimal no-filter command; add a filter graph only for an explicit requirement.
- Do not modify or delete source media.
- Do not silently change frame rate, resolution, codec, color treatment, or timestamps.
- Treat CUDA as an optimization, not a correctness dependency; use the CPU fallback when necessary.
- Record command and verification evidence. A generated file is not verified merely because the process was started.
