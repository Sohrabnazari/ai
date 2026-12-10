# Long-form video clipping and reference-style replication

**Status:** implementation specification; no end-to-end clipping runtime or OpenMotion adapter is claimed complete.  
**Owner:** Media Production, composed with Video Editing and Personal Visibility.  
**Scope:** turn an authorized long-form source into ranked, self-contained short clips; edit each clip from transcript/visual evidence; optionally learn a reusable editing profile from a separate reference video.  
**Default execution:** manual invocation, local/project-scoped workspace, human approval before publication.

## 1. Purpose and reuse decision

This workflow translates the supplied clipping and OpenMotion demonstrations into reusable contracts. It does not create a second media pipeline.

Reuse existing owners and assets:

- **Personal Visibility** owns audience, editorial strategy, creator voice, distribution and performance learning.
- **Media Production** owns production briefs, source/asset provenance, transcription orchestration, editing handoff, rendering QA and evidence.
- **Video Editing** owns content/style/delivery classification, reference-derived edit profiles, EDL and the bounded Node.js/FFmpeg workbench.
- **Engineering OS** owns tasks, dependencies, ownership, approvals and evidence state.
- **AI Coding Hub/provider adapters** own model sessions, credentials, tool policy, budgets and execution routing.
- **Project Brain** owns private channel/brand references, approved style profiles, source assets and production history. The generic kit stores only schemas, sanitized examples and reusable instructions.

The clipping workflow and reference-style replication are related but distinct:

1. **Clip selection** answers which time ranges in a long source are worth turning into independent clips.
2. **Clip editing** converts selected ranges into platform-ready edits.
3. **Reference replication** learns an editing grammar from a separate reference and adapts that grammar to authorized target footage.

OpenMotion is a candidate editing/template workspace for step 3. It is not assumed to be the semantic long-form highlight selector in steps 1–2.

## 2. Install composition

Use the existing capabilities in a selected target project:

```bash
python3 installer/manage.py plan /path/to/project media-production video-editing media-shorts
python3 installer/manage.py install /path/to/project media-production video-editing media-shorts --apply
npx skills add Sohrabnazari/ai --skill media-production -y -a claude-code
npx skills add Sohrabnazari/ai --skill video-editing-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill media-shorts -y -a claude-code
```

The plan must be reviewed before apply. Installation stages reusable guidance and templates; it does not install Whisper, OpenMotion, Python packages, FFmpeg, models, MCP servers, credentials or provider accounts.

## 3. Input contract and rights preflight

A clip request should identify:

- Source URL or project-local media asset ID; never infer a source from an arbitrary pasted string.
- User authorization and permitted use (owned, licensed, public-domain, client-authorized, or unknown/restricted).
- Desired number of clips or selection mode (top N, all above threshold, manual review).
- Target platform(s), aspect ratio, resolution, frame rate and duration range.
- Intended audience, language, tone, channel/brand profile and prohibited topics.
- Editing preferences: caption density, keyword emphasis, zoom intensity, SFX policy, music policy and crop behavior.
- Output location, maximum processing time, budget ceiling and approval owner.

Unknown or restricted rights block downloading, transformation and publication until clarified. A publicly accessible YouTube URL is not evidence that the user has rights to republish the footage. Respect platform terms, copyright, privacy, publicity/personality rights, music and third-party asset licenses. Do not remove watermarks or attribution. Use original footage or footage with documented permission whenever possible.

Treat URLs and media metadata as untrusted input. Use an allowlisted downloader/source adapter, validate redirects and destination hosts, reject local/private-network URLs, enforce file-size/duration limits, and process media in an isolated non-root worker with network egress disabled after ingestion. Never interpolate a URL, filename or metadata into a shell command.

## 4. End-to-end clipping workflow

### Stage A — Inspect and normalize source

1. Resolve the source through an approved adapter; record canonical source ID/URL, retrieval time, rights state and source hash.
2. Probe duration, frame rate (including variable frame rate), dimensions, rotation, audio streams, codecs and language hints with the existing ffprobe workbench.
3. Preserve the original as read-only. Work from a verified project-local copy.
4. Extract audio for transcription and create timestamped visual samples/contact sheets using existing media tooling.
5. Record temporal coverage and inspection limitations. Never claim full-video visual inspection when only sparse frames were sampled.

