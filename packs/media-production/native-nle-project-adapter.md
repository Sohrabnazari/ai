# Native NLE project editing and supervised round-trip workflow

**Status:** implementation specification only. No CapCut, Premiere Pro, DaVinci Resolve, or other NLE project adapter is implemented or verified by this document.

## 1. Purpose

Define a safe, repeatable way for an AI agent to edit a native non-linear-editor (NLE) project while preserving the editor's ability to reopen, inspect, and manually refine the timeline.

The supplied CapCut walkthrough demonstrates a useful workflow:

- Start from an explicitly named project containing the original camera recording, screen recordings, and approved assets.
- Analyze the source media and transcript before editing.
- Synchronize screen recordings to the spoken explanation.
- Remove repeated takes, mistakes, long pauses, and irrelevant sections while preserving meaning.
- Switch between presenter and screen capture when the explanation requires it.
- Apply consistent colour treatment, restrained zooms, music, sound effects, and motion graphics.
- Generate one representative graphic for human approval before producing the remaining graphics.
- Reopen the native project, review the edit, make manual corrections, and feed those corrections back into the next iteration.
- Convert stable, generalizable preferences into a versioned reusable skill.

The engineering goal is not to automate every creative decision. It is to make edits reproducible, inspectable, reversible, and progressively better calibrated to reviewed human preferences.

## 2. Ownership and reuse

This is an extension of the existing Media Production and Video Editing capabilities. It must not create another orchestrator, task ledger, artifact store, renderer, model router, or skill registry.

| Concern | Canonical owner |
|---|---|
| Task identity, approval, audit, evidence and status | Engineering OS |
| Sessions, model/provider routing, MCP permissions, budgets and usage | AI Coding Hub |
| Reusable workflow instructions and context compilation | Agent Intelligence / existing `media-production` skill |
| Content taxonomy, editing intent, EDL and FFmpeg workbench | Existing Video Editing pack and PR #343 |
| Transcript semantics, visual references, motion graphics and style learning | Existing Media Production creative workflow and PRs #287/#362 |
| Voice, narration, music and sound-effect generation | Optional provider adapters, including the specification in PR #368 |
| Native project read/write | New NLE-specific adapter boundary defined here |
| Source footage, native project, generated assets and exports | Target project's private media workspace |
| Independent verification and human review | Existing Review Loop and Engineering OS evidence |

The NLE adapter is an execution backend. It is not a second editing planner. The canonical edit intent remains a versioned, reviewable EDL/production plan; the adapter translates supported operations into a native project representation.

## 3. Target workflow

### Stage A — preflight and source inventory

1. Require an explicit project identifier and an operator-selected project path. Never select a project by fuzzy name when multiple candidates exist.
2. Confirm the NLE application and exact version, project format/version, media root, output profile, available disk space, and adapter capability.
3. Inventory media using the existing media workbench: duration, frame rate (including variable frame rate), dimensions, audio streams, time base, rotation, hashes, and file provenance.
4. Identify camera footage, screen recordings, external audio, narration, music, sound effects, images, fonts, and generated assets.
5. Record missing files, duplicate assets, unsupported codecs, uncertain rights, and unresolved source relationships.
6. Create a verified backup or immutable project copy before any write. Preserve the original project and original media.

No agent may access arbitrary home-directory content. Reads and writes must remain inside explicitly approved project roots.

### Stage B — transcript and synchronization analysis

1. Obtain source-time word or segment timestamps from an approved transcription path. Preserve the source media time base and transcription provenance.
2. Detect candidate pauses, repeated takes, false starts, filler, speech disfluencies, and semantic boundaries.
3. Treat automatic deletion as a proposal. Preserve meaningful pauses, emphasis, breaths, jokes, disclaimers, technical caveats, and intentional repetition unless the edit brief explicitly says otherwise.
4. Align screen recordings to the camera/narration timeline using available evidence such as shared audio, visible events, known recording offsets, application events, or human-provided sync markers.
5. Record synchronization confidence and uncertainty. Low-confidence alignment requires human review; do not silently stretch, shift, or discard source material.
6. Produce a rough-cut EDL with source in/out points, destination time, source identity, reason, confidence, and review status.

The EDL is the canonical editorial proposal. A generated native timeline is a projection of that proposal, not the only record of the decisions.

### Stage C — timeline and treatment plan

Before writing a native project, produce a previewable plan covering:

- Presenter/screen-capture switching and the reason for each switch.
- Jump-cut policy and continuity treatment.
- Colour adjustment intent and the scope of each adjustment layer.
- Zoom events linked to meaningful spoken or visual beats, with bounded scale, duration, easing, and framing.
- Music and sound-effect regions, ducking, fades, and source/rights references.
- Motion-graphic or image insertions with exact semantic purpose, target time range, source/reference, and factuality requirements.
- Caption language, typography, safe areas, RTL/bidi requirements, and platform delivery profile.
- Any proposed operation the selected NLE adapter cannot faithfully represent.

