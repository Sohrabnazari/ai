#!/usr/bin/env node
import { createHash } from "node:crypto";
import { createReadStream } from "node:fs";
import { access, mkdir, mkdtemp, readdir, realpath, rm, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import { spawn } from "node:child_process";

const MAX_OUTPUT = 256 * 1024;
const MAX_SEGMENTS = 100;

function parseArgs(argv) {
  const result = { _: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const item = argv[i];
    if (!item.startsWith("--")) { result._.push(item); continue; }
    const key = item.slice(2);
    const value = argv[i + 1];
    if (key === "help") { result.help = true; continue; }
    if (value === undefined || value.startsWith("--")) throw new Error("Missing value for --" + key);
    result[key] = value;
    i += 1;
  }
  return result;
}

function required(args, key) {
  if (typeof args[key] !== "string" || args[key].length === 0) throw new Error("Required argument: --" + key);
  return args[key];
}

function numberArg(args, key, fallback, min, max) {
  const value = args[key] === undefined ? fallback : Number(args[key]);
  if (!Number.isFinite(value) || value < min || value > max) throw new Error("Invalid --" + key + "; expected " + min + " to " + max);
  return value;
}

function run(binary, args, timeoutMs = 120000) {
  return new Promise((resolve, reject) => {
    const child = spawn(binary, args, { shell: false, stdio: ["ignore", "pipe", "pipe"], windowsHide: true });
    let stdout = "";
    let stderr = "";
    let timedOut = false;
    let killTimer;
    const append = (current, chunk) => current.length >= MAX_OUTPUT ? current : current + chunk.toString("utf8").slice(0, MAX_OUTPUT - current.length);
    const timer = setTimeout(() => {
      timedOut = true;
      child.kill("SIGTERM");
      killTimer = setTimeout(() => child.kill("SIGKILL"), 1500);
    }, timeoutMs);
    child.stdout.on("data", (chunk) => { stdout = append(stdout, chunk); });
    child.stderr.on("data", (chunk) => { stderr = append(stderr, chunk); });
    child.once("error", (error) => {
      clearTimeout(timer);
      clearTimeout(killTimer);
      reject(error);
    });
    child.once("close", (code, signal) => {
      clearTimeout(timer);
      clearTimeout(killTimer);
      if (timedOut) return reject(new Error(binary + " timed out after " + timeoutMs + "ms"));
      if (code !== 0) return reject(new Error(binary + " exited " + code + ": " + stderr.slice(-4000)));
      resolve({ code, signal, stdout, stderr });
    });
  });
}

async function ensureWorkspace(value) {
  const root = await realpath(path.resolve(value));
  const info = await stat(root);
  if (!info.isDirectory()) throw new Error("Workspace must be a directory");
  return root;
}

function isInside(root, target) {
  const relative = path.relative(root, target);
  return relative === "" || (!relative.startsWith(".." + path.sep) && relative !== ".." && !path.isAbsolute(relative));
}

async function resolveInput(root, relativePath) {
  if (path.isAbsolute(relativePath)) throw new Error("Input paths must be relative to --workspace");
  const candidate = path.resolve(root, relativePath);
  const resolved = await realpath(candidate);
  if (!isInside(root, resolved)) throw new Error("Input path escapes workspace");
  const info = await stat(resolved);
  if (!info.isFile()) throw new Error("Input must be a regular file");
  return resolved;
}

async function resolveOutput(root, relativePath) {
  if (path.isAbsolute(relativePath)) throw new Error("Output paths must be relative to --workspace");
  const candidate = path.resolve(root, relativePath);
  if (!isInside(root, candidate)) throw new Error("Output path escapes workspace");
  let existingParent = path.dirname(candidate);
  while (true) {
    try {
      const resolvedParent = await realpath(existingParent);
      if (!isInside(root, resolvedParent)) throw new Error("Output parent escapes workspace through a symlink");
      break;
    } catch (error) {
      if (error.code !== "ENOENT") throw error;
      const nextParent = path.dirname(existingParent);
      if (nextParent === existingParent) throw error;
      existingParent = nextParent;
    }
  }
  await mkdir(path.dirname(candidate), { recursive: true });
  const parent = await realpath(path.dirname(candidate));
  if (!isInside(root, parent)) throw new Error("Output parent escapes workspace through a symlink");
  const resolved = path.join(parent, path.basename(candidate));
  try {
    await access(resolved);
    throw new Error("Output already exists; choose a new path");
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
  return resolved;
}

async function probeFile(file) {
  const result = await run("ffprobe", ["-v", "error", "-protocol_whitelist", "file", "-show_streams", "-show_format", "-of", "json", file], 30000);
  const data = JSON.parse(result.stdout);
  const video = (data.streams || []).find((stream) => stream.codec_type === "video");
  const audio = (data.streams || []).filter((stream) => stream.codec_type === "audio");
  if (!video) throw new Error("No video stream found");
  return {
    format: data.format || {},
    video: {
      codec: video.codec_name,
      width: video.width,
      height: video.height,
      pixel_format: video.pix_fmt,
      frame_rate: video.avg_frame_rate || video.r_frame_rate,
      time_base: video.time_base,
      duration_seconds: Number(video.duration || data.format?.duration || 0)
    },
    audio: audio.map((stream) => ({
      codec: stream.codec_name,
      sample_rate: Number(stream.sample_rate || 0),
      channels: stream.channels,
      channel_layout: stream.channel_layout
    }))
  };
}

async function hashFile(file) {
  return new Promise((resolve, reject) => {
    const hash = createHash("sha256");
    const stream = createReadStream(file);
    stream.on("data", (chunk) => hash.update(chunk));
    stream.on("error", reject);
    stream.on("end", () => resolve(hash.digest("hex")));
  });
}

async function writeJson(file, value) {
  await writeFile(file, JSON.stringify(value, null, 2) + "\n", { flag: "wx" });
}

async function commandProbe(args) {
  const root = await ensureWorkspace(required(args, "workspace"));
  const input = await resolveInput(root, required(args, "input"));
  const metadata = await probeFile(input);
  const report = { status: "probed", input: path.relative(root, input), sha256: await hashFile(input), metadata };
  if (args["json-out"]) await writeJson(await resolveOutput(root, args["json-out"]), report);
  console.log(JSON.stringify(report, null, 2));
}

async function commandSample(args) {
  const root = await ensureWorkspace(required(args, "workspace"));
  const input = await resolveInput(root, required(args, "input"));
  const outDirRelative = required(args, "out-dir");
  if (path.isAbsolute(outDirRelative)) throw new Error("--out-dir must be relative to --workspace");
  const outDir = path.resolve(root, outDirRelative);
  if (!isInside(root, outDir)) throw new Error("Output directory escapes workspace");
  await mkdir(outDir, { recursive: true });
  const safeDir = await realpath(outDir);
  if (!isInside(root, safeDir)) throw new Error("Output directory escapes workspace through a symlink");
  const interval = numberArg(args, "interval", 1, 0.25, 120);
  const maxFrames = numberArg(args, "max-frames", 48, 1, 200);
  const width = numberArg(args, "width", 640, 160, 1920);
  const pattern = path.join(safeDir, "frame_%04d.jpg");
  await run("ffmpeg", [
    "-hide_banner", "-nostdin", "-y", "-protocol_whitelist", "file",
    "-i", input, "-vf", "fps=1/" + interval + ",scale=" + width + ":-2",
    "-frames:v", String(maxFrames), "-q:v", "3", pattern
  ], 180000);
  const names = (await readdir(safeDir)).filter((name) => /^frame_\d{4}\.jpg$/.test(name)).sort();
  if (names.length === 0) throw new Error("Frame extraction produced no images");
  const frames = names.map((name, index) => ({ file: name, timestamp_seconds: Number((index * interval).toFixed(3)) }));
  const rows = Math.ceil(names.length / 4);
  const contactSheet = path.join(safeDir, "contact-sheet.png");
  await run("ffmpeg", [
    "-hide_banner", "-nostdin", "-y", "-framerate", "1", "-start_number", "1", "-i", path.join(safeDir, "frame_%04d.jpg"),
    "-vf", "tile=4x" + rows + ":nb_frames=" + names.length + ":padding=8:margin=8:color=black",
    "-frames:v", "1", contactSheet
  ], 60000);
  const report = {
    status: "sampled",
    input: path.relative(root, input),
    source_sha256: await hashFile(input),
    interval_seconds: interval,
    extracted_frames: frames.length,
    coverage_seconds: frames[frames.length - 1].timestamp_seconds,
    frames,
    contact_sheet: path.relative(root, contactSheet),
    note: "Timestamp values are sampling targets, not proof of continuous visual inspection."
  };
  await writeJson(path.join(safeDir, "frame-index.json"), report);
  console.log(JSON.stringify(report, null, 2));
}

async function commandScenes(args) {
  const root = await ensureWorkspace(required(args, "workspace"));
  const input = await resolveInput(root, required(args, "input"));
  const threshold = numberArg(args, "threshold", 0.35, 0.05, 0.95);
  const result = await run("ffmpeg", [
    "-hide_banner", "-nostdin", "-protocol_whitelist", "file", "-i", input,
    "-vf", "select='gt(scene," + threshold + ")',showinfo",
    "-an", "-f", "null", "-"
  ], 180000);
  const timestamps = [...result.stderr.matchAll(/pts_time:([0-9]+(?:\.[0-9]+)?)/g)].map((match) => Number(match[1]));
  const report = {
    status: "scene-analysis-complete",
    input: path.relative(root, input),
    threshold,
    scene_change_timestamps_seconds: [...new Set(timestamps)],
    note: "Scene-change detection is a heuristic. Review detected boundaries and inspect missed fast events."
  };
  if (args["json-out"]) await writeJson(await resolveOutput(root, args["json-out"]), report);
  console.log(JSON.stringify(report, null, 2));
}

async function commandAudio(args) {
  const root = await ensureWorkspace(required(args, "workspace"));
  const input = await resolveInput(root, required(args, "input"));
  const metadata = await probeFile(input);
  if (metadata.audio.length === 0) throw new Error("Input has no audio stream");
  const output = await resolveOutput(root, required(args, "output"));
  await run("ffmpeg", [
    "-hide_banner", "-nostdin", "-protocol_whitelist", "file", "-i", input, "-map", "0:a:0",
    "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", output
  ], 180000);
  const report = { status: "audio-extracted", input: path.relative(root, input), output: path.relative(root, output), sha256: await hashFile(output) };
  console.log(JSON.stringify(report, null, 2));
}

function validateEdl(edl) {
  if (edl?.schema_version !== "1.0.0" || !edl.project || !edl.output || !Array.isArray(edl.segments)) throw new Error("Invalid EDL structure or schema_version");
  if (edl.segments.length < 1 || edl.segments.length > MAX_SEGMENTS) throw new Error("EDL must contain 1 to " + MAX_SEGMENTS + " segments");
  const out = edl.output;
  for (const key of ["width", "height"]) if (!Number.isInteger(out[key]) || out[key] < 16 || out[key] % 2 !== 0) throw new Error("Output " + key + " must be an even integer >= 16");
  if (!Number.isFinite(out.fps) || out.fps <= 0 || out.fps > 120) throw new Error("Output FPS must be between 0 and 120");
  if (out.video_codec !== "libx264" || out.audio_codec !== "aac") throw new Error("Only libx264/aac output is currently supported");
  for (const [index, segment] of edl.segments.entries()) {
    if (typeof segment.source !== "string" || !segment.source || path.isAbsolute(segment.source)) throw new Error("Segment " + index + " source must be workspace-relative");
    if (!Number.isFinite(segment.start_seconds) || segment.start_seconds < 0 || !Number.isFinite(segment.end_seconds) || segment.end_seconds <= segment.start_seconds) throw new Error("Segment " + index + " has invalid source range");
    if (!Number.isFinite(segment.speed) || segment.speed < 0.5 || segment.speed > 2) throw new Error("Segment " + index + " speed must be 0.5 to 2");
    if (segment.transition !== "cut") throw new Error("Only hard cuts are supported by this executor");
    if (segment.crop) {
      const c = segment.crop;
      for (const key of ["x", "y", "width", "height"]) if (!Number.isFinite(c[key])) throw new Error("Segment " + index + " crop has invalid " + key);
      if (c.x < 0 || c.y < 0 || c.width <= 0 || c.height <= 0 || c.x + c.width > 1 || c.y + c.height > 1) throw new Error("Segment " + index + " crop must fit within normalized source bounds");
    }
    if (segment.effects) {
      const effects = segment.effects;
      if (effects.zoom && (!Number.isFinite(effects.zoom.factor) || effects.zoom.factor < 1 || effects.zoom.factor > 1.5)) throw new Error("Segment " + index + " zoom factor must be 1 to 1.5");
      if (effects.shake && (!Number.isFinite(effects.shake.amplitude_px) || effects.shake.amplitude_px < 0 || effects.shake.amplitude_px > 20 || !Number.isFinite(effects.shake.frequency_hz) || effects.shake.frequency_hz < 1 || effects.shake.frequency_hz > 30)) throw new Error("Segment " + index + " shake parameters are out of range");
      if (effects.flash && (!Number.isFinite(effects.flash.start_seconds) || effects.flash.start_seconds < 0 || !Number.isFinite(effects.flash.duration_seconds) || effects.flash.duration_seconds < 0.02 || effects.flash.duration_seconds > 0.5 || !Number.isFinite(effects.flash.opacity) || effects.flash.opacity < 0 || effects.flash.opacity > 1 || effects.flash.start_seconds + effects.flash.duration_seconds > segment.end_seconds - segment.start_seconds)) throw new Error("Segment " + index + " flash timing/opacity is invalid");
      if (effects.colour) {
        const colour = effects.colour;
        if (colour.brightness !== undefined && (!Number.isFinite(colour.brightness) || colour.brightness < -0.5 || colour.brightness > 0.5)) throw new Error("Segment " + index + " brightness must be -0.5 to 0.5");
        if (colour.contrast !== undefined && (!Number.isFinite(colour.contrast) || colour.contrast < 0.5 || colour.contrast > 2)) throw new Error("Segment " + index + " contrast must be 0.5 to 2");
        if (colour.saturation !== undefined && (!Number.isFinite(colour.saturation) || colour.saturation < 0 || colour.saturation > 3)) throw new Error("Segment " + index + " saturation must be 0 to 3");
      }
      if (effects.blur_sigma !== undefined && (!Number.isFinite(effects.blur_sigma) || effects.blur_sigma < 0 || effects.blur_sigma > 10)) throw new Error("Segment " + index + " blur sigma must be 0 to 10");
      if (effects.vignette !== undefined && typeof effects.vignette !== "boolean") throw new Error("Segment " + index + " vignette must be boolean");
    }
  }
  if (typeof edl.output.path !== "string" || path.isAbsolute(edl.output.path)) throw new Error("Output path must be workspace-relative");
}

function atempo(speed) {
  const filters = [];
  let remaining = speed;
  while (remaining > 2) { filters.push("atempo=2"); remaining /= 2; }
  while (remaining < 0.5) { filters.push("atempo=0.5"); remaining /= 0.5; }
  filters.push("atempo=" + Number(remaining.toFixed(6)));
  return filters.join(",");
}

async function commandRender(args) {
  const root = await ensureWorkspace(required(args, "workspace"));
  const edlPath = await resolveInput(root, required(args, "edl"));
  const edl = JSON.parse(await (await import("node:fs/promises")).readFile(edlPath, "utf8"));
  validateEdl(edl);
  const output = await resolveOutput(root, edl.output.path);
  const tempDir = await mkdtemp(path.join(root, ".video-workbench-"));
  const sources = [];
  const segmentFiles = [];
  try {
    for (let i = 0; i < edl.segments.length; i += 1) {
      const segment = edl.segments[i];
      const source = await resolveInput(root, segment.source);
      const metadata = await probeFile(source);
      if (segment.end_seconds > metadata.video.duration_seconds + 0.05) throw new Error("Segment " + i + " exceeds source duration");
      sources.push({ path: path.relative(root, source), sha256: await hashFile(source), metadata });
      const outputDuration = (segment.end_seconds - segment.start_seconds) / segment.speed;
      const filters = [];
      if (segment.crop) {
        const c = segment.crop;
        filters.push("crop=iw*" + c.width + ":ih*" + c.height + ":iw*" + c.x + ":ih*" + c.y);
      }
      const effects = segment.effects || {};
      if (effects.zoom) {
        const factor = effects.zoom.factor;
        filters.push("scale=iw*" + factor + ":ih*" + factor);
        filters.push("crop=iw/" + factor + ":ih/" + factor + ":(iw-ow)/2:(ih-oh)/2");
      }
      if (effects.shake && effects.shake.amplitude_px > 0) {
        const amplitude = effects.shake.amplitude_px;
        const frequency = effects.shake.frequency_hz;
        filters.push("crop=iw-" + (amplitude * 2) + ":ih-" + (amplitude * 2) + ":x=" + amplitude + "+sin(t*" + frequency + ")*" + amplitude + ":y=" + amplitude + "+cos(t*" + frequency + ")*" + amplitude);
      }
      filters.push("scale=" + edl.output.width + ":" + edl.output.height + ":force_original_aspect_ratio=decrease");
      filters.push("pad=" + edl.output.width + ":" + edl.output.height + ":(ow-iw)/2:(oh-ih)/2");
      filters.push("setsar=1");
      filters.push("fps=" + edl.output.fps);
      if (effects.colour) {
        const colour = effects.colour;
        const brightness = colour.brightness === undefined ? 0 : colour.brightness;
        const contrast = colour.contrast === undefined ? 1 : colour.contrast;
        const saturation = colour.saturation === undefined ? 1 : colour.saturation;
        filters.push("eq=brightness=" + brightness + ":contrast=" + contrast + ":saturation=" + saturation);
      }
      if (effects.blur_sigma > 0) filters.push("gblur=sigma=" + effects.blur_sigma);
      if (effects.vignette) filters.push("vignette=PI/4");
      if (effects.flash) {
        const flash = effects.flash;
        const end = flash.start_seconds + flash.duration_seconds;
        filters.push("drawbox=x=0:y=0:w=iw:h=ih:color=white@" + flash.opacity + ":t=fill:enable='between(t," + flash.start_seconds + "," + end + ")'");
      }
      if (segment.speed !== 1) filters.push("setpts=PTS/" + segment.speed);
      filters.push("format=yuv420p");
      const segmentFile = path.join(tempDir, "segment-" + String(i).padStart(4, "0") + ".mp4");
      const ffmpegArgs = ["-hide_banner", "-nostdin", "-y", "-protocol_whitelist", "file", "-i", source, "-ss", String(segment.start_seconds), "-t", String(segment.end_seconds - segment.start_seconds)];
      if (metadata.audio.length === 0) ffmpegArgs.push("-f", "lavfi", "-t", String(outputDuration), "-i", "anullsrc=r=48000:cl=stereo");
      ffmpegArgs.push("-map", "0:v:0");
      if (metadata.audio.length > 0) ffmpegArgs.push("-map", "0:a:0?");
      else ffmpegArgs.push("-map", "1:a:0");
      ffmpegArgs.push("-vf", filters.join(","), "-af", atempo(segment.speed) + ",aresample=48000,aformat=channel_layouts=stereo");
      ffmpegArgs.push("-r", String(edl.output.fps), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p");
      ffmpegArgs.push("-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", segmentFile);
      await run("ffmpeg", ffmpegArgs, 300000);
      segmentFiles.push(segmentFile);
    }
    const concatInputs = [];
    for (const file of segmentFiles) concatInputs.push("-protocol_whitelist", "file", "-i", file);
    const graph = edl.segments.map((_, i) => "[" + i + ":v:0][" + i + ":a:0]").join("") + "concat=n=" + segmentFiles.length + ":v=1:a=1[outv][outa]";
    await run("ffmpeg", [
      "-hide_banner", "-nostdin", "-y", ...concatInputs,
      "-filter_complex", graph, "-map", "[outv]", "-map", "[outa]",
      "-c:v", "libx264", "-preset", "medium", "-crf", "18",
      "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", output
    ], 600000);
    const rendered = await probeFile(output);
    if (rendered.video.width !== edl.output.width || rendered.video.height !== edl.output.height) throw new Error("Rendered dimensions do not match EDL output");
    const expectedDuration = edl.segments.reduce((sum, segment) => sum + ((segment.end_seconds - segment.start_seconds) / segment.speed), 0);
    const actualDuration = rendered.video.duration_seconds;
    if (Math.abs(actualDuration - expectedDuration) > Math.max(0.35, 2 / edl.output.fps)) throw new Error("Rendered duration differs from EDL expectation");
    const evidence = {
      status: "render-verified",
      project_id: edl.project.id,
      edl: path.relative(root, edlPath),
      output: path.relative(root, output),
      output_sha256: await hashFile(output),
      source_assets: sources,
      expected_duration_seconds: Number(expectedDuration.toFixed(3)),
      actual_duration_seconds: Number(actualDuration.toFixed(3)),
      output_metadata: rendered,
      operations: ["trim", "normalized crop/reframe", "scale-and-pad", "frame-rate normalization", "playback speed", "hard-cut concatenation", "audio preservation or silence fill"],
      limitations: ["Transitions beyond hard cuts, animated keyframes, titles, captions, colour grading, denoising and NLE project generation are not supported by this baseline executor."]
    };
    await writeJson(output + ".render-evidence.json", evidence);
    console.log(JSON.stringify(evidence, null, 2));
  } finally {
    await rm(tempDir, { recursive: true, force: true });
  }
}

async function commandVerify(args) {
  const root = await ensureWorkspace(required(args, "workspace"));
  const input = await resolveInput(root, required(args, "input"));
  const metadata = await probeFile(input);
  const expectedWidth = args["expect-width"] === undefined ? null : numberArg(args, "expect-width", 0, 1, 16384);
  const expectedHeight = args["expect-height"] === undefined ? null : numberArg(args, "expect-height", 0, 1, 16384);
  const expectedDuration = args["expect-duration"] === undefined ? null : numberArg(args, "expect-duration", 0, 0.001, 86400);
  if (expectedWidth !== null && metadata.video.width !== expectedWidth) throw new Error("Unexpected output width");
  if (expectedHeight !== null && metadata.video.height !== expectedHeight) throw new Error("Unexpected output height");
  if (expectedDuration !== null && Math.abs(metadata.video.duration_seconds - expectedDuration) > 0.5) throw new Error("Unexpected output duration");
  const report = { status: "verified", input: path.relative(root, input), sha256: await hashFile(input), metadata };
  console.log(JSON.stringify(report, null, 2));
}

function usage() {
  console.log("Video Workbench (Node.js + FFmpeg; no third-party dependencies)\n\nCommands:\n  probe --workspace DIR --input FILE [--json-out FILE]\n  sample --workspace DIR --input FILE --out-dir DIR [--interval SEC] [--max-frames N] [--width PX]\n  scenes --workspace DIR --input FILE [--threshold 0.35] [--json-out FILE]\n  extract-audio --workspace DIR --input FILE --output FILE.wav\n  render --workspace DIR --edl FILE.json\n  verify --workspace DIR --input FILE [--expect-width PX] [--expect-height PX] [--expect-duration SEC]\n\nAll media paths are relative to --workspace. Outputs are never overwritten.");
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const command = args._[0];
  if (!command || command === "help" || args.help !== undefined) return usage();
  if (command === "probe") return commandProbe(args);
  if (command === "sample") return commandSample(args);
  if (command === "scenes") return commandScenes(args);
  if (command === "extract-audio") return commandAudio(args);
  if (command === "render") return commandRender(args);
  if (command === "verify") return commandVerify(args);
  throw new Error("Unknown command: " + command);
}

main().catch((error) => {
  console.error("video-workbench: " + error.message);
  process.exitCode = 1;
});
