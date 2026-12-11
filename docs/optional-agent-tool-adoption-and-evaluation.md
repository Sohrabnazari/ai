# Optional Agent Tool Adoption and Evaluation

**Status:** proposed adoption specification; no new runtime integration is implemented by this document.  
**Audience:** engineering owner, architect, frontend agents, media agents, investigation agents, security reviewer, and future integration implementers.  
**Purpose:** evaluate HyperFrames, Hallmark, REA, and VoiceStudio as optional capabilities without creating duplicate orchestrators, renderers, skill registries, design systems, or provider routers.

## 1. Decision summary

| Project | Capability | Current repository state | Proposed decision |
|---|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML/CSS/JavaScript composition and deterministic frame-accurate video rendering | Already documented in the merged Media Production pack (PR #36); renderer adapter remains unimplemented | Keep optional. Run a compatibility benchmark against the existing EDL and FFmpeg workbench before implementing an adapter. |
| [Hallmark](https://github.com/Nutlope/hallmark) | Frontend design skill, theme direction, browser-based design linting, audit and explicit redesign | No adoption contract found in this repository audit | Evaluate as an optional project-scoped design skill. Do not make it the canonical design system or automatic redesign authority. |
| [REA](https://github.com/morluto/rea) | Local, evidence-oriented reverse engineering through agent tools, MCP and CLI | No adoption contract found in this repository audit | Evaluate as an opt-in investigation tool for software and systems the operator owns or is authorized to analyze. |
| [VoiceStudio](https://github.com/debpalash/VoiceStudio) | Local voice generation, voice design, dubbing, transcription and automation interfaces | Already documented in the merged Media Production pack (PR #36); voice adapter remains unimplemented | Keep optional. Evaluate model licensing, language quality, hardware requirements and adapter compatibility before use. |

This is a documentation and evaluation plan, not an installation request. It does not authorize global skill installation, local model downloads, MCP registration, paid generation, binary analysis, or changes to a target application's design.

### Existing work to reuse

- **PR #36 (merged):** established the Media Production pack and the complementary roles of OpenMontage, HyperFrames and VoiceStudio. The current pack correctly states that HyperFrames and VoiceStudio adapters are not implemented.
- **PR #278 (merged):** provides outcome-first visual feedback and contextual review foundations.
- **PR #343 (open):** owns video classification, reference profiles, EDL contracts and the bounded FFmpeg workbench. Treat its current state as proposed until merged.
- **PR #362 (open):** extends creative motion design, reference reconstruction, visual critique and style replication. Reuse it; do not create another media-design workflow.
- **PR #368 (open):** specifies an optional hosted ElevenCreative adapter. VoiceStudio must remain a separate local-engine candidate, not a competing provider router.
- **PR #369 and #370 (open):** specify long-form clipping and native NLE project round-tripping. Preserve their existing ownership.
- **PR #371 (open):** adds reusable editing-style recipes. Do not duplicate those recipes here.

The frontend evaluation should extend the existing frontend workflow and design-first playbook. It must not override a target project's design tokens, component library, accessibility policy, localization rules, or established interaction patterns.

## 2. Architecture and ownership

These projects are tools/capability providers, not new agents or platform control planes.

| Concern | Existing owner | Boundary for these tools |
|---|---|---|
| User intent, task identity, dependencies and status | Engineering OS | Tools do not create a parallel task store. |
| Session, provider routing, MCP policy, budget and audit | AI Coding Hub | Tool-specific adapters are discovered and authorized through existing integration policy. |
| Shared reusable instructions and evaluation contracts | Global Brain / this repository | Store generic guidance, schemas and synthetic fixtures only. |
| Project-specific design system, source code, media, recordings and artifacts | Target project repository / Project Brain | Keep private media, design references, local preferences and generated output in the project. |
| Isolated execution and worktrees | Existing worker and worktree contracts | Tool processes run with least privilege, bounded resources and explicit workspace scope. |
| Human approval | Project owner / existing approval workflow | Required for global installation, permissions, paid operations, redesigns, external uploads, publication and destructive changes. |

Do not add a second orchestrator, renderer framework, design-system registry, voice provider router, task ledger, memory store, or general-purpose reverse-engineering agent.

### Capability identifiers (proposed labels, not registered action tags)

- `frontend.design.hallmark`
- `investigation.reverse-engineering.rea`
- `media.renderer.hyperframes`
- `media.voice.voicestudio`

These labels are documentation-only. Add them to the action-tag or capability registry only after a measured pilot demonstrates a stable, distinct capability and a useful routing rule.

## 3. Capability contracts and compatibility boundaries

### 3.1 HyperFrames — optional renderer adapter

**Upstream:** [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes)  
**Upstream license:** Apache-2.0 (verify the pinned revision and included dependencies at adoption time).  
**Documented role:** HTML, CSS, JavaScript, media and seekable animations rendered into deterministic, frame-accurate video. The upstream project supplies a CLI and agent skills; its documented baseline includes Node.js 22.19+ and FFmpeg.

**Compatibility contract**

1. Keep the existing machine-readable EDL as the canonical editorial intent. HyperFrames is an output adapter, not a new source of truth.
2. Map only explicitly supported EDL operations. Reject unsupported transitions, effects, timing modes, codecs or animation behaviors rather than silently approximating them.
3. Keep OpenMontage's pipeline ownership and existing FFmpeg workbench. HyperFrames is selected only for compositions where HTML/CSS/JS authoring or its renderer demonstrates measurable value.
4. Use the same approved source assets, rights metadata, captions, timing, delivery profile and project workspace as the existing media workflow.
5. Record pinned CLI/package versions, runtime/browser/FFmpeg versions, render configuration, source hashes, output hash, frame count, dimensions, frame rate, duration and audio-stream verification.
6. Render a short preview first. Full rendering requires the normal budget and approval gates.
7. Keep cloud rendering, sharing, account sign-in and paid services disabled unless explicitly approved.

**Do not** add a second media orchestrator, silently convert an EDL into a lossy format, or claim deterministic output across unpinned browsers, fonts, codecs or operating systems.

### 3.2 Hallmark — optional frontend design skill

**Upstream:** [Nutlope/hallmark](https://github.com/Nutlope/hallmark)  
**Upstream license:** MIT. Photographs and other referenced assets retain their own licenses.  
**Documented role:** a design skill for Claude Code, Codex, Cursor and OpenCode. Its current README describes a 50-theme catalogue, project preflight, hero-first review, browser linting at eight widths, audit and explicitly requested redesign workflows. Browser-rendered checks require Puppeteer/Chrome; static checks are a reduced fallback.

**Compatibility contract**

1. Use only when the user asks for a new design, names Hallmark, or explicitly requests an audit, study or redesign. Do not automatically apply it to every frontend task.
2. Run project preflight first. Existing product design tokens, typography, spacing, component APIs, routing, form behavior, data contracts and accessibility requirements remain authoritative.
3. For an existing application, start with read-only audit. A redesign requires explicit approval and a scoped file list.
4. Preserve functional wiring: routes, links, headings, form fields, validation, event handlers, authorization states, loading/error/empty states and responsive behavior.
5. Treat theme selection as an optional visual direction, not permission to replace an established product design system.
6. Validate browser rendering at the upstream widths where supported, plus the target project's actual breakpoints, browsers, device classes and localization modes.
7. For RTL and Persian interfaces, add native-script typography, bidi, number/date formatting, overflow, mixed-direction input and keyboard-navigation cases. Do not infer RTL correctness from an LTR screenshot.
8. Run independent accessibility and functional checks. Hallmark's visual linter is not a substitute for WCAG evaluation, automated accessibility tests, keyboard testing or human review.

**Project-specific caution:** regulated and banking interfaces must preserve established Ant Design/component conventions, RTL behavior, permission states, data accuracy and user workflows. A visually distinctive redesign is not an improvement if it weakens consistency, comprehension, accessibility or operational safety.

**Installation policy:** prefer project-scoped installation in a disposable evaluation checkout. Do not use `-g` by default. Inspect the complete skill, scripts, hooks and dependencies before installation. Do not enable edit-time hooks in shared or regulated projects without a separate review.

### 3.3 REA — opt-in investigation adapter

**Upstream:** [morluto/rea](https://github.com/morluto/rea)  
**Upstream license:** MIT for REA-authored code; third-party analysis tools and dependencies have separate terms.  
**Documented role:** local agent-assisted inspection of native binaries, JavaScript/Electron applications, .NET assemblies, websites, Android applications, firmware, and recorded runtime/network activity. It exposes capabilities through MCP and a CLI and returns evidence and limitations.

**Compatibility contract**

1. Invoke REA only for a defined investigation question and a target the operator owns or is explicitly authorized to examine.
2. Keep investigation read-only by default. Separate observation, hypothesis, reconstruction and implementation into distinct task stages.
3. Record target identity and hash where applicable, tool/provider versions, analysis environment, commands/operations, evidence references, confidence, unknowns and limitations.
4. Treat conclusions as hypotheses until independently checked against the target's observed behavior, available source, tests or controlled fixtures.
5. Do not copy proprietary source, secrets, personal data, cryptographic keys, credentials or protected content into the Global Brain or public repository.
6. Do not upload binaries, source, runtime traces or network captures to third-party services unless the data owner explicitly approves the destination and retention policy.
7. Run untrusted targets in a disposable, isolated environment with no credentials, no unnecessary network egress, resource limits and no access to unrelated project directories.
8. Review REA's setup plan and configuration diff before approval. Its upstream setup backs up existing configuration, but that does not replace our own inspection and rollback requirements.
9. Treat Hopper, Ghidra, IDA, Kuna and other analysis engines as separate dependencies with their own license, installation, host and target-format constraints. Never bypass commercial-tool licensing.

**Prohibited uses:** unauthorized access, credential extraction, circumvention of access controls or licensing, malware deployment, exploitation of third-party systems, or reconstruction that violates legal, contractual or intellectual-property rights.

REA is an investigator's tool, not a general coding agent, exploit agent, automatic competitor-cloning system or replacement for architecture discovery.

### 3.4 VoiceStudio — optional local voice adapter

**Current upstream:** [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio). The supplied [VoiceStudio-Labs repository](https://github.com/VoiceStudio-Labs/VoiceStudio) states that active development moved back to the original repository; use it for historical downloads only.

**Licensing:** the application is AGPL-3.0. The upstream README states that the default OmniVoice weights are CC-BY-NC; other model engines and voices have their own terms. The app license does not grant commercial rights to model weights, voices, recordings or generated assets.

**Documented role:** local voice generation/design, dubbing, transcription, dictation, batch narration, and local API/MCP automation.

**Compatibility contract**

1. Define a provider-neutral voice operation contract before connecting the application: generate speech, transcribe, dub, inspect job status, cancel, and retrieve an artifact where supported.
2. Normalize inputs and outputs: language/locale, text or source media, voice/model identifier, timestamps, sample rate, channels, duration, artifact path, provenance, license/consent status and failure details.
3. Do not assume every model supports every language, voice feature, hardware backend or commercial use. Resolve the exact model and license at runtime.
4. Require documented permission for voice cloning and use of reference recordings. Do not imitate a real person's voice without their explicit authorization.
5. Keep recordings and generated audio project-scoped. Apply retention and deletion policy; never commit private audio or model caches to the generic repository.
6. The default execution profile remains cloud-first. VoiceStudio is an opt-in local adapter only when the user chooses local processing and the host has sufficient CPU/GPU, memory, storage and compatible runtime.
7. No model download, local GPU runtime, API/MCP exposure or voice generation is part of a documentation change. Each requires explicit approval and a separate preflight.
8. Verify generated audio, duration, clipping, silence, pronunciation, alignment, transcript accuracy and target-language quality before it is used in a production render.

**Commercial-use gate:** reject a commercial workflow if the selected model/weights or voice rights do not permit it, even when the desktop application itself is AGPL-licensed or offers a separate commercial application license.

## 4. Evaluation benchmarks

Use synthetic or rights-cleared fixtures. Pin tool versions and environment details. Compare against the existing baseline rather than relying on vendor claims or a single successful demo.

### 4.1 Shared benchmark record

Every run should record:

- benchmark ID, date, owner, target project class and task intent;
- source repository, commit/release, license and dependency inventory;
- host OS/architecture, runtime versions, browser/codec/driver versions where applicable;
- installation scope and exact configuration changes;
- input fixture identifiers and hashes (never private source content);
- commands/operations, duration, resource use, cost and network activity;
- expected outcomes, observed outcomes, failure modes and limitations;
- output hashes and independent verification evidence;
- reviewer decision, unresolved risks and rollback result.

Do not store secrets, account identifiers, private media, full environment dumps or proprietary target data in benchmark records.

### 4.2 HyperFrames benchmark

Use a synthetic 10–20 second video fixture with multiple scenes, timed captions, one title animation, a simple chart/shape composition and an audio track.

Compare HyperFrames with the current FFmpeg baseline and, where relevant, the existing OpenMontage rendering path.

Measure:

- EDL operation coverage and explicit rejection of unsupported operations;
- frame count, dimensions, FPS, duration and audio/video synchronization;
- visual correctness at selected timestamps and boundary frames;
- repeatability across two runs in the same pinned environment;
- render time, peak memory, CPU/GPU use and artifact size;
- preview-to-final consistency and failure/cancellation behavior.

**Proposed gate:** no adapter implementation until the same fixture renders correctly, required EDL operations are mapped without silent loss, outputs pass technical verification, and the chosen composition shows a documented benefit over the existing path.

### 4.3 Hallmark benchmark

Use at least three rights-cleared fixtures:

1. A greenfield page where a distinctive visual direction is appropriate.
2. An existing application page with a design system and functional wiring that must be preserved.
3. An RTL/localized page with mixed Persian/Latin content and real responsive states.

Compare a baseline agent build with a Hallmark-assisted build. Keep requirements and source data constant. Review screenshots in randomized order without telling reviewers which tool produced them.

Score each from 1–5:

- task clarity and information hierarchy;
- visual coherence and appropriate distinctiveness;
- design-system consistency;
- responsive behavior;
- accessibility and keyboard interaction;
- functional preservation;
- RTL and localization correctness where applicable;
- factual content integrity.

Also record lint findings, false positives/negatives, review time, remediation time and any regressions. A high visual score cannot compensate for lost behavior, broken accessibility or altered domain meaning.

**Proposed gate:** Hallmark may be recommended for a specific task class only if independent review finds a net quality improvement, all functional-preservation checks pass, and it does not conflict with the target design system. Keep it optional and project-scoped.

### 4.4 REA benchmark

Create a small authorized fixture set with known expected behavior:

- a synthetic website with a documented interaction path;
- a small Electron/JavaScript fixture with a known message or clipboard flow;
- a simple native or .NET sample only where a lawful toolchain and test environment are available.

Ask REA to trace one behavior end-to-end. Have an independent reviewer verify every key claim against the fixture, source or runtime observation.

Measure:

- proportion of expected steps correctly identified;
- evidence coverage for each claim;
- unsupported claims and false positives;
- explicit handling of unknowns and confidence;
- repeatability, runtime, resource use and setup changes;
- isolation, filesystem boundaries and network behavior.

**Proposed gate:** do not use REA for consequential investigations until evidence is traceable, unsupported conclusions are clearly labelled, authorization is recorded, and the isolated execution profile passes its security checks.

### 4.5 VoiceStudio benchmark

Use consented recordings and scripts in English and Persian. Include short/long utterances, numbers, names, abbreviations, mixed-language text, silence and punctuation.

For each exact model/engine, record:

- license and commercial-use status;
- supported language/locale and voice features;
- host requirements, model size and cold-start time;
- generation/transcription latency and real-time factor;
- intelligibility, pronunciation and naturalness from human review;
- word/timestamp alignment and dubbing duration drift;
- clipping, silence, loudness and audio format validity;
- cancellation, retry and artifact-integrity behavior.

For Persian, require native-speaker review. Do not infer support from a marketing language count or from another model in the same application.

**Proposed gate:** a model is eligible only for the specific approved use case and license. Commercial use is blocked by non-commercial model terms. Local use is blocked if resource or privacy preflight fails.

## 5. Implementation phases

| Phase | Work | Exit evidence | State |
|---|---|---|---|
| T0 — Source and license pinning | Review upstream README, exact commit/release, license, dependencies, setup scripts, permissions and update policy | Source inventory, license notes, dependency/SBOM snapshot, reviewed install plan | Planned |
| T1 — Harness compatibility | Confirm agent support, project/user installation scope, MCP/CLI interfaces and configuration ownership | Compatibility matrix for Claude Code, Codex, Cursor and other supported agents; no config collision | Planned |
| T2 — Contract mapping | Map each tool to existing Engineering OS, Hub, frontend, media or investigation contracts | Versioned operation mappings, input/output examples, failure and permission rules | Planned |
| T3 — Isolated pilots | Run the synthetic benchmark for each candidate without changing production projects | Reproducible run records, hashes, resource/cost observations, cleanup evidence | Planned |
| T4 — Independent evaluation | Review results against baseline, rights, security, quality and maintenance cost | Reviewer report, scorecard, defects, residual-risk decision | Planned |
| T5 — Optional integration | Implement only adapters that pass their specific gate; update existing owner docs and registries | Tests, adapter evidence, installation/rollback instructions and explicit opt-in | Planned |
| T6 — Operational review | Recheck upstream changes, version drift, dependency health and project feedback | Scheduled review policy, compatibility status and deprecation/rollback path | Planned |

Do not skip directly from source discovery to global installation. A failed pilot is a valid result and should leave no project configuration or dependency behind.

## 6. Acceptance criteria

The adoption work is acceptable only when all applicable criteria are met:

- [ ] The current upstream repository, maintainer, license, revision and dependencies are recorded for each tool.
- [ ] Existing repository instructions, packs, skills, architecture and related PRs are reused; no duplicate orchestrator or capability owner is added.
- [ ] HyperFrames remains an optional renderer behind the existing EDL and media pipeline.
- [ ] Hallmark remains optional and cannot silently replace project design systems or redesign existing screens.
- [ ] REA runs only for authorized targets with read-only investigation defaults, evidence provenance and isolated execution.
- [ ] VoiceStudio model/voice licensing and consent are checked independently from the application license.
- [ ] No global install, permission grant, MCP connection, model download, paid generation or external upload occurs without explicit approval.
- [ ] Each benchmark is reproducible from pinned inputs and records both positive and negative results.
- [ ] Independent reviewers verify outcomes; tool self-reports are not accepted as proof.
- [ ] Tests cover compatibility mappings, malformed inputs, unsupported operations, cancellation, path boundaries, output integrity and rollback where an adapter is implemented.
- [ ] Project-specific artifacts and private data remain in their owning project; only sanitized reusable guidance and synthetic fixtures enter this repository.
- [ ] The documentation distinguishes researched, proposed, implemented, tested and independently verified states.

## 7. Security, privacy and rollback

- Review install scripts and every configuration diff before applying them. Prefer disposable project-scoped environments for first runs.
- Pin revisions; do not auto-update skills, MCP servers, CLIs or analysis engines in production workflows without compatibility review.
- Use least-privilege filesystem access, explicit network policy, resource limits, process timeouts and cancellation.
- Treat media files, binaries, websites, runtime traces and network captures as untrusted input.
- Do not expose secrets, local credentials, unrelated project directories or private Brain data to tool processes.
- Obtain explicit approval for paid usage, cloud rendering, external uploads, voice cloning, global configuration changes, redesigns, publishing or destructive operations.
- Before installation, snapshot the relevant project configuration and record hashes. Roll back only changes made by the evaluated tool; never overwrite user edits.
- If a tool fails its benchmark, remove its project-scoped installation, restore the captured configuration, verify existing skills and workflows still load, and retain only the sanitized failure report.

## 8. Source references

- HyperFrames repository and setup: https://github.com/heygen-com/hyperframes
- HyperFrames license: https://github.com/heygen-com/hyperframes/blob/main/LICENSE
- Hallmark repository and skill: https://github.com/Nutlope/hallmark
- Hallmark license: https://github.com/Nutlope/hallmark/blob/main/LICENSE
- REA repository and setup: https://github.com/morluto/rea
- REA license: https://github.com/morluto/rea/blob/main/LICENSE
- VoiceStudio current development repository: https://github.com/debpalash/VoiceStudio
- VoiceStudio historical repository notice: https://github.com/VoiceStudio-Labs/VoiceStudio

Upstream descriptions and licenses can change. Revalidate them against the exact revision before implementation or distribution.
