#!/usr/bin/env node
import { createHash } from 'node:crypto';
import { lstat, mkdir, mkdtemp, readFile, realpath, rename, rm, stat, writeFile } from 'node:fs/promises';
import path from 'node:path';

const ID = /^[a-z0-9][a-z0-9-]{1,63}$/;
const LOCALE = /^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$/;
const MAX_INPUT = 1024 * 1024;
const MAX_CUES = 1000;

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function validateCaptionTrack(track) {
  assert(track && typeof track === 'object' && !Array.isArray(track), 'Caption track must be an object');
  assert(track.schema_version === '1.0.0', 'Unsupported caption schema_version');
  assert(ID.test(track.production_id || ''), 'Invalid production_id');
  assert(typeof track.language === 'string' && LOCALE.test(track.language), 'language must be a BCP-47-like locale');
  assert(Array.isArray(track.cues) && track.cues.length > 0 && track.cues.length <= MAX_CUES, 'Expected 1–1000 caption cues');
  let previousEnd = 0;
  const ids = new Set();
  for (const cue of track.cues) {
    assert(cue && ID.test(cue.id || '') && !ids.has(cue.id), 'Invalid or duplicate cue id');
    ids.add(cue.id);
    assert(Number.isSafeInteger(cue.start_ms) && Number.isSafeInteger(cue.end_ms), `Invalid cue timing: ${cue.id}`);
    assert(cue.start_ms >= previousEnd && cue.end_ms > cue.start_ms, `Cues must be ordered and non-overlapping: ${cue.id}`);
    assert(cue.end_ms <= 600_000, `Caption track exceeds 10 minutes: ${cue.id}`);
    assert(typeof cue.text === 'string' && cue.text.trim() && cue.text.length <= 200, `Invalid cue text: ${cue.id}`);
    assert(!/[\u0000-\u0008\u000b\u000c\u000e-\u001f<>]/.test(cue.text), `Cue text contains unsupported markup/control characters: ${cue.id}`);
    const lines = wrapText(cue.text, 42);
    assert(lines.length <= 2, `Caption cue exceeds two 42-character lines: ${cue.id}`);
    previousEnd = cue.end_ms;
  }
}

function wrapText(text, maxLength) {
  const result = [];
  for (const paragraph of text.split(/\r?\n/)) {
    const words = paragraph.trim().split(/\s+/).filter(Boolean);
    let line = '';
    for (const word of words) {
      assert(word.length <= maxLength, 'A single caption word exceeds the line limit');
      if (line && line.length + 1 + word.length > maxLength) {
        result.push(line);
        line = word;
      } else {
        line = line ? `${line} ${word}` : word;
      }
    }
    if (line) result.push(line);
  }
  return result;
}

function timestamp(ms, separator) {
  const hours = Math.floor(ms / 3_600_000);
  const minutes = Math.floor((ms % 3_600_000) / 60_000);
  const seconds = Math.floor((ms % 60_000) / 1000);
  const millis = ms % 1000;
  return [String(hours).padStart(2, '0'), String(minutes).padStart(2, '0'), String(seconds).padStart(2, '0')].join(':')
    + separator + String(millis).padStart(3, '0');
}

function compileCaptions(track, format) {
  validateCaptionTrack(track);
  assert(format === 'srt' || format === 'vtt', 'Caption format must be srt or vtt');
  const newline = String.fromCharCode(10);
  const blocks = track.cues.map((cue, index) => {
    const start = timestamp(cue.start_ms, format === 'srt' ? ',' : '.');
    const end = timestamp(cue.end_ms, format === 'srt' ? ',' : '.');
    const text = wrapText(cue.text, 42).join(newline);
    const header = format === 'srt' ? String(index + 1) : cue.id;
    return [header, `${start} --> ${end}`, text].join(newline);
  });
  return (format === 'vtt' ? 'WEBVTT' + newline + newline : '') + blocks.join(newline + newline) + newline;
}

async function generateCaptions({ inputPath, outputPath, workspaceRoot = process.cwd() }) {
  const root = await realpath(workspaceRoot);
  const inputCandidate = path.resolve(root, inputPath);
  const inputLink = await lstat(inputCandidate);
  assert(!inputLink.isSymbolicLink(), 'Caption input must not be a symlink');
  const input = await realpath(inputCandidate);
  assert(input === root || input.startsWith(root + path.sep), 'Caption input must be inside the declared workspace');
  const inputStat = await stat(input);
  assert(inputStat.size <= MAX_INPUT, 'Caption input exceeds the 1 MiB limit');
  const track = JSON.parse(await readFile(input, 'utf8'));
  const format = path.extname(outputPath).slice(1).toLowerCase();
  assert(format === 'srt' || format === 'vtt', 'Output extension must be .srt or .vtt');
  const parent = path.dirname(path.resolve(root, outputPath));
  assert(parent === root || parent.startsWith(root + path.sep), 'Caption output parent must be inside the declared workspace');
  let parentCursor = root;
  for (const part of path.relative(root, parent).split(path.sep).filter(Boolean)) {
    parentCursor = path.join(parentCursor, part);
    try { assert(!(await lstat(parentCursor)).isSymbolicLink(), 'Caption output path must not traverse symlinks'); }
    catch (error) { if (error.code === 'ENOENT') break; throw error; }
  }
  await mkdir(parent, { recursive: true });
  const realParent = await realpath(parent);
  assert(realParent === root || realParent.startsWith(root + path.sep), 'Caption output must be inside the declared workspace');
  const output = path.join(realParent, path.basename(outputPath));
  let existing;
  try { existing = await lstat(output); } catch (error) { if (error.code !== 'ENOENT') throw error; }
  assert(!existing, 'Refusing to overwrite an existing caption file');
  const contents = compileCaptions(track, format);
  const staging = await mkdtemp(path.join(realParent, '.captions-'));
  const staged = path.join(staging, `captions.${format}`);
  try {
    await writeFile(staged, contents, { encoding: 'utf8', mode: 0o600 });
    const bytes = await readFile(staged);
    await rename(staged, output);
    return {
      status: 'passed',
      production_id: track.production_id,
      language: track.language,
      format,
      cues: track.cues.length,
      output,
      bytes: bytes.length,
      sha256: createHash('sha256').update(bytes).digest('hex'),
    };
  } finally {
    await rm(staging, { recursive: true, force: true });
  }
}

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const key = argv[i];
    assert(['--input', '--output', '--workspace'].includes(key), `Unknown argument: ${key}`);
    assert(argv[i + 1] && !argv[i + 1].startsWith('--'), `Missing value for ${key}`);
    assert(!args[key], `Duplicate argument: ${key}`);
    args[key] = argv[++i];
  }
  assert(args['--input'] && args['--output'], 'Usage: video-studio-captions.mjs --input TRACK.json --output CAPTIONS.srt|CAPTIONS.vtt [--workspace DIR]');
  return args;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  try {
    const args = parseArgs(process.argv.slice(2));
    const result = await generateCaptions({
      inputPath: args['--input'],
      outputPath: args['--output'],
      workspaceRoot: args['--workspace'] || process.cwd(),
    });
    process.stdout.write(JSON.stringify(result, null, 2) + String.fromCharCode(10));
  } catch (error) {
    process.stderr.write(`Video Studio captions failed: ${error.message}` + String.fromCharCode(10));
    process.exitCode = 1;
  }
}

export { compileCaptions, generateCaptions, validateCaptionTrack };
