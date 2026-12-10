# YouTube Long-Form Content Production Workflow

**Status:** implementation-ready workflow specification; documentation only  
**Owner:** Media Production, composed with Personal Visibility and Engineering OS  
**Scope:** research-led, original YouTube long-form production from audience discovery through supervised publishing and analytics  
**Runtime status:** no YouTube account, external service, provider, skill, MCP server, or publishing adapter is installed or enabled by this document.

## 1. Purpose and design decision

Define a reusable workflow for AI-assisted YouTube channels without creating a second media pipeline, social scheduler, task board, model router, analytics store, or publishing system.

Compose existing owners:

- **Personal Visibility** owns audience positioning, content research, creator voice, editorial review, distribution planning and performance learning.
- **Media Production** owns production briefs, asset provenance, narration, storyboards, editing, rendering, media QA and production evidence.
- **Video Editing** owns content/style/delivery classification, reference-derived editing profiles, EDL and the bounded FFmpeg workbench.
- **Engineering OS** owns tasks, dependencies, approvals, ownership and evidence state.
- **AI Coding Hub / provider adapters** own execution sessions, model selection, credentials and tool policy.
- **Project Brain** owns channel-specific strategy, audience research, style references, private assets and analytics. The generic repository stores only reusable instructions, schemas, sanitized examples and validators.

This is a provider-neutral production playbook, not a promise of viral growth, a one-click automation product, or an instruction to copy another creator.

## 1.1 Install the reusable capabilities

For the complete workflow, install the existing packs together in the target project:

    python3 installer/manage.py plan /path/to/project media-production personal-visibility video-editing
    python3 installer/manage.py install /path/to/project media-production personal-visibility video-editing --apply

Install the corresponding skills through the existing Skills CLI when the target agent host supports it:

    npx skills add Sohrabnazari/ai --skill media-production -y -a claude-code
    npx skills add Sohrabnazari/ai --skill personal-visibility-agency -y -a claude-code
    npx skills add Sohrabnazari/ai --skill video-editing-workflow -y -a claude-code

Review the installer plan and target-project conflicts before applying. Pack/skill installation only makes the reusable guidance available; it does not connect YouTube, VidIQ, TubeBuddy, Gemini, TTS, or publishing accounts, and it does not enable scheduled/background execution.

## 2. Source transcript: useful workflow and corrections

The supplied video demonstrates this sequence:

1. Find topics in a niche using keyword/research tools.
2. Prefer high-performing videos from relatively small channels as potential outliers.
3. Use an LLM to develop a retention-oriented script.
4. Separate narration text from timestamps/subtitles when needed.
5. Generate voiceover with a text-to-speech provider.
6. Generate or edit footage against the narration using an AI editing service.
7. Prepare a thumbnail, title, description, category, tags and language settings.
8. Upload privately or unlisted, inspect processing/localization, then publish.
9. Review impressions, traffic sources, CTR, average view duration and watch hours.

The following claims must **not** become fixed automation rules:

- A new channel is not guaranteed impressions, viral reach, monetization or revenue in a fixed number of days.
- A high view count on a small channel is a discovery signal, not causal proof that the topic alone caused the result. Check channel baseline, format, age, seasonality, external promotion, audience fit and available retention/CTR evidence.
- Fixed thresholds such as 500,000 views or fewer than 10,000 subscribers are examples from one operator's research process, not universal filters. Use configurable filters and channel-relative scoring.
- A 12-minute video with 5 minutes average view duration and 50,000 views yields about 4,167 gross watch hours by arithmetic (50,000 × 5 ÷ 60). This is not a guarantee of 4,000 **qualified public watch hours** for YPP. Eligibility depends on YouTube's current definitions, public status, eligible formats, time window, region and channel review.
- Unlisted/private long-form watch time does not count toward the 4,000 qualified public watch-hour threshold. Unlisted upload is useful for review, not a reach hack.
- YouTube states that title, thumbnail and description are more important for discovery than tags; tags mainly help with common misspellings. Do not keyword-stuff descriptions or tags.
- YouTube states that changing an unlisted video to public does not itself hurt performance. There is no supported claim that delaying publication until language processing finishes produces a ranking boost.
- Language metadata, translated titles/descriptions, captions and audio tracks can improve accessibility and help viewers find content in their language. They do not guarantee distribution in a particular country.
- Monetization eligibility is not automatic approval. YouTube reviews channels against its current policies after the eligibility threshold is met.

Authoritative references (re-check before implementing platform-specific behavior):