### Stage B — Transcribe with word-level timing

The transcription adapter must return normalized segments with:

- Stable segment and speaker IDs where available.
- Word text, start/end timestamps and confidence when the provider exposes them.
- Language/locale, model/provider/version and transcription settings.
- Source-time offset, source hash and transcript revision.
- Unintelligible/overlapping speech and uncertainty markers.

Whisper is an optional local transcription candidate because the demonstrated workflow uses word timestamps and can run locally after model download. It is not a mandatory dependency. The supplied subtitles do not identify or link the exact third-party clipping skill/repository shown in the demonstration, so that specific artifact cannot be audited or installed from this material alone. Compare it with available hosted or already-authorized transcription adapters using representative golden samples, language quality, word-timing drift, diarization needs, runtime, memory, hardware and license. Never silently replace a chosen provider.

Do not present word-level timestamps as exact ground truth. Validate alignment on samples across the beginning, middle and end, including variable-frame-rate media and non-English speech.

### Stage C — Discover candidate moments

Analyze the complete transcript before ranking candidate moments. The language model may propose candidate intervals and explain its reasoning; deterministic code validates bounds, duration and source-time alignment.

Candidate discovery should look for:

- A strong opening hook: surprising fact, bold claim, useful promise, question, conflict or beginning of a story.
- A complete, independently understandable idea for a viewer with no prior context.
- A clear setup → development → payoff or resolution.
- High information density, novelty, specificity, emotion or practical value.
- A natural ending that does not cut a sentence, quotation, explanation or critical caveat.
- Low dependence on visual context that is absent from the clip.
- Suitability for the target audience, channel and platform.
- Rights, safety, factuality and reputational constraints.

For each candidate, store source in/out timestamps, transcript excerpts, hook type, summary, setup/payoff evidence, context dependencies, confidence, risks and a human-readable explanation.

Do not use a fixed list of trigger words as the selection algorithm. Semantic cues such as names, numbers, strong verbs, emotional terms or phrases like “the reason” may help retrieval, but selection requires context and payoff analysis.

### Stage D — Score and rank candidates

Use a configurable, explainable score rather than a claimed virality predictor. Suggested dimensions (weights are project-configurable):

| Dimension | Question |
|---|---|
| Hook strength | Does the opening create a clear reason to keep watching? |
| Standalone clarity | Can a new viewer understand the clip without the full source? |
| Payoff/completeness | Does the segment resolve the promise it creates? |
| Information/value | Does it teach, reveal, entertain or move the viewer? |
| Novelty/specificity | Is the moment distinctive rather than generic filler? |
| Pacing | Is there avoidable dead air, repetition or rambling? |
| Visual support | Do available shots support the spoken moment? |
| Audience fit | Does it match the intended audience and content strategy? |
| Risk penalty | Are there unsupported claims, privacy, rights or context risks? |

Store per-dimension values, weights, evidence spans, model/version, uncertainty and exclusions. Avoid treating model scores as objective truth. De-duplicate overlapping candidates, penalize near-identical moments, and preserve a diversity rule so the top list is not seven versions of the same point.

A ranked candidate list is a recommendation, not automatic publication approval. Show the top candidates with source timestamps, titles, short rationale, duration and warnings for editorial approval when requested or required by project policy.

### Stage E — Refine clip boundaries

For each approved candidate:

1. Expand the selection enough to include the minimum context needed to understand the hook.
2. Start on the earliest meaningful hook, not mid-word or mid-thought.
3. Preserve required setup and the complete payoff.
4. End after the final meaningful sentence or reaction, not mid-sentence.
5. Use source-time word timestamps to align cut points; snap to valid video frames and account for audio/video offsets.
6. Retain a small configurable handle where it improves natural delivery.
7. Re-check the isolated clip without the surrounding source context.

A duration constraint (for example, under 30 seconds) is a hard validation rule after editorial selection, not permission to truncate meaning. If no complete segment fits, return a constraint conflict and ask for an editorial choice.

### Stage F — Reframe and edit

Generate a versioned EDL using the existing Video Editing schema/workbench. Keep source and timeline time bases explicit.

