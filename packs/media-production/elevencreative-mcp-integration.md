# ElevenCreative MCP integration contract

**Status:** provider assessment and implementation specification; no account connection or runtime integration is installed.

## Purpose

This document defines an optional, provider-specific creative-service adapter for the existing Media Production capability. It translates a natural-language production brief into governed voice, dubbing, transcription, music, sound-effect, image, and video operations without creating another orchestrator, media database, editor, task store, or provider router.

The supplied creator workflow demonstrates the user experience: request a voice-line replacement instead of recording a full retake; generate or replace music and sound design; create supporting visual assets; and localize the finished narration. The reusable engineering value is the conversational interface and the reduction in context switching. It does not remove editorial review, rights checks, cost controls, or final verification.

## Existing architecture to reuse

- `media-production` owns the production brief, asset provenance, narration, localization, creative assets, production QA, and handover.
- `video-editing` owns the edit taxonomy, project edit profile, EDL, and bounded FFmpeg workbench.
- `media-shorts` owns platform-specific short-form packaging and publishing preparation.
- The existing transcript-driven workflow owns timestamped transcription, semantic event extraction, audio-to-action alignment, and reviewable EDL generation.
- Engineering OS owns task state, approvals, ownership, and evidence.
- AI Coding Hub owns provider routing, MCP policy, credentials/connections, budgets, and durable execution state.
- The project workspace owns source footage, generated media, editable Flows, scripts, transcripts, and final exports.

Do not create a new media skill, skill registry, MCP registry, task store, or orchestration runtime for this integration. The existing `media-production` skill and pack are the entry points.

## Provider assessment: ElevenLabs / ElevenCreative

Official documentation describes a hosted remote MCP service using OAuth. There is no local MCP server to install and no API key to copy into the client. Generations consume credits from the connected ElevenLabs workspace.

### Endpoint choice

| Endpoint | Scope | Recommendation |
|---|---|---|
| `https://api.elevenlabs.io/v1/mcp-creative` | ElevenCreative creative tools: speech, voices, transcription, dubbing, music, SFX, images, video, and Flow operations | Preferred least-scope endpoint for media production |
| `https://api.elevenlabs.io/v1/mcp-creative-claude-marketplace` | Restricted Claude-directory variant; speech, voices, SFX, transcription; excludes image, video, and music generation | Use only if its reduced tool scope is sufficient |
| `https://api.elevenlabs.io/v1/mcp` | Creative tools plus ElevenAgents management tools | Use only when the same workspace also needs ElevenAgents; do not connect both full and creative endpoints because creative tools would be duplicated |

For an isolated data-residency workspace, use the matching regional endpoint documented by ElevenLabs (EU, India, or Singapore) and authenticate against that workspace. Do not infer residency from the user's physical location.

Official setup is a user-authorized connector action: add the chosen remote MCP endpoint in the target MCP client's connector settings, complete OAuth, select the intended workspace, inspect requested permissions, and authorize. For Claude Code, the hosted service can be added as a remote HTTP MCP server. The exact client procedure should be rechecked against current provider documentation at implementation time.

**Do not install or enable this connector automatically from the generic Brain pack.** OAuth identity, workspace selection, credit balance, permissions, and data residency are personal/account-level state. The pack may document the connection recipe, but the owner must connect and authorize it. Never place OAuth tokens, API keys, account snapshots, or workspace identifiers in this repository or project configuration.

