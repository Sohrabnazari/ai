#!/usr/bin/env node
import { createHash } from 'node:crypto';
import { lstat, mkdir, mkdtemp, readFile, realpath, rename, rm, stat, writeFile } from 'node:fs/promises';
import { createReadStream } from 'node:fs';
import { statSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';

const MAX_OUTPUT = 256 * 1024;
const ID = /^[a-z0-9][a-z0-9-]{1,63}$/;
const FONT_CANDIDATES = [
  '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
  '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf',
];

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function inside(root, target) {
  return target === root || target.startsWith(root + path.sep);
}

async function run(binary, args, timeoutMs = 120_000) {
  return new Promise((resolve, reject) => {
    const child = spawn(binary, args, { shell: false, stdio: ['ignore', 'pipe', 'pipe'] });
    let stdout = '';
    let stderr = '';
    let timedOut = false;
    let killTimer;
    const append = (current, chunk) => current.length >= MAX_OUTPUT
      ? current
      : current + chunk.toString('utf8').slice(0, MAX_OUTPUT - current.length);
    child.stdout.on('data', chunk => { stdout = append(stdout, chunk); });
    child.stderr.on('data', chunk => { stderr = append(stderr, chunk); });
    const timer = setTimeout(() => {
      timedOut = true;
      child.kill('SIGTERM');
      killTimer = setTimeout(() => child.kill('SIGKILL'), 1_000);
    }, timeoutMs);
    child.once('error', error => {
      clearTimeout(timer);
      clearTimeout(killTimer);
      reject(error);
    });
    child.once('close', (code, signal) => {
      clearTimeout(timer);
      clearTimeout(killTimer);
      resolve({ code, signal, stdout, stderr, timedOut });
    });
  });
}

function parseArgs(argv) {
  const values = {};
  for (let i = 0; i < argv.length; i += 1) {
    const key = argv[i];
    assert(['--storyboard', '--output', '--workspace'].includes(key), `Unknown argument: ${key}`);
    assert(argv[i + 1] && !argv[i + 1].startsWith('--'), `Missing value for ${key}`);
    assert(!values[key], `Duplicate argument: ${key}`);
    values[key] = argv[++i];
  }
  assert(values['--storyboard'] && values['--output'], 'Usage: video-studio-renderer.mjs --storyboard FILE --output FILE [--workspace DIR]');
  return values;
}

function validateStoryboard(value) {
  assert(value && typeof value === 'object' && !Array.isArray(value), 'Storyboard must be an object');
  assert(value.schema_version === '1.0.0', 'Unsupported storyboard schema_version');
  assert(ID.test(value.production_id || ''), 'Invalid production_id');
  assert(ID.test(value.profile_id || ''), 'Invalid profile_id');
  assert([24, 25, 30, 50, 60].includes(value.frame_rate), 'Unsupported frame_rate');
  assert(value.canvas?.width === 1080 && value.canvas?.height === 1920, 'Renderer starter supports 1080x1920 only');
  assert(Array.isArray(value.scenes) && value.scenes.length > 0 && value.scenes.length <= 30, 'Expected 1–30 scenes');
  let previousEnd = 0;
  const ids = new Set();
  for (const scene of value.scenes) {
    assert(scene && ID.test(scene.id || '') && !ids.has(scene.id), 'Invalid or duplicate scene id');
    ids.add(scene.id);
    assert(Number.isInteger(scene.start_frame) && Number.isInteger(scene.end_frame), `Invalid frame range: ${scene.id}`);
    assert(scene.start_frame === previousEnd && scene.end_frame > scene.start_frame, `Scenes must be contiguous and ordered: ${scene.id}`);
    assert(scene.end_frame - scene.start_frame <= value.frame_rate * 60, `Scene exceeds 60 seconds: ${scene.id}`);
    assert(typeof scene.purpose === 'string' && scene.purpose.trim(), `Missing purpose: ${scene.id}`);
    assert(Array.isArray(scene.on_screen_text) && scene.on_screen_text.length <= 3, `Expected up to 3 title lines: ${scene.id}`);
    assert(scene.on_screen_text.every(line => typeof line === 'string' && line.length <= 120 && !/[\u0000-\u001f]/.test(line)), `Invalid title text: ${scene.id}`);
    assert(scene.background_color === undefined || /^#[0-9a-f]{6}$/i.test(scene.background_color), `Invalid background_color: ${scene.id}`);
    assert(scene.text_color === undefined || /^#[0-9a-f]{6}$/i.test(scene.text_color), `Invalid text_color: ${scene.id}`);
    assert(Array.isArray(scene.asset_ids) && scene.asset_ids.length === 0, `Scene assets are not supported by the offline renderer: ${scene.id}`);
    assert(Array.isArray(scene.animation) && scene.animation.length <= 2, `Expected up to 2 title animations: ${scene.id}`);
    for (const animation of scene.animation) {
      assert(animation.target === 'title' && ['fade', 'move'].includes(animation.action), `Unsupported animation target/action: ${scene.id}`);
      assert(Number.isInteger(animation.start_frame) && Number.isInteger(animation.end_frame), `Invalid animation frame range: ${scene.id}`);
      assert(animation.start_frame >= scene.start_frame && animation.end_frame <= scene.end_frame && animation.end_frame > animation.start_frame, `Animation must remain inside its scene: ${scene.id}`);
    }
    assert(['cut', 'fade', 'dissolve', 'none'].includes(scene.transition_out), `Unsupported transition_out: ${scene.id}`);
    previousEnd = scene.end_frame;
  }
  assert(previousEnd >= value.frame_rate && previousEnd <= value.frame_rate * 60, 'Total duration must be between 1 and 60 seconds');
}

async function renderStoryboard({ storyboardPath, outputPath, workspaceRoot = process.cwd(), ffmpegBinary = 'ffmpeg', ffprobeBinary = 'ffprobe' }) {
  const root = await realpath(workspaceRoot);
  const inputCandidate = path.resolve(root, storyboardPath);
  const inputLink = await lstat(inputCandidate);
  assert(!inputLink.isSymbolicLink(), 'Storyboard input must not be a symlink');
  const input = await realpath(inputCandidate);
  assert(inside(root, input), 'Storyboard must be inside the declared workspace');
  const outputParent = path.dirname(path.resolve(root, outputPath));
  assert(inside(root, outputParent), 'Output parent must be inside the declared workspace');
  let parentCursor = root;
  for (const part of path.relative(root, outputParent).split(path.sep).filter(Boolean)) {
    parentCursor = path.join(parentCursor, part);
    try { assert(!(await lstat(parentCursor)).isSymbolicLink(), 'Output path must not traverse symlinks'); }
    catch (error) { if (error.code === 'ENOENT') break; throw error; }
  }
  await mkdir(outputParent, { recursive: true });
  const realOutputParent = await realpath(outputParent);
  assert(inside(root, realOutputParent), 'Output must be inside the declared workspace');
  const output = path.join(realOutputParent, path.basename(outputPath));
  assert(path.extname(output).toLowerCase() === '.mp4', 'Output must use the .mp4 extension');
  const inputStat = await stat(input);
  assert(inputStat.size <= 2 * 1024 * 1024, 'Storyboard exceeds the 2 MiB input limit');
  let existingOutput;
  try { existingOutput = await lstat(output); } catch (error) { if (error.code !== 'ENOENT') throw error; }
  assert(!existingOutput, 'Refusing to overwrite an existing output file');
  const storyboard = JSON.parse(await readFile(input, 'utf8'));
  validateStoryboard(storyboard);
  const font = FONT_CANDIDATES.find(candidate => {
    try { return requireFile(candidate); } catch { return false; }
  });
  assert(font, 'No supported font found. Install fonts-dejavu-core or fonts-noto-core.');
  const temp = await mkdtemp(path.join(os.tmpdir(), 'video-studio-'));
  const staging = await mkdtemp(path.join(realOutputParent, '.video-studio-'));
  const stagedOutput = path.join(staging, 'render.mp4');
  const outputs = [];
  try {
    for (let index = 0; index < storyboard.scenes.length; index += 1) {
      const scene = storyboard.scenes[index];
      const frames = scene.end_frame - scene.start_frame;
      const duration = frames / storyboard.frame_rate;
      const textPath = path.join(temp, `scene-${index}.txt`);
      const lines = scene.on_screen_text.length ? scene.on_screen_text : [scene.purpose];
      await writeFile(textPath, lines.join('\n'), { encoding: 'utf8', mode: 0o600 });
      const segment = path.join(temp, `scene-${index}.mp4`);
      const textFilterPath = textPath.replace(/\\/g, '\\\\').replace(/:/g, '\\:').replace(/'/g, "\\'");
      const fontFilterPath = font.replace(/\\/g, '\\\\').replace(/:/g, '\\:').replace(/'/g, "\\'");
      const drawTextParts = [
        `drawtext=fontfile='${fontFilterPath}':textfile='${textFilterPath}':fontcolor=${scene.text_color ? `0x${scene.text_color.slice(1)}` : 'white'}:fontsize=64:line_spacing=22:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.35:boxborderw=36`,
      ];
      for (const animation of scene.animation) {
        const start = (animation.start_frame - scene.start_frame) / storyboard.frame_rate;
        const end = (animation.end_frame - scene.start_frame) / storyboard.frame_rate;
        const span = end - start;
        if (animation.action === 'fade') {
          drawTextParts[0] += `:alpha='if(lt(t\\,${start})\\,0\\,if(lt(t\\,${end})\\,(t-${start})/${span}\\,1))'`;
        } else if (animation.action === 'move') {
          drawTextParts[0] = drawTextParts[0].replace(':y=(h-text_h)/2', `:y='(h-text_h)/2+if(lt(t\\,${start})\\,80\\,if(lt(t\\,${end})\\,80*(1-(t-${start})/${span})\\,0))'`);
        }
      }
      const fadeDuration = Math.min(0.35, duration / 3);
      if (index > 0 && ['fade', 'dissolve'].includes(storyboard.scenes[index - 1].transition_out)) {
        drawTextParts.push(`fade=t=in:st=0:d=${fadeDuration}`);
      }
      if (['fade', 'dissolve'].includes(scene.transition_out)) {
        drawTextParts.push(`fade=t=out:st=${Math.max(0, duration - fadeDuration)}:d=${fadeDuration}`);
      }
      const filter = drawTextParts.join(',');
      const background = scene.background_color ? `0x${scene.background_color.slice(1)}` : '0x17243a';
      const result = await run(ffmpegBinary, [
        '-hide_banner', '-nostdin', '-loglevel', 'error', '-y',
        '-f', 'lavfi', '-i', `color=c=${background}:s=1080x1920:r=${storyboard.frame_rate}:d=${duration}`,
        '-vf', filter, '-frames:v', String(frames), '-an',
        '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '28', '-pix_fmt', 'yuv420p',
        '-threads', '1', segment,
      ]);
      assert(result.code === 0 && !result.timedOut, `FFmpeg failed for scene ${scene.id}: ${result.stderr}`);
      outputs.push(segment);
    }
    const concatPath = path.join(temp, 'concat.txt');
    await writeFile(concatPath, outputs.map(file => "file '" + file + "'").join('\n') + '\n', 'utf8');
    const concat = await run(ffmpegBinary, [
      '-hide_banner', '-nostdin', '-loglevel', 'error', '-y',
      '-f', 'concat', '-safe', '0', '-i', concatPath,
      '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=48000',
      '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'ultrafast',
      '-crf', '28', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k',
      '-shortest', '-movflags', '+faststart', '-threads', '1', stagedOutput,
    ]);
    assert(concat.code === 0 && !concat.timedOut, `FFmpeg concat failed: ${concat.stderr}`);
    const probe = await run(ffprobeBinary, [
      '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', stagedOutput,
    ]);
    assert(probe.code === 0, `ffprobe failed: ${probe.stderr}`);
    const metadata = JSON.parse(probe.stdout);
    const video = metadata.streams.find(stream => stream.codec_type === 'video');
    const audio = metadata.streams.find(stream => stream.codec_type === 'audio');
    assert(video?.width === 1080 && video?.height === 1920, 'Rendered dimensions do not match the vertical profile');
    assert(audio, 'Rendered output is missing its audio stream');
    const expectedFrames = storyboard.scenes.at(-1).end_frame;
    assert(Number(video.nb_read_frames) === expectedFrames, 'Rendered frame count differs from the storyboard');
    const expectedDuration = expectedFrames / storyboard.frame_rate;
    assert(Math.abs(Number(metadata.format.duration) - expectedDuration) <= 0.15, 'Rendered duration differs from the storyboard');
    const frameReviewEvidence = [];
    for (const [index, seconds] of [0.1, expectedDuration / 2, Math.max(0.1, expectedDuration - 0.1)].entries()) {
      const framePath = path.join(temp, `review-${index}.jpg`);
      const extraction = await run(ffmpegBinary, [
        '-hide_banner', '-nostdin', '-loglevel', 'error', '-y',
        '-ss', String(seconds), '-i', stagedOutput, '-frames:v', '1', '-q:v', '2', framePath,
      ]);
      assert(extraction.code === 0 && !extraction.timedOut, `Frame review extraction failed at ${seconds}s: ${extraction.stderr}`);
      const frameProbe = await run(ffprobeBinary, ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', framePath]);
      assert(frameProbe.code === 0, `Frame review probe failed: ${frameProbe.stderr}`);
      const frameMetadata = JSON.parse(frameProbe.stdout).streams[0];
      assert(frameMetadata?.width === 1080 && frameMetadata?.height === 1920, 'Extracted review frame has unexpected dimensions');
      const frameDigest = createHash('sha256');
      for await (const chunk of createReadStream(framePath)) frameDigest.update(chunk);
      frameReviewEvidence.push({ timestamp_seconds: seconds, sha256: frameDigest.digest('hex'), width: frameMetadata.width, height: frameMetadata.height });
    }
    const outputStat = await stat(stagedOutput);
    assert(outputStat.size > 0 && outputStat.size <= 100 * 1024 * 1024, 'Rendered output is empty or exceeds the 100 MiB limit');
    const digest = createHash('sha256');
    for await (const chunk of createReadStream(stagedOutput)) digest.update(chunk);
    await rename(stagedOutput, output);
    return {
      status: 'passed',
      production_id: storyboard.production_id,
      output,
      sha256: digest.digest('hex'),
      bytes: outputStat.size,
      duration_seconds: Number(metadata.format.duration),
      video: { codec: video.codec_name, width: video.width, height: video.height, frame_rate: video.avg_frame_rate, frames: Number(video.nb_read_frames) },
      audio: { codec: audio.codec_name, sample_rate: audio.sample_rate, channels: audio.channels },
      frame_review_evidence: frameReviewEvidence,
      renderer: 'ffmpeg-scene-composer-v1',
      scene_count: storyboard.scenes.length,
      transitions: storyboard.scenes.filter(scene => ['fade', 'dissolve'].includes(scene.transition_out)).length,
      title_animations: storyboard.scenes.reduce((count, scene) => count + scene.animation.length, 0),
      limitations: ['No external assets', 'Only title fade/slide animations and fade-through-black transitions', 'No narration or music', 'No RTL shaping guarantee'],
    };
  } finally {
    await rm(temp, { recursive: true, force: true });
    await rm(staging, { recursive: true, force: true });
  }
}

function requireFile(file) {
  return Boolean(file) && requireStat(file);
}

function requireStat(file) {
  try {
    return statSync(file).isFile();
  } catch {
    return false;
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  try {
    const args = parseArgs(process.argv.slice(2));
    const result = await renderStoryboard({
      storyboardPath: args['--storyboard'],
      outputPath: args['--output'],
      workspaceRoot: args['--workspace'] || process.cwd(),
    });
    process.stdout.write(JSON.stringify(result, null, 2) + String.fromCharCode(10));
  } catch (error) {
    process.stderr.write(`Video Studio render failed: ${error.message}` + String.fromCharCode(10));
    process.exitCode = 1;
  }
}

export { renderStoryboard, validateStoryboard };