- [YouTube Partner Program eligibility and qualified watch hours](https://support.google.com/youtube/answer/72851)
- [YouTube performance FAQ: titles, thumbnails, tags and unlisted-to-public behavior](https://support.google.com/youtube/answer/141805)
- [YouTube video tags guidance](https://support.google.com/youtube/answer/146402)
- [Set the original language of a video](https://support.google.com/youtube/answer/6304325)
- [Translate video titles and descriptions](https://support.google.com/youtube/answer/6289575)
- [YouTube upload checks and visibility](https://support.google.com/youtube/answer/57407)
- [YouTube Data API video resource and localizations](https://developers.google.com/youtube/data/reference/rest/v3/videos)
- [YouTube Data API video upload](https://developers.google.com/youtube/v3/guides/implementation/videos)

These links are operational references, not hard-coded policy snapshots. Platform rules and API capabilities must be revalidated during implementation.

## 3. End-to-end workflow

### Stage A — Channel brief and audience model

Create or update a project-local channel brief:

- Channel purpose, niche, target audience and viewer problem.
- Primary language, secondary/localization languages and accessibility needs.
- Content pillars, formats, episode length range and publishing capacity.
- Originality boundaries, prohibited topics/claims and editorial standards.
- Channel baseline and success metrics, with definitions and reporting windows.
- Available budget, production time, tools and approval owners.

Do not infer the audience or voice from one viral competitor. Use audience evidence, channel analytics where authorized, viewer questions and a documented hypothesis.

### Stage B — Topic discovery and outlier analysis

Collect candidate videos from public sources or authorized tools. For every candidate, preserve:

- URL/video ID, channel, publication date, capture date and source.
- Views, subscribers and available engagement/age metadata.
- Video length, format, topic, title/thumbnail observations and language.
- Whether the data is observed, calculated, inferred or unavailable.

Rank candidates with a configurable score, not a single raw-view threshold. Suggested dimensions:

- **Relative performance:** views compared with the channel's own recent comparable uploads.
- **Audience scale:** views relative to subscriber count, treated as a noisy ratio.
- **Velocity:** views per elapsed day, with age and data-capture time recorded.
- **Repeatability:** whether multiple independent small/medium channels show the pattern.
- **Audience fit:** alignment with the target channel and viewer problem.
- **Evidence quality:** availability of transcript, sources, retention or CTR evidence.
- **Production feasibility and rights risk.**

The system must label sample size, uncertainty, missing fields and possible confounders. Do not claim causation from views/subscriber ratios.

**Output:** ranked topic hypotheses with evidence, not copied video concepts.

### Stage C — Original editorial brief

For a selected topic, create a brief with:

- Viewer promise and intended audience.
- Distinctive angle and why the channel can add value.
- Primary sources and a claim ledger.
- Narrative arc, key questions and planned evidence reveals.
- Target duration and pacing range.
- Sensitivity, defamation, privacy, safety and copyright risks.
- Intended CTA and packaging hypothesis.

Use competitors to understand audience demand and broad format conventions only. Never copy scripts, distinctive narration, thumbnails, footage, branding or a creator's recognizable style. Do not fabricate facts, quotations, witnesses, documents, events or first-person experiences.

For true-crime, history and documentary subjects, require primary/credible sources, corroboration for consequential claims, careful attribution, contextual uncertainty, and review for privacy, defamation and gratuitous graphic detail.

### Stage D — Script and retention design

Generate a structured script before producing narration. It should include:

- Cold open / viewer promise.
- Context needed to understand the story.
- Section-by-section narrative progression.
- Open questions and payoff points, with no misleading cliffhangers.
- Evidence, citations and source notes for factual claims.
- Transitions that explain why the next section matters.
- Conclusion and proportionate CTA.

Retention is an editorial quality objective, not a target achieved by withholding information. Avoid padding, repeated hooks, artificial urgency and unsupported claims.

Store two linked representations:

1. **Editorial script:** sections, speaker intent, source references, pronunciation notes and editorial comments.
2. **Narration script:** clean spoken text, preserving paragraph/segment IDs and source-time or estimated timing references.

The narration-only representation must remain traceable to the approved editorial script. Any material edit invalidates downstream voiceover, storyboard and publication approvals.

### Stage E — Voice and narration production

Select TTS/voice services through a provider-neutral capability profile. Evaluate:

- Language, locale and dialect quality.
- Pronunciation, names, dates, numbers and acronym handling.
- Naturalness, pacing, emphasis, pauses and emotional range.
- Long-form consistency, speaker identity and chunk-boundary continuity.
- Commercial usage rights, voice/model terms, retention and privacy.
- Cost, latency, limits, export format and reproducibility.

Do not hard-code a model alias or assume the model/version shown in a video remains available. Record exact provider, model/version, voice identifier, settings, generation date, script revision, output hash and license/consent evidence.

Voice cloning requires explicit permission from the voice owner. Use a short pronunciation/voice pilot before generating the full narration. Human-review the complete audio before editing.

### Stage F — Storyboard, footage research and editing

Reuse the existing Media Production and Video Editing workflow:

1. Align narration segments to a timestamped beat map.
2. Define scene intent, visual evidence, asset type, duration and transition.
3. Search only for assets whose rights and permitted use can be established.
4. Match candidate footage to narration meaning; preserve source URL, license, attribution and timestamp where applicable.
5. Generate an editable EDL or equivalent timeline contract.
6. Render through the selected existing renderer/workbench.
7. Compare rendered frames/audio with the approved storyboard and narration.

Use footage that illustrates the spoken claim. Do not use unrelated sensational imagery or misleading archival material. AI-generated visuals must not be presented as documentary evidence. Label reconstructions and illustrative scenes where a reasonable viewer could mistake them for authentic footage.

Reuse:

- Existing Media Production creative motion-design workflow.
- Video Editing taxonomy, request/profile/EDL contracts and workbench when installed.
- Existing Node.js + FFmpeg execution profile for deterministic inspection/render tasks.

Do not add another orchestrator, renderer, media index, transcription service or task store for this workflow.

### Stage G — Packaging and metadata

Create a packaging brief with several original title/thumbnail hypotheses. Evaluate each for:

- Accuracy to the actual video.
- Viewer clarity and relevance.
- Distinctiveness without deception.
- Legibility at small sizes and platform-safe composition.
- Consistency with channel identity and accessibility.

Prepare:

- Title and thumbnail brief.
- Description with a concise summary, useful context and source/credit disclosures.
- Chapters/timestamps when appropriate.
- Category and audience settings.
- A small set of relevant tags, especially common misspellings where useful.
- Original language, caption language, translated title/description and available audio-track plan.
- Required synthetic/altered-content, sponsorship, paid-promotion and other platform disclosures where applicable.

Do not add keyword stuffing, unrelated hashtags, misleading metadata or unsupported claims. Metadata should describe the video, not attempt to manipulate the platform.

### Stage H — Upload, processing and publication gate

Uploading and publishing are separate actions.

Before upload, verify the final media file, title, description, thumbnail, language, captions, category, audience settings, rights evidence, disclosures and destination channel.

For an authorized YouTube integration:

- Use least-privilege OAuth scopes and store credentials only in the approved secret store.
- Upload with an explicitly chosen privacy status; never rely on an API default.
- Record upload ID/video ID, revision hashes, metadata revision and returned processing state.
- Poll processing only within bounded retry/time budgets.
- Check copyright/eligibility signals, captions, thumbnail, audio/video sync and localization.
- Keep the item private/unlisted for review when appropriate; this is a QA choice, not a ranking tactic.
- Require explicit approval bound to the exact media hash, metadata hash, destination channel, privacy state and scheduled time before any public release or schedule change.

The official API documents privacy status, publish time, language/localization fields and upload behavior. An integration must follow current API documentation and quota rules. No live upload or publishing adapter is included here.

### Stage I — Analytics and controlled learning

Capture authorized analytics snapshots with:

- Video ID and immutable published revision.
- Metric name, definition, unit, source, capture time, timezone and reporting window.
- Impressions, CTR, views, traffic sources, average view duration, average percentage viewed, watch time, retention curve and subscribers gained where available.
- Content format, topic, title/thumbnail variant, language and publication context.

Compare like with like: similar duration, format, audience, channel maturity and reporting window. Preserve small sample sizes and uncertainty. Separate correlation from causation.

Use analytics to propose one or a small number of controlled experiments. Change one meaningful variable at a time where feasible. Do not automatically rewrite channel strategy, creator voice or editorial safety policy from a single video's result.

## 4. Agent responsibilities

Compose the existing agents/skills rather than requiring a permanent multi-agent team for every upload.

| Responsibility | Canonical owner / skill | Output |
|---|---|---|
| Audience and channel strategy | Personal Visibility / Brand Strategist | Channel brief and audience hypotheses |
| Topic research | Personal Visibility / Content Researcher | Evidence-backed candidate set |
| Outlier analysis | YouTube research workflow; optional research tooling in PR #345 | Relative-performance report |
| Editorial planning and script | Personal Visibility / Content Creator | Brief and versioned script |
| Fact-check and sensitivity review | Personal Visibility / Editor and Fact Checker | Claim ledger and review findings |
| Narration and media production | Media Production | Voiceover, storyboard, asset ledger |
| Editing and render QA | Video Editing / Media Production | EDL, render and verification evidence |
| Packaging and localization | Content Creator + Media Production | Metadata and language assets |
| Publishing | Authorized platform adapter + human approver | Exact-payload approval and publish record |
| Analytics | Personal Visibility / Distribution and Analytics | Metric snapshots and experiment proposals |

A coordinator may delegate bounded tasks, but Engineering OS remains the source of truth for task state, approvals and evidence. Parallelize research or asset discovery only when ownership and inputs are independent. Do not parallelize edits to the same script, EDL or final media artifact without an explicit merge/revision owner.

## 5. Tool and language support assessment

### Existing reusable foundations

| Tool / technology | Decision | Reason |
|---|---|---|
| Claude and other compatible LLMs | Reuse provider adapters | Script/research capability is not tied to one model |
| Gemini / Google AI Studio TTS | Optional provider candidate | Validate current model availability, supported languages, voice quality, terms and export behavior before selection |
| VidIQ / TubeBuddy / 1of10 | Optional research integrations | Useful candidate data sources; not required and no account/API integration is assumed |
| Cutly.io | Unverified optional editor candidate | Do not install or rely on it until current product, rights, privacy, export and quality behavior are evaluated |
| Node.js + FFmpeg/ffprobe | Reuse existing execution profile | Deterministic media inspection, validation and rendering baseline |
| OpenMontage / HyperFrames / VoiceStudio | Reuse existing optional assessments | Existing Media Production candidates; no additional pipeline is justified |
| YouTube Studio / YouTube Data API | Future publishing/analytics adapters | Official platform path; requires user-authorized OAuth, scope review, quota and approval gates |

No third-party skill, plugin, MCP server, account, API credential or application is installed by this specification. Tool adoption must follow the existing third-party capability policy and media provider/license assessment.

### Language and format support

Do not confuse the language used to implement the workflow with the spoken language of a video.

- **Implementation/runtime:** reuse existing Node.js/JavaScript/TypeScript and FFmpeg profile. No new programming language is justified.
- **Interchange formats:** use Markdown for briefs/scripts, JSON for validated contracts, CSV only for simple tabular research exports, SRT/VTT for captions, and the existing EDL contract for editing.
- **Content languages:** make source language, narration locale, caption languages, translated metadata and dubbing tracks explicit per project. Never claim language support solely because a provider lists a language; require a golden sample reviewed by a fluent speaker.
- **RTL:** where Persian, Arabic or other RTL languages are selected, test script direction, punctuation, mixed Latin/numeric text, subtitle rendering, fonts, line wrapping and thumbnail typography.
- **Accessibility:** validate caption timing, speaker labels where appropriate, readable contrast and meaningful audio/visual information.

Maintain a project-local language capability matrix with provider/model/version, locale, tested sample, reviewer, quality result, known defects and date. The matrix is evidence, not a hard-coded global promise.

## 6. Project artifacts and data ownership

Recommended project-local structure (illustrative; install only through a future reviewed pack mapping):

    .ai/content/
      channel-brief.md
      strategy/
      research/
        candidates/
        outlier-reports/
      episodes/
        <episode-id>/
          brief.md
          sources.json
          claims.json
          script.editorial.md
          script.narration.md
          voiceover/
          storyboard.json
          assets.json
          edit-list.json
          packaging/
            title-tests.json
            thumbnail-brief.md
            metadata.json
            localization/
          qa/
          publish-record.json
          analytics/
          experiments/

Private footage, generated audio/video, account identifiers, OAuth material, analytics exports and channel-specific preferences must not enter this public repository. Keep source records and artifact hashes; apply project-specific retention and access controls.

## 7. Implementation roadmap

All items below are **planned** until code, tests and runtime evidence exist.

| ID | Phase | Deliverable | Acceptance evidence |
|---|---|---|---|
| YT-1 | Channel and editorial brief | Project-local channel/episode templates | Valid examples, ownership and privacy review |
| YT-2 | Research and outlier analysis | Provider-neutral candidate contract and channel-relative scoring report | Synthetic cases for small/large channels, age bias, missing data and confounders |
| YT-3 | Script and claim ledger | Long-form documentary script template and source/claim traceability | Golden scripts; factuality and originality review |
| YT-4 | Voice production | TTS capability profile and narration QA checklist | Language-specific golden samples, rights and cost evidence |
| YT-5 | Storyboard and edit handoff | Narration segment to scene/EDL mapping | Reuse Video Editing contracts; no duplicate renderer |
| YT-6 | Packaging and localization | Metadata/thumbnail/localization templates | Platform policy validation, RTL and language review |
| YT-7 | Supervised upload and publish | Optional YouTube adapter contract | Mock-only tests, least-privilege scopes, exact-payload approval and failure recovery |
| YT-8 | Analytics learning loop | Versioned metrics and experiment report | Metric provenance, comparable windows, sample floors and no automatic policy changes |

### Dependencies and risks

- YT-2 may reuse research tooling proposed in PR #345; reconcile its merge/runtime status before adding an ingest implementation.
- YT-4 depends on current provider language/model capability evidence and voice/media rights.
- YT-5 depends on the existing Video Editing EDL/workbench; PR #343 remains a separate open draft and is not assumed merged.
- YT-7 requires YouTube API compliance, OAuth review, quota handling, privacy and approval contracts. Do not enable public publishing in the first implementation.
- YT-8 depends on authorized analytics access and stable metric definitions.
- Copyright, privacy, defamation, synthetic-media disclosure, platform policy and monetization policy can block release even when technical checks pass.

### Rollback and failure handling

- Keep source media and prior approved revisions immutable.
- Write generated artifacts to a new revision directory; never overwrite approved outputs.
- On provider failure, preserve inputs/checkpoints and mark the stage blocked; do not silently switch to a provider with different rights or language behavior.
- On render/QA failure, retain the previous accepted render and attach diagnostics to the failed attempt.
- On upload uncertainty, query the platform for the upload/video state before retrying to avoid duplicate publication.
- On changed media, metadata, destination or schedule, invalidate the old publication approval.
- Publishing rollback means taking the approved corrective action through the platform (for example, revert metadata or change visibility) with explicit human authorization; do not delete content automatically.

## 8. Acceptance criteria for a future implementation

- [ ] Uses Personal Visibility, Media Production, Video Editing and Engineering OS owners; no duplicate orchestrator, task store, analytics database or renderer.
- [ ] Produces a source-linked channel brief and ranked topic hypotheses with uncertainty.
- [ ] Distinguishes observed metrics from derived scores and unsupported assumptions.
- [ ] Generates an original, source-traceable script and a linked narration-only version.
- [ ] Requires factual, editorial, rights and sensitivity review before voice/render.
- [ ] Records exact TTS provider/model/voice/version, locale, rights and output hashes.
- [ ] Maps narration to storyboard/EDL and reuses the existing rendering path.
- [ ] Validates title/thumbnail accuracy, description, metadata, captions and localization.
- [ ] Treats unlisted/private as review states, not growth hacks or qualified public watch time.
- [ ] Requires exact-revision human approval for public release and all external writes.
- [ ] Captures analytics with source, definition, timezone and reporting window.
- [ ] Includes synthetic fixtures, golden tasks, provider mock tests, independent review and a supervised real-world pilot.
- [ ] Keeps private account data, assets, credentials and runtime records out of the generic repository.

## 9. Future-agent implementation instructions

Before implementation:

1. Read ARCHITECTURE.md, core/instructions/AGENTS.md, this workflow, the Personal Visibility pack, Media Production pack, Video Editing roadmap and third-party adoption policy.
2. Inspect current main, active branches, PRs and issues. In particular reconcile PRs #343, #345 and #362; do not assume any open draft is merged or current.
3. Inspect YouTube's current official policies/API docs and each candidate provider's current product, license, language and security documentation.
4. Map every proposed file, schema, skill, tool and integration to its existing owner. Prove that a new artifact closes a documented gap.
5. Write an implementation plan with owned files, dependencies, risk, acceptance criteria, rollback and test evidence before changing code.
6. Implement one phase at a time. Start with offline templates/scoring and synthetic fixtures; keep external publishing disabled.
7. Use mock adapters before authorized read-only integration. Do not request OAuth scopes or store credentials until the user approves the integration design.
8. Run relevant validators, tests, security checks and independent review. Report unrun provider/API/real-channel tests explicitly.
9. Open a focused PR. Never merge, publish, spend money or connect an account without explicit authorization.

**Completion rule:** documentation, schemas, mocks, successful synthetic tests, provider connection, real-channel pilot and public publishing are separate states. Never report the workflow as implemented or successful merely because the documentation or a draft PR exists.