Official sources:
- [ElevenCreative MCP](https://elevenlabs.io/docs/eleven-creative/mcp)
- [ElevenLabs hosted MCP server](https://elevenlabs.io/docs/eleven-api/resources/mcp-server)
- [ElevenLabs MCP launch overview](https://elevenlabs.io/blog/introducing-voice-music-image-and-video-generation-in-the-elevenlabs-mcp)

## Supported creative operations

The provider documents these operation groups. The exact tool schemas and model capabilities must be discovered from the connected MCP server at runtime; do not hardcode assumptions based on marketing names.

| Capability | Typical use in the production workflow | Required output/evidence |
|---|---|---|
| Text-to-speech | Generate narration, replace one sentence/line, create alternate delivery takes | Audio asset, voice/model identity, input text revision, language, settings, duration, output hash |
| Voice design/library | Select an existing permitted voice or preview a newly designed voice | Voice reference, owner/consent status, preview selection and approval |
| Speech-to-text | Transcribe source narration with speaker labels and timestamps | Transcript, language, word/segment timestamps, confidence where exposed, provider/model version |
| Dubbing | Localize an approved source track while preserving speaker characteristics where supported | Source/target locale, speaker mapping, timing, generated track, human language review |
| Music | Generate a score or background bed for a defined duration and mood | Prompt, model, duration, vocal/instrumental choice, license/terms snapshot, output hash |
| Sound effects | Generate individual effects and ambience | Prompt, variation selected, duration, placement note, output hash |
| Image/video/lipsync | Generate supporting images or clips and connect them to the production Flow | Reference rights, model/version, prompt, variation, continuity and factuality review |
| Flow operations | Chain, inspect, revise, and retrieve generation nodes and assets | Flow/node IDs, dependency graph, run state, selected outputs, revision history |

A Flow is a provider-side editable creative workspace, not the canonical Engineering OS task record or the only copy of project assets. Persist the relevant prompts, node references, selected output hashes, and approvals in project-owned evidence. Download/copy approved assets into the project workspace using a controlled artifact-ingestion step. Provider-signed asset URLs are temporary; retrieve a fresh URL or use the Flow when an expired link is encountered.

## Canonical workflow

1. **Brief and scope.** Confirm audience, purpose, source media, target duration, output formats, languages, style reference, voice requirements, music/SFX direction, budget ceiling, and final approver.
2. **Inspect and inventory.** Probe source media; hash immutable originals; inventory footage, audio, images, fonts, voices, music and references with provenance, license and consent state. Unknown or prohibited rights block use.
3. **Prepare the script.** Preserve an approved source transcript and script revision. For a line replacement, identify the exact sentence/segment, intended delivery, language, speaker, and in/out timing. Do not rewrite surrounding meaning silently.
4. **Preview before generation.** Present the voice choice, pronunciation notes, music/SFX direction, prompts, model/tool candidates, expected credit use, and number of variations. Obtain approval before paid generation when spend is not already covered by an explicit budget.
5. **Generate in a single Flow where useful.** Generate the approved voice line or narration, then music/SFX and optional visual assets. Reuse a selected variation rather than regenerating it. For long-running operations, poll the existing run status; never start a second generation merely because the first is still running.
6. **Assemble and align.** Import approved outputs into the existing edit workflow. Align replacement speech to the original timing; inspect pauses, breaths, loudness, room tone, transitions, music ducking, and sync. Use the existing EDL and FFmpeg workbench where applicable.
7. **Localize.** Generate a target-language script/dub from the approved source. Preserve speaker identity only where explicitly authorized and technically supported. Review translation, terminology, idiom, pronunciation, pacing, captions, and market disclosures with a qualified native reviewer.
8. **Verify.** Run technical media checks and independent editorial/audio/language/rights review. Listen to the complete export, not just generated segments. Compare the output against the approved brief and source meaning.
9. **Handover.** Preserve editable project/Flow references, prompts, script and transcript revisions, selected outputs, source/output hashes, cost, QA, rights/consent evidence, and human decisions. Publishing/uploading remains a separate explicit approval.

## Normalized adapter contract for future implementation

The future adapter belongs behind the existing AI Coding Hub MCP connection and provider policy. Media Production consumes a provider-neutral job contract; it must not call ElevenLabs directly from arbitrary shell commands or embed credentials in a project.

A normalized operation request should include:

- `job_id`, `project_id`, `task_id`, and idempotency key.
- Operation type: `speech.generate`, `speech.transcribe`, `speech.dub`, `voice.design`, `music.generate`, `sfx.generate`, `image.generate`, `video.generate`, or `flow.compose`.
- Source asset references and immutable hashes; never raw private paths in public evidence.
- Script/prompt revision, source and target locale, voice reference, duration and output constraints.
- Rights/consent references for voice, likeness, music, footage and other inputs.
- Approved budget, maximum generation attempts, deadline, and cancellation signal.
- Requested tool scopes and human-approval requirements.

The normalized result should include:

- Provider and endpoint class (creative-only or full), discovered tool name/schema version, model/version, and workspace alias (opaque local identifier only).
- Provider run/Flow/node references, lifecycle status, timestamps, retryability and structured error classification.
- Output media metadata, content hash, safe artifact reference, temporary-link expiry if known, and validation results.
- Estimated and actual credits/spend when authoritative; unknown values remain unknown.
- Human approvals, reviewer findings, provenance and rights state.

Use the existing provider execution, task ownership, approval, artifact, and evidence contracts. Do not build a parallel job queue or provider router.

## Safety, rights and cost controls

- **Voice and likeness:** voice cloning, voice conversion, dubbing that preserves identity, and synthetic likeness use require documented authorization from the rights holder. Do not imitate a real person to imply endorsement or fabricate a testimonial.
- **Copyright:** verify rights separately for source footage, music, sound recordings, lyrics, scripts, fonts, logos, voice samples, reference images, and generated outputs. A provider's output terms do not grant rights to the inputs.
- **Disclosure and integrity:** apply relevant synthetic-media disclosures and platform rules. Never make a generated voice appear to be a real person's unapproved recording.
- **Data handling:** send only the minimum approved media and text to the provider. Confirm workspace residency, retention, access, and contractual terms before sensitive or client material is uploaded. Do not use real confidential banking/client data in generic media examples.
- **Permissions:** begin with the creative-only endpoint and the minimum OAuth scopes. Keep destructive Flow operations, deletion, external publishing, and account/agent administration approval-gated.
- **Spend:** set a per-job and per-project ceiling, cap variations and retries, record actual credits, and stop on unknown or exceeded cost. A retry is a new paid generation. Never retry an operation while its existing run is still active.
- **Failure handling:** classify rate limits, daily generation limits, permission errors, unsupported models/locales, transient failures, and expired asset links. Retry only classified transient failures within the approved cap; resume/poll existing runs where supported.
- **Isolation:** provider media remains untrusted input. Validate downloaded assets, MIME/type, size, duration and paths; ingest through the existing isolated media boundary. Never construct shell commands from filenames or provider metadata.
- **Human control:** voice choice, script changes, generated asset selection, final audio/video, paid work beyond the approved cap, upload and publishing require explicit review appropriate to their risk.

## Spoken-language and localization support

Spoken-language support is separate from programming-language support. Do not add Persian or other natural languages to `registry/language-support-matrix.json`, which tracks software engineering language/toolchain capability.

Current provider documentation advertises Persian (`fa`) for:
- Current Eleven v4 speech synthesis language coverage (90+ languages).
- Dubbing v2.
- Scribe v2/v3 speech-to-text coverage.

Important qualifications:
- The older Multilingual v2 TTS model does **not** list Persian among its 29 languages. Select a model whose current language list includes Persian; do not infer support from the vendor-wide headline.
- ElevenLabs' published Scribe v2 accuracy breakdown places Persian in its high-accuracy band (>5% to <=10% WER), not its excellent band. This is a vendor-reported benchmark, not a guarantee for a particular accent, recording, code-switching, or domain.
- A supported language code does not prove that the selected voice has a natural Persian accent or that the generated audio is publication-ready.
- Dubbing and TTS model availability can differ. Discover current models and validate the exact selected model/voice before production.

Persian/Arabic output also requires separate rendered-caption QA: correct shaping, bidirectional ordering, mixed RTL/LTR text, digits, punctuation, fonts, line breaks, timing, and platform safe areas. Use a native reviewer for meaning, idiom, pronunciation, and subtitle quality. Build golden samples for English and Persian before claiming production readiness.

Official language references:
- [ElevenLabs speech language support](https://elevenlabs.io/docs/help-center/other/what-languages-do-you-support)
- [Speech-to-text language coverage and WER bands](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)
- [Dubbing language support](https://elevenlabs.io/docs/overview/capabilities/dubbing)

## Implementation plan and acceptance criteria

| Phase | Scope | Acceptance evidence | State |
|---|---|---|---|
| E1 — Connector setup | Owner connects creative-only hosted MCP through OAuth; review endpoint, workspace, scopes and revocation | Verified connection, exact tool inventory, no secrets in project/repo, successful read-only/low-risk preflight | Planned |
| E2 — Capability discovery | Discover tools, schemas, model/locale support, limits and failure types at runtime | Versioned capability snapshot; unsupported operations fail closed; no hardcoded unsupported model claims | Planned |
| E3 — Voice workflow | Generate and replace one approved line; preserve original audio and align output | Rights-cleared English/Persian fixtures, selected voice evidence, timing/loudness checks, human listening review | Planned |
| E4 — Music/SFX workflow | Generate bounded music and sound effects; attach selected variations to existing timeline | Cost cap, variation selection, no duplicate generation, audio mix and rights review | Planned |
| E5 — Localization | Transcribe and dub approved content across selected locales | Word/segment timestamps, terminology and native review, Persian pronunciation and RTL caption golden cases | Planned |
| E6 — Artifact and Flow lifecycle | Retrieve, validate, persist and resume Flow outputs | Expired-link recovery, hash/metadata verification, idempotency, cancellation and artifact provenance tests | Planned |
| E7 — Supervised pilot | Produce one short, rights-cleared sample end-to-end | Reproducible evidence for quality, cost, latency, failures, human interventions and rollback; owner go/no-go | Planned |

### Acceptance checklist

- [ ] The existing Media Production pack remains the only production entry point.
- [ ] The creative-only MCP endpoint is preferred unless ElevenAgents functionality is separately required.
- [ ] OAuth is user-authorized; no API keys or account state are committed.
- [ ] The adapter discovers current tool schemas and capability/locale limits.
- [ ] Voice/likeness permissions and asset rights are explicit and auditable.
- [ ] Every paid generation is bounded by an approved budget and retry cap.
- [ ] Active runs are polled rather than regenerated; retries are idempotent and classified.
- [ ] Original assets remain immutable; outputs are hashed, probed and ingested safely.
- [ ] English and Persian golden tasks pass independent audio and native-language review.
- [ ] Final export and publishing remain human-approved.
- [ ] Failure, cancellation, revocation and rollback paths are tested.
- [ ] A real supervised pilot is completed before marking the integration implemented or production-verified.

## Non-goals

- No new media orchestrator, editor, renderer, task ledger, provider router, skill registry, or programming language.
- No automatic connector authorization, account creation, API-key provisioning, or paid generation.
- No autonomous voice cloning, impersonation, publishing, or campaign actions.
- No claim that a documented MCP endpoint or language list proves local installation, account entitlement, model availability, quality, or runtime compatibility.

## Source transcript mapping

| Transcript idea | Reusable engineering requirement |
|---|---|
| Replace a spoken line without a full retake | Revision-bound TTS segment replacement with timing and voice authorization |
| Create music and b-roll assets conversationally | Multi-operation creative Flow with bounded generation and asset provenance |
| Describe sound design instead of searching manually | Prompted SFX generation with preview/selection and mix QA |
| Repeat audio in another language | Localization pipeline with language-specific model checks and native review |
| MCP beside the editing software | Hosted provider adapter integrated with the existing Media Production and AI Coding Hub boundaries |

