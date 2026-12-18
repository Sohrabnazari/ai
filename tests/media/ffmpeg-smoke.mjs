#!/usr/bin/env node
import { createHash } from 'node:crypto';
import { mkdtemp, mkdir, readFile, readdir, rm, stat, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { renderStoryboard, validateStoryboard } from './video-studio-renderer.mjs';
import { generateCaptions, validateCaptionTrack } from './video-studio-captions.mjs';

const MAX_CAPTURE_BYTES = 256 * 1024;

function run(binary, args, timeoutMs = 30_000) {
  return new Promise((resolve, reject) => {
    const child = spawn(binary, args, {
      shell: false,
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    let stdout = '';
    let stderr = '';
    let timedOut = false;
    let killTimer;
    const append = (current, chunk) => {
      if (current.length >= MAX_CAPTURE_BYTES) return current;
      return current + chunk.toString('utf8').slice(0, MAX_CAPTURE_BYTES - current.length);
    };
    child.stdout.on('data', (chunk) => { stdout = append(stdout, chunk); });
    child.stderr.on('data', (chunk) => { stderr = append(stderr, chunk); });

    const timer = setTimeout(() => {
      timedOut = true;
      child.kill('SIGTERM');
      killTimer = setTimeout(() => child.kill('SIGKILL'), 1_000);
    }, timeoutMs);

    child.once('error', (error) => {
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

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

async function main() {
  if (process.env.REQUIRE_NON_ROOT === '1') {
    assert(typeof process.getuid === 'function' && process.getuid() !== 0, 'smoke process must run as non-root');
  }
  const root = await mkdtemp(path.join(os.tmpdir(), 'ai-media smoke path '));
  const input = path.join(root, 'synthetic input.mp4');
  const invalidInput = path.join(root, 'not a media file.mp4');
  const framesDir = path.join(root, 'frames with spaces');
  await mkdir(framesDir);

  try {
    const ffmpegVersion = await run('ffmpeg', ['-version']);
    const ffprobeVersion = await run('ffprobe', ['-version']);
    assert(ffmpegVersion.code === 0, `ffmpeg unavailable: ${ffmpegVersion.stderr}`);
    assert(ffprobeVersion.code === 0, `ffprobe unavailable: ${ffprobeVersion.stderr}`);

    const generated = await run('ffmpeg', [
      '-hide_banner', '-nostdin', '-y',
      '-f', 'lavfi', '-i', 'testsrc2=size=320x240:rate=30',
      '-f', 'lavfi', '-i', 'sine=frequency=1000:sample_rate=48000',
      '-t', '3', '-c:v', 'mpeg4', '-q:v', '5', '-c:a', 'aac', '-shortest', input,
    ]);
    assert(generated.code === 0, `synthetic media generation failed: ${generated.stderr}`);

    const inputProbe = await run('ffprobe', [
      '-v', 'error', '-show_streams', '-show_format', '-of', 'json', input,
    ]);
    assert(inputProbe.code === 0, `input probe failed: ${inputProbe.stderr}`);
    const inputMetadata = JSON.parse(inputProbe.stdout);
    const video = inputMetadata.streams.find((stream) => stream.codec_type === 'video');
    const audio = inputMetadata.streams.find((stream) => stream.codec_type === 'audio');
    assert(video?.width === 320 && video?.height === 240, 'unexpected synthetic video dimensions');
    assert(Boolean(audio), 'synthetic audio stream missing');
    assert(Math.abs(Number(inputMetadata.format.duration) - 3) < 0.1, 'unexpected synthetic duration');

    const extracted = await run('ffmpeg', [
      '-hide_banner', '-nostdin', '-y', '-protocol_whitelist', 'file',
      '-i', input, '-vf', 'fps=1', '-start_number', '1',
      path.join(framesDir, 'frame_%06d.jpg'),
    ]);
    assert(extracted.code === 0, `frame extraction failed: ${extracted.stderr}`);
    const frames = (await readdir(framesDir)).filter((name) => /^frame_\d{6}\.jpg$/.test(name)).sort();
    assert(frames.length === 3, `expected 3 frames, received ${frames.length}`);

    const framePath = path.join(framesDir, frames[0]);
    const frameProbe = await run('ffprobe', [
      '-v', 'error', '-select_streams', 'v:0',
      '-show_entries', 'stream=codec_name,width,height', '-of', 'json', framePath,
    ]);
    assert(frameProbe.code === 0, `frame probe failed: ${frameProbe.stderr}`);
    const frameMetadata = JSON.parse(frameProbe.stdout).streams[0];
    assert(frameMetadata.width === 320 && frameMetadata.height === 240, 'unexpected extracted frame dimensions');
    const frameHash = createHash('sha256').update(await readFile(framePath)).digest('hex');
    assert((await stat(framePath)).size > 0, 'first extracted frame is empty');

    await writeFile(invalidInput, 'not a media container\n', 'utf8');
    const invalidProbe = await run('ffprobe', ['-v', 'error', '-show_format', '-of', 'json', invalidInput]);
    assert(invalidProbe.code !== 0, 'invalid media unexpectedly passed ffprobe');

    const timeout = await run('ffmpeg', [
      '-hide_banner', '-nostdin', '-loglevel', 'error', '-re', '-stream_loop', '-1',
      '-i', input, '-f', 'null', '-',
    ], 300);
    assert(timeout.timedOut, 'timeout did not terminate the long-running FFmpeg process');

    const storyboardPath = path.join(root, 'studio storyboard.json');
    const storyboard = JSON.parse(await readFile('/app/video-studio-render-smoke.json', 'utf8'));
    await writeFile(storyboardPath, JSON.stringify(storyboard), 'utf8');
    validateStoryboard(storyboard);
    const invalidStoryboard = structuredClone(storyboard);
    invalidStoryboard.scenes[1].start_frame = 14;
    let invalidStoryboardRejected = false;
    try { validateStoryboard(invalidStoryboard); } catch { invalidStoryboardRejected = true; }
    assert(invalidStoryboardRejected, 'invalid scene timeline unexpectedly passed validation');
    const invalidAnimation = structuredClone(storyboard);
    invalidAnimation.scenes[0].animation[0].target = 'external-asset';
    let invalidAnimationRejected = false;
    try { validateStoryboard(invalidAnimation); } catch { invalidAnimationRejected = true; }
    assert(invalidAnimationRejected, 'unsupported animation target unexpectedly passed validation');
    const invalidColor = structuredClone(storyboard);
    invalidColor.scenes[0].background_color = 'url(https://example.invalid)';
    let invalidColorRejected = false;
    try { validateStoryboard(invalidColor); } catch { invalidColorRejected = true; }
    assert(invalidColorRejected, 'invalid scene color unexpectedly passed validation');
    const invalidTransition = structuredClone(storyboard);
    invalidTransition.scenes[0].transition_out = 'match-cut';
    let invalidTransitionRejected = false;
    try { validateStoryboard(invalidTransition); } catch { invalidTransitionRejected = true; }
    assert(invalidTransitionRejected, 'unsupported transition unexpectedly passed validation');
    const studio = await renderStoryboard({ storyboardPath, outputPath: 'renders/studio-smoke.mp4', workspaceRoot: root });
    const captionTrack = JSON.parse(await readFile('/app/caption-track-smoke.json', 'utf8'));
    const captionPath = path.join(root, 'caption track.json');
    await writeFile(captionPath, JSON.stringify(captionTrack), 'utf8');
    validateCaptionTrack(captionTrack);
    const invalidCaptions = structuredClone(captionTrack);
    invalidCaptions.cues[1].start_ms = 1400;
    let overlappingCaptionsRejected = false;
    try { validateCaptionTrack(invalidCaptions); } catch { overlappingCaptionsRejected = true; }
    assert(overlappingCaptionsRejected, 'overlapping caption cues unexpectedly passed validation');
    const captions = await generateCaptions({ inputPath: captionPath, outputPath: 'renders/captions.srt', workspaceRoot: root });
    const srt = await readFile(captions.output, 'utf8');
    assert(captions.status === 'passed' && captions.sha256.length === 64, 'caption compiler did not produce verified evidence');
    assert(srt.includes('00:00:00,000 --> 00:00:01,500') && srt.includes('A computer follows instructions.'), 'generated SRT content is invalid');
    const captionsVtt = await generateCaptions({ inputPath: captionPath, outputPath: 'renders/captions.vtt', workspaceRoot: root });
    const vtt = await readFile(captionsVtt.output, 'utf8');
    assert(vtt.startsWith('WEBVTT\n\n') && vtt.includes('00:00:00.000 --> 00:00:01.500'), 'generated WebVTT content is invalid');
    assert(studio.status === 'passed' && studio.sha256.length === 64, 'Video Studio renderer did not produce verified evidence');
    assert(studio.video.width === 1080 && studio.video.height === 1920, 'Video Studio renderer output is not vertical 1080x1920');
    assert(studio.video.frames === 450, 'Video Studio renderer must preserve all 450 storyboard frames');
    assert(Math.abs(studio.duration_seconds - 15) <= 0.15, 'Video Studio renderer smoke output must be fifteen seconds');
    const repeated = await renderStoryboard({ storyboardPath, outputPath: 'renders/studio-smoke-repeat.mp4', workspaceRoot: root });
    assert(repeated.status === 'passed' && repeated.sha256 === studio.sha256, 'Identical storyboard renders must produce the same output hash');
    assert(studio.scene_count === 3, 'Video Studio renderer must compose three scenes');
    assert(studio.transitions === 2, 'Video Studio renderer must apply two fade transitions');
    assert(studio.title_animations === 2, 'Video Studio renderer must apply two title animations');
    assert(new Set(studio.frame_review_evidence.map(frame => frame.sha256)).size === 3, 'Scene review frames should demonstrate distinct scene output');
    assert(studio.frame_review_evidence.length === 3 && studio.frame_review_evidence.every(frame => frame.width === 1080 && frame.height === 1920 && frame.sha256.length === 64), 'Video Studio frame review evidence is incomplete');

    console.log(JSON.stringify({
      status: 'passed',
      runtime: {
        node: process.version,
        ffmpeg: ffmpegVersion.stdout.split('\n')[0],
        ffprobe: ffprobeVersion.stdout.split('\n')[0],
      },
      syntheticInput: {
        durationSeconds: Number(inputMetadata.format.duration),
        video: { codec: video.codec_name, width: video.width, height: video.height, fps: video.avg_frame_rate },
        audio: { codec: audio.codec_name, sampleRate: audio.sample_rate },
      },
      extraction: {
        frames: frames.length,
        firstFrame: frameMetadata,
        firstFrameSha256: frameHash,
        pathsWithSpaces: true,
        protocolWhitelist: 'file',
      },
      videoStudio: studio,
      videoStudioCaptions: captions,
      negativeChecks: {
        invalidInputRejected: invalidProbe.code !== 0,
        timeoutTerminated: timeout.timedOut,
      },
      processBoundary: { shell: false, maxCapturedOutputBytes: MAX_CAPTURE_BYTES },
    }, null, 2));
  } finally {
    await rm(root, { recursive: true, force: true });
  }
}

main().catch((error) => {
  console.error(`FFmpeg smoke test failed: ${error.message}`);
  process.exitCode = 1;
});