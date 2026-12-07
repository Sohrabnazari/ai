#!/usr/bin/env node
import assert from "node:assert/strict";
import { mkdtemp, mkdir, readFile, readdir, rm, writeFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { spawn } from "node:child_process";

const root = await mkdtemp(path.join(os.tmpdir(), "video-workbench integration "));
const cli = path.resolve("packs/video-editing/runtime/video-workbench.mjs");

function run(binary, args, expectedCode = 0, timeoutMs = 180000) {
  return new Promise((resolve, reject) => {
    const child = spawn(binary, args, { shell: false, stdio: ["ignore", "pipe", "pipe"] });
    let stdout = "";
    let stderr = "";
    const timer = setTimeout(() => child.kill("SIGKILL"), timeoutMs);
    child.stdout.on("data", (chunk) => { stdout += chunk.toString(); });
    child.stderr.on("data", (chunk) => { stderr += chunk.toString(); });
    child.once("error", (error) => { clearTimeout(timer); reject(error); });
    child.once("close", (code) => {
      clearTimeout(timer);
      if (code !== expectedCode) return reject(new Error(binary + " expected exit " + expectedCode + ", got " + code + "\n" + stderr));
      resolve({ stdout, stderr });
    });
  });
}

function json(result) {
  return JSON.parse(result.stdout);
}

try {
  await mkdir(path.join(root, "analysis"));
  await mkdir(path.join(root, "output"));
  await run("ffmpeg", [
    "-hide_banner", "-nostdin", "-y",
    "-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30",
    "-f", "lavfi", "-i", "sine=frequency=880:sample_rate=48000",
    "-t", "3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
    path.join(root, "source.mp4")
  ]);

  const probe = json(await run("node", [cli, "probe", "--workspace", root, "--input", "source.mp4"]));
  assert.equal(probe.status, "probed");
  assert.equal(probe.metadata.video.width, 320);
  assert.equal(probe.metadata.audio.length, 1);
  assert.match(probe.sha256, /^[a-f0-9]{64}$/);

  const sampled = json(await run("node", [cli, "sample", "--workspace", root, "--input", "source.mp4", "--out-dir", "analysis/frames", "--interval", "1", "--max-frames", "3"]));
  assert.equal(sampled.extracted_frames, 3);
  assert.equal((await readdir(path.join(root, "analysis/frames"))).filter((name) => /^frame_\d{4}\.jpg$/.test(name)).length, 3);
  assert.equal((await readFile(path.join(root, "analysis/frames/contact-sheet.png"))).subarray(1, 4).toString(), "PNG");

  const scenes = json(await run("node", [cli, "scenes", "--workspace", root, "--input", "source.mp4", "--threshold", "0.35"]));
  assert.equal(scenes.status, "scene-analysis-complete");

  const audio = json(await run("node", [cli, "extract-audio", "--workspace", root, "--input", "source.mp4", "--output", "analysis/audio.wav"]));
  assert.equal(audio.status, "audio-extracted");

  const edl = {
    schema_version: "1.0.0",
    project: { id: "synthetic-workbench-test", workspace: "." },
    output: { path: "output/edited.mp4", width: 160, height: 90, fps: 30, video_codec: "libx264", audio_codec: "aac" },
    segments: [
      { source: "source.mp4", start_seconds: 0, end_seconds: 1, speed: 1, transition: "cut", effects: { zoom: { factor: 1.05 }, shake: { amplitude_px: 2, frequency_hz: 10 }, flash: { start_seconds: 0.1, duration_seconds: 0.08, opacity: 0.4 }, colour: { contrast: 1.05, saturation: 1.1 } } },
      { source: "source.mp4", start_seconds: 1, end_seconds: 2, speed: 1, transition: "cut" }
    ]
  };
  await writeFile(path.join(root, "edit-list.json"), JSON.stringify(edl, null, 2));
  const rendered = json(await run("node", [cli, "render", "--workspace", root, "--edl", "edit-list.json"], 0, 300000));
  assert.equal(rendered.status, "render-verified");
  assert.equal(rendered.output_metadata.video.width, 160);
  assert.ok(Math.abs(rendered.actual_duration_seconds - 2) < 0.35);
  assert.match(rendered.output_sha256, /^[a-f0-9]{64}$/);

  const verified = json(await run("node", [cli, "verify", "--workspace", root, "--input", "output/edited.mp4", "--expect-width", "160", "--expect-height", "90", "--expect-duration", "2"]));
  assert.equal(verified.status, "verified");

  const traversal = structuredClone(edl);
  traversal.output.path = "output/traversal.mp4";
  traversal.segments[0].source = "../outside.mp4";
  await writeFile(path.join(root, "traversal.json"), JSON.stringify(traversal));
  await run("node", [cli, "render", "--workspace", root, "--edl", "traversal.json"], 1);

  await run("node", [cli, "render", "--workspace", root, "--edl", "edit-list.json"], 1);
  console.log(JSON.stringify({
    status: "passed",
    checks: ["probe and source hash", "timestamped frame sampling", "contact sheet", "scene detection", "audio extraction", "EDL render", "render metadata/duration verification", "path traversal rejection", "no-overwrite behavior"]
  }, null, 2));
} finally {
  await rm(root, { recursive: true, force: true });
}