**Vertical reframing**
- Analyze shots/cuts and detect faces or salient subjects where a supported vision adapter exists.
- Select the active speaker/subject per shot using transcript speaker timing, shot evidence and confidence.
- Recompute framing at shot boundaries; maintain safe margins and avoid cutting off faces, hands, products or important on-screen text.
- Use tracking/keyframes only when the selected renderer supports them. Static crop support is not motion tracking.
- When face/speaker detection is unavailable or ambiguous, preserve a conservative centered crop or request human correction.

**Zooms and emphasis**
- Propose zooms around meaningful sentence endings, reveals, emphasis or reaction beats, not on a fixed timer alone.
- Record zoom start/peak/release, subject anchor, scale bounds, easing and evidence timestamps in the EDL.
- Avoid repetitive zooms, excessive motion, clipping and distracting reframes.
- Apply a zoom only if it improves attention or clarity.

**Captions**
- Generate captions from the approved transcript, not a second unaligned transcript.
- Use word-level timings to animate caption groups; 2–3 words is an example style, not a universal rule.
- Keep readable line length, contrast, safe-area placement and consistent typography.
- Emphasize selected keywords using a transparent, reviewable rule. Never change spoken wording or meaning to make captions more viral.
- Support language-specific shaping, punctuation and bidirectional layout. Persian/Arabic require RTL shaping, bidi ordering, correct font coverage and native-speaker review.

**Sound effects and music**
- Treat SFX as optional style rules, not an automatic sound on every zoom.
- Place effects at motivated transitions/reveals and record asset provenance, license, source hash, timing and gain.
- Duck effects/music under speech and verify loudness, clipping and intelligibility.
- Respect the requested no-SFX/no-music option. Never synthesize or reuse an unlicensed sound asset.

**Brand styling**
- Prefer an explicitly approved project brand kit.
- If sampling colors from source video, label them as inferred suggestions and request approval; do not assume a sampled frame color is the creator's official brand color.
- Keep fonts, colors, caption style and graphic rules project-local.

### Stage G — Natural-language edit revisions

Accept bounded natural-language revision requests such as:

- “Keep only the highest-ranked clip.”
- “Keep it under 30 seconds.”
- “Remove all sound effects.”
- “Use blue captions.”
- “Make captions two words at a time.”
- “Reduce zoom intensity.”

Compile the request into a structured revision object linked to the clip ID, EDL version and source hash. Validate the requested changes against duration, rights, renderer capability and existing approvals. Show unsupported requests instead of pretending they were applied. A new revision invalidates prior render verification and final approval for that clip.

### Stage H — Render and verify

Render only through the selected existing workbench/renderer. Reuse Node.js/TypeScript orchestration and the current FFmpeg runtime. Python may be used as an isolated optional analysis adapter for transcription or computer vision if a benchmark justifies it; it must not become a second orchestration layer.

For every clip, verify:

- Output exists, is non-empty and has the expected hash.
- Duration, aspect ratio, resolution, FPS, codec and audio streams match the request.
- No black frames, frozen frames, corrupted segments or unexpected gaps.
- Speech remains intelligible; audio/video sync and caption timing are within configured tolerance.
- Captions are readable, correctly spelled and within safe areas.
- Faces/subjects are not cropped incorrectly at shot boundaries.
- SFX/music are licensed, mixed appropriately and absent when disabled.
- Clip begins with its intended hook and ends with its payoff.
- Source, transcript, EDL, style profile, renderer version and output are traceable.

Technical checks do not prove editorial quality. Require independent visual/audio review and human approval before external delivery or publication.

### Stage I — Package results

Produce a manifest per source run containing:

- Source asset ID/hash, rights status and retrieval evidence.
- Transcript reference/hash, provider/model/version and timing-validation report.
- Candidate IDs, scores, evidence spans, ranking and exclusions.
- Clip IDs, titles, summaries, source/timeline ranges and EDL revisions.
- Style profile ID/version, brand-kit revision and explicit overrides.
- Render output paths/hashes, probe results and QA evidence.
- Human decisions, approvals, rejected candidates and remaining issues.

Deliver a contact sheet or review index, individual MP4s, captions/subtitles, editable EDL/project source, suggested post captions/titles and a concise evidence report. Do not publish automatically.

## 5. Reference-style replication and OpenMotion

When the user supplies a separate reference video and asks to reproduce its editing grammar:

