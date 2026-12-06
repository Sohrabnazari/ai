# HyperFrames renderer (X3) and VoiceStudio voice (X4): offline adapters

Status: adapter interfaces, deterministic fakes, synthetic fixtures and tests. HyperFrames, FFmpeg, VoiceStudio and every model are **not run**. Live evidence is **live evidence not collected**. Nothing here claims runtime media quality.

Source of requirements: `packs/media-production/integration-contract.md`, `roadmap.md` (X3, X4) and `provider-assessment.md`. Both tools stay optional; OpenMontage's own renderer remains the default until a compatibility spike shows value.

Files: `tools/media_adapters.py`, `schemas/media-adapter-evidence.schema.json`, `tests/platform/fixtures/x3-*.json`, `x4-*.json`.

## X3 renderer adapter

- `RendererAdapter` interface (`preflight`, `render`); `FakeRenderer` is the only implementation.
- A composition must record dimensions, FPS, duration (10 to 15 s, per the roadmap smoke target) and pinned `hyperframes` and `ffmpeg` versions. Floating pins such as `latest` are rejected; pins starting `ASSUMPTION-` are accepted and flagged `pins_are_placeholders`. The fixture pins are the literal string `ASSUMPTION-pin-at-live-spike`; real versions come from a live spike.
- The fake output is one SHA-256 digest per frame, derived only from the canonical composition. Identical input gives identical bytes and `output_sha256`; changing any field changes it. This synthetic container is an assumption, not a real codec.
- `smoke_check(output, evidence, composition=None)` verifies the claims it makes (returning errors, not raising, on missing keys): output hash and size, width/height/fps/duration and `composition_sha256` when the composition is supplied, frame count equals FPS times duration, duration range, `runtime_quality_claimed` false, and the marker on fake evidence. Tampering fails it.
- Persian and RTL captions are recorded as `unverified`, as the integration contract requires.
- Not covered: ffprobe evidence, real frame capture, audio sync, captions, distributed rendering.

## X4 voice adapter

- `VoiceAdapter` interface; `FakeVoice` is the only implementation.
- **Consent gate.** `run` raises `ConsentError` unless a consent record exists that names the voice, includes the requested scope (a list of strings: `tts_synthesis`, `transcription`, `dubbing`, `voice_cloning`), has `owner_confirmed` true, is granted no later than now, and is neither expired nor revoked. Timestamps must be timezone-aware and are compared as datetimes. Cloning needs its own explicit scope. This applies to every run, built-in voices included (assumption: stricter than the docs, which require consent only for cloning).
- License inventory records application (AGPL-3.0) and model weights (CC-BY-NC per the cited upstream README) separately; it must be re-checked per model.
- **Language-quality evaluation** (`record_language_evaluation`) stores the rubric (id, criteria, scale, pass threshold), per-criterion scores, mean, evaluator and status. A `fixture` evaluator yields `fixture_only` and can never verify; a named human listener whose `native_language` matches the evaluated language yields `attested_pass` or `attested_fail`. This is a human-attested record, not proof: code cannot tell a real listener from a fabricated dict; no scores yields `not_collected`. The English and Persian fixtures are placeholders: Persian quality stays unverified until native-speaker listening is recorded.
- Not covered: local API or MCP preflight, hardware path, real synthesis, transcription or dubbing smoke tests, hosted Cloud API.