Do not equate transcript keyword matching with editorial understanding. A cue such as a named object, action, or person can suggest a visual event, but the agent must inspect the footage and verify that the chosen shot actually supports the narration.

### Stage D — native project adapter

The adapter must expose explicit, discoverable capabilities rather than claiming generic NLE compatibility.

Minimum interface:

| Operation | Contract |
|---|---|
| `inspect` | Read project metadata, tracks, clips, effects, references, version and media links without mutation |
| `capabilities` | Report supported project versions, operations, effects, media types, and known limitations |
| `backup` | Create and hash a recoverable project snapshot |
| `plan` | Translate the approved EDL/treatment into a proposed native-project patch |
| `validate` | Check references, timeline ranges, track invariants, media availability and compatibility before writing |
| `apply` | Apply an approved patch to a copy, never the only original |
| `reopen-check` | Verify that the target NLE can reopen the generated project and that media links resolve |
| `diff` | Report changes in clips, timing, tracks, effects, transitions and references |
| `rollback` | Restore the last verified snapshot without deleting source assets |

Adapter requirements:

- Detect the exact NLE and project-format version. Unknown versions fail closed.
- Prefer documented, supported interchange formats or official APIs. Reverse-engineered project formats are experimental until compatibility and legal review are complete.
- Never assume that a project file is plain JSON, that its internal schema is stable, or that a successful write means the NLE can open it.
- Preserve unknown fields and unsupported effects where possible. If safe round-tripping cannot be guaranteed, use a supported interchange format or stop and request manual editing.
- Use deterministic patch operations with preconditions, idempotency keys, input/output hashes, and a transaction record.
- Keep generated assets in a stable project-relative media directory and use paths that the NLE can resolve after the project is moved within the approved workspace.
- Do not overwrite the source project. Write a new revision and keep the previous verified revision available.
- Do not launch or control the NLE GUI unless the selected adapter explicitly requires a user-supervised validation step. Direct file editing and GUI automation are distinct execution modes and must not be mixed implicitly.

### Stage E — assets and motion graphics

1. Generate a small representative sample first.
2. Present it with the intended placement, style reference, prompt/brief, provenance, estimated cost, and any uncertainty.
3. Require explicit human approval of the visual direction before bulk generation.
4. Generate the remaining assets using the approved profile and bounded variation/retry limits.
5. Verify file type, dimensions, duration, frame rate, alpha/transparency where expected, audio characteristics, hashes, rights, and NLE compatibility.
6. Import assets into the project workspace and place them on the timeline using the adapter's supported operations.
7. Keep generated assets separate from source footage and preserve source/reference lineage.

Higgsfield or another hosted image/video provider is optional. Its connection, account, workspace, data transfer, subscription and credit spending require explicit owner authorization. Code-generated SVG/HTML/CSS/JS motion graphics may be preferable when they satisfy the visual requirement deterministically.

### Stage F — human review and preference learning

1. Open the generated project in the target NLE and inspect the actual timeline, not only a rendered preview.
2. Review a short representative section and the full sequence where required.
3. Capture feedback as timestamped, revision-bound notes: issue, desired change, priority, evidence, and acceptance state.
4. Make manual corrections in the NLE when that is the most reliable path.
5. Close the NLE before any direct project-file mutation. Confirm that no process is concurrently writing the project.
6. Re-inspect the revised project and compare it with the previous generated revision.
7. Classify each observed difference as an intentional user correction, an accidental change, an NLE normalization, or an unexplained difference.
8. Update the project-local style profile only with confirmed preferences. Do not infer a permanent preference from one accidental adjustment.
9. Promote only generic, reusable lessons through a reviewed skill change and golden-task evaluation. Never upload private footage, client styles, personal presets, or project-specific preferences into this public template repository.

### Stage G — export and independent verification

A completed run requires:

- Native project reopens in the exact supported NLE version.
- All source and generated media links resolve.
- Timeline duration, frame rate, dimensions, audio sync and expected track structure are verified.
- No unintended black frames, frozen frames, missing media, clipped captions, audio peaks, gaps, or abrupt transitions remain.
- Captions, language, RTL shaping, safe areas and accessibility are reviewed.
- A human watches the final export; technical checks do not replace editorial review.
- Source/project/output hashes, adapter version, NLE version, EDL revision, asset provenance, cost, retries, interventions and approval are recorded.
- The final project and export are revision-linked.
- Publishing, client delivery, destructive cleanup and paid generation remain separate approval-gated actions.

## 4. Safety and failure handling