1. Use the existing `video-edit-replication` workflow to inspect the reference at shot and key-event level.
2. Record shot order, duration, cut rhythm, transitions, camera movement, typography, captions, sound cues, framing and visual hierarchy with timestamped evidence and confidence.
3. Compile a versioned project-local edit profile using the existing `video-edit-profile.schema.json`.
4. Map the profile to the target footage and record what is matched, adapted, omitted, uncertain or blocked.
5. Optionally export/import an OpenMotion-compatible `Motion.md`/motion guide when its current format is verified. Keep the existing canonical profile and EDL as the source of truth; an external Motion.md is an adapter/export, not a replacement for the repository contracts.
6. Replace reference-specific logos, words, claims, footage, music and assets with user-authorized materials. Reproduce broad editing grammar, not protected footage, logos, exact branded compositions or a creator's distinctive identity.
7. Compare reference and remake at matching timestamps, explain deviations, preserve editable source and render an approved MP4.

### OpenMotion assessment

Official candidate: [nexu-io/openmotion](https://github.com/nexu-io/openmotion).

The repository currently describes a TypeScript-based, Apache-2.0 licensed agentic motion/video workspace with Motion.md guides, reference-to-editable-project workflows and MP4 export. Its official README documents agent/CLI/MCP-style integration paths. These facts make it a promising optional adapter/workbench candidate, not an automatically trusted dependency or proof of quality.

Decision:
- **Do not vendor its source into this generic repository.**
- **Do not run its installer or connect its MCP automatically.**
- Keep it optional and compare its project format, supported agents, local/remote data handling, dependency tree, network behavior, model/API requirements, rendering output, license notices and update policy against the existing Node.js/FFmpeg workbench and HyperFrames/OpenMontage candidates.
- Test in a disposable, isolated checkout with synthetic or rights-cleared media before any user-project integration.
- Do not assume its motion-template recreation feature selects the best moments from a two-hour video. That is a separate transcript/semantic clipping capability.
- Record exact release/commit, license, install instructions and security findings when the adapter evaluation is performed.

## 6. Language and tool support decisions

| Component | Decision | Status |
|---|---|---|
| TypeScript/Node.js | Primary orchestration, schemas, EDL and existing workbench | Existing repository baseline |
| FFmpeg/ffprobe | Deterministic probe, crop/scale, cuts, encode and verification | Existing bounded baseline; advanced tracking/effects remain gaps |
| Python | Optional isolated CV/transcription analysis worker only if measured value justifies it | Existing language skill; no new runtime installed |
| Whisper | Optional local word-level transcription adapter | Candidate; accuracy, timing, language and license evaluation required |
| Face/speaker detection | Adapter contract with confidence and fallback | Planned; no model selected |
| OpenMotion | Optional reference-style reconstruction/editor adapter | Evaluated as candidate; not installed |
| OpenMontage/HyperFrames | Reuse existing optional pipeline/renderer assessments | No new integration implied |

No new programming language or mandatory package is justified. Reuse existing TypeScript/Node.js/FFmpeg contracts first. Keep transcription and vision providers behind normalized adapters so the workflow can use a locally available model or an authorized hosted service without changing the EDL contract.

### Language QA

Spoken-language support is not the same as programming-language support. For each requested language, evaluate transcription accuracy, word-boundary timing, diarization, punctuation, caption shaping, fonts, SFX/cultural appropriateness and native-speaker quality. Include Persian and Arabic RTL golden samples where applicable. Do not claim a language is production-supported until these tests pass.

## 7. Implementation phases

| Phase | Deliverable | Acceptance evidence | State |
|---|---|---|---|
| CLIP-1 | Request schema, rights preflight and source-ingestion adapter contract | Schema tests, URL/path adversarial tests, rights-state fixtures | Planned |
| CLIP-2 | Word-timestamp transcript adapter and validation | Golden audio set, timing drift report, language-specific scores | Planned |
| CLIP-3 | Candidate discovery, explainable ranking and de-duplication | Human-labelled clips, precision/recall and ranking review | Planned |
| CLIP-4 | Boundary refinement and clip-to-EDL mapping | Frame/audio alignment tests, standalone-context review | Planned |
| CLIP-5 | Face/speaker-aware reframing, caption grouping and optional effects | Synthetic and rights-cleared video tests, crop/caption QA | Planned |
| CLIP-6 | Natural-language revision compiler | Constraint tests, revision invalidation and idempotency tests | Planned |
| CLIP-7 | Render, QA and evidence packaging | Existing workbench integration, output verification and human review | Planned |
| CLIP-8 | OpenMotion profile/Motion.md adapter spike | Isolated install, format mapping, security/license review, comparison report | Planned |
| CLIP-9 | Supervised end-to-end pilot | Rights-cleared long-form source, independent QA, time/cost/quality report | Planned |

Do not mark a phase complete from documentation, a schema fixture or a synthetic render alone. Runtime, provider and real-media evidence must be recorded separately.

## 8. Safety, privacy, cost and rollback

- Keep source media, transcripts, faces/voice data, private client footage, brand kits and generated renders in the target project's private workspace.
- Upload only the minimum media required by an explicitly authorized provider; disclose retention/residency limitations.
- Require explicit voice/likeness consent for cloning or synthetic identity use.
- Require rights checks for footage, music, SFX, fonts, logos, stock assets and reference materials.
- Bound source duration, file size, CPU/GPU/memory, concurrency, retries, model calls, wall time and paid spend. Do not repeat promotional claims that the workflow is free or has a fixed processing time: local transcription may avoid per-minute service credits but still consumes compute, storage and maintenance; model selection may consume an existing subscription allowance or paid API quota, and hosted tools may add charges. Treat video-demo timings and monthly savings as unverified benchmarks until measured on representative hardware and media.
- Cache by source hash, transcript revision, model/version, EDL and profile version. Never reuse stale results after source or prompt changes.
- Make each stage resumable and idempotent. Persist checkpoint metadata and artifact hashes, not raw credentials or secrets.
- Cancellation must stop child processes, release temporary resources and preserve source media and prior approved outputs.
- Render into a new versioned output path; never overwrite source media or a previously approved render.
- Roll back by selecting the prior immutable EDL/profile/render revision. Do not destructively clean up assets until the owner approves.
- Publishing, scheduling, account access, paid generation and external sharing remain separate human-approved operations.

## 9. Acceptance criteria

- [ ] A user can submit an authorized long-form source and a structured clipping brief.
- [ ] The system transcribes the complete source with source-time word timestamps and records uncertainty.
- [ ] Candidate clips are independently understandable, have a hook and payoff, and include evidence-backed scores.
- [ ] Overlapping/duplicate candidates are controlled and ranking is explainable.
- [ ] Boundaries preserve meaning and reject mid-word/mid-sentence truncation.
- [ ] The EDL maps source ranges, captions, reframing, zooms and audio events deterministically.
- [ ] Reframing has confidence-aware fallbacks and does not claim tracking where unsupported.
- [ ] Captions support configurable grouping, keyword emphasis, safe areas and language-specific QA.
- [ ] Natural-language overrides compile to validated, versioned edit changes.
- [ ] Output media is technically verified and independently reviewed.
- [ ] Reference style analysis produces a project-local profile; optional Motion.md export preserves provenance.
- [ ] OpenMotion is evaluated in isolation before any install or integration.
- [ ] Source rights, consent, privacy, cost, cancellation and rollback are enforced.
- [ ] Human approval is required before publication or external sharing.

## 10. Instructions for future implementation agents

1. Inspect the current Media Production and Video Editing packs, schemas, runtime, skills and open PRs before editing.
2. Reuse the current EDL, project workspace, FFmpeg workbench, Engineering OS task/evidence model and provider adapter interfaces.
3. Implement one phase at a time, beginning with CLIP-1/CLIP-2. Do not start with a broad agent swarm.
4. Create synthetic fixtures first, then rights-cleared golden media with human labels.
5. Measure candidate ranking quality, transcript timing drift, crop safety, caption sync, render reproducibility, runtime, resource use and cost.
6. Use a separate read-only reviewer to inspect candidate selection and rendered results; the builder cannot approve its own work.
7. Report unsupported model/provider features explicitly and preserve a manual fallback.
8. Keep this generic pack free of user media, personal brand profiles, credentials and client-specific examples.
9. Update the implementation roadmap and registry only when the actual acceptance evidence exists.
10. Open a focused PR with changed files, commands/results, evidence artifacts, risks, rollback and remaining work. Never merge or publish without authorization.