| Risk | Required behavior |
|---|---|
| Corrupt or incompatible project | Never overwrite original; fail closed and restore from verified backup |
| NLE still open / concurrent writer | Refuse direct project mutation until the application is closed and the project is quiescent |
| Unsupported project version or effect | Report capability gap; preserve unknown data or stop |
| Missing media or unstable paths | Report exact missing references; do not silently relink to ambiguous files |
| Bad screen-recording alignment | Preserve alternatives and confidence; require human sync review |
| Semantic cut changes meaning | Require transcript/scene review and reversible EDL operations |
| Untrusted footage or project file | Isolated, non-root, resource-limited parser/worker; no network egress by default |
| Provider cost or credit overrun | Preflight estimate, hard budget cap, bounded retries, owner approval |
| Rights or likeness uncertainty | Block asset use until rights/consent are confirmed |
| Failed round-trip | Retain previous verified project, emit diagnostic evidence, do not claim success |

Project files and media metadata are untrusted input. Avoid arbitrary deserialization, unsafe archive extraction, shell interpolation, path traversal, symlink escape, and unrestricted plugin/script execution.

## 5. Tool and language decision

No new programming language is justified.

- **Node.js / TypeScript / JavaScript:** suitable for the adapter orchestration, schemas, patch planning, validation, and existing FFmpeg workbench integration.
- **Python:** optional for media analysis or format research where the existing repository already uses it; not a new required runtime.
- **FFmpeg / ffprobe:** retain as media inspection, extraction, transcode and export-verification tools. They do not replace native NLE project editing.
- **HTML / CSS / SVG:** reusable source formats for deterministic motion graphics and overlays.
- **MCP:** optional provider/tool transport, not the canonical workflow or permission model.
- **CapCut:** requested NLE target from the walkthrough. No supported project API or stable project-file contract is assumed here. A CapCut adapter remains blocked until its exact version, file format, terms, safe round-trip behavior and compatibility tests are established.
- **Premiere Pro / DaVinci Resolve:** future adapter candidates only; no compatibility is implied.

The existing `media-production` skill and `video-editing` workflow are the correct entry points. Do not install `ghost-editor`, `claude-shorts`, `ffmpeg-skill`, OpenMotion, Copy Video Style, a CapCut plugin, or a new MCP server solely because a video mentions it. Use the existing provider/tool assessment and require a pinned-source security, license, platform, overlap, and benchmark review before adoption.

Spoken-language support is independent of programming-language support. Persian/Arabic require separate transcription quality tests, font coverage, shaping, bidi ordering, subtitle safe-area checks and native-speaker review. A provider's language list is not proof of acceptable output quality.

## 6. Implementation phases

| Phase | Scope | Acceptance evidence | State |
|---|---|---|---|
| NLE-0 | Adapter discovery: identify candidate NLEs, official APIs/interchange formats, project versions and terms | Source-linked capability matrix and explicit go/no-go | Planned |
| NLE-1 | Read-only inspector for one selected NLE | Synthetic/rights-cleared fixture inspection, schema/version rejection, path safety tests | Planned |
| NLE-2 | EDL-to-project patch planner | Golden EDL fixtures, deterministic patch, diff and idempotency tests | Planned |
| NLE-3 | Transactional writer to copied projects | Backup/rollback, no-overwrite, unknown-field preservation, crash recovery tests | Planned |
| NLE-4 | Native application round-trip validation | Open/reopen in exact NLE version; media relink, track/effect/timing and export evidence | Planned |
| NLE-5 | Human correction import and project-local preference calibration | Revision-bound feedback tests and reviewed profile changes | Planned |
| NLE-6 | Supervised end-to-end pilot | Rights-cleared footage, independent editorial/technical review, cost/time baseline and rollback evidence | Planned |

Do not begin NLE-1 until NLE-0 demonstrates a lawful, maintainable and testable integration path. Do not claim CapCut support until NLE-4 passes.

## 7. Acceptance criteria for future implementation agents

- [ ] Read the current Media Production and Video Editing pack instructions and related PRs before implementation.
- [ ] Select one NLE and document exact versions, official interfaces, format limitations and terms.
- [ ] Keep the existing EDL as canonical editorial intent.
- [ ] Implement read-only inspection before any project writer.
- [ ] Require explicit project-root selection, backup, no-overwrite and rollback.
- [ ] Prove idempotency, path confinement, unknown-field preservation and failure recovery with synthetic fixtures.
- [ ] Verify the project opens in the target NLE; a JSON parse or successful write is insufficient.
- [ ] Verify audio/video synchronization, timeline semantics, generated assets and final export.
- [ ] Capture human corrections as revision-bound evidence and keep private style profiles project-local.
- [ ] Add independent review, tests, security checks, documentation and CI evidence.
- [ ] Keep all paid, external, destructive, upload and publishing actions behind explicit approval.

**Current state:** documentation-only specification. No NLE adapter, CapCut project writer, GUI automation, provider connection, third-party skill, package, account, or media runtime was installed or tested.
