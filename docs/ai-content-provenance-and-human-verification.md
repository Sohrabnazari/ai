# AI-Generated Content Provenance and Human Verification

**Status:** implementation-ready architecture guidance; documentation only  
**Snapshot:** 2026-12-03  
**Owner:** Global Brain / Agent Intelligence policy, consumed by Engineering OS and AI Coding Hub  
**Scope:** text, source code, configuration, generated files, summaries, plans, reviews and other agent-produced artifacts

## 1. Executive decision

Treat model watermarking as one optional provenance signal, not as authorship, correctness, ownership, or quality proof.

Adopt a provider-neutral **AI Content Provenance and Human Verification** policy. Extend the existing artifact/run evidence and Brain provenance contracts at their current ownership boundaries. Do not introduce a watermark detector, a second artifact ledger, a new orchestration service, a new model provider, or a language-specific watermark skill.

The engineering objective is to answer four separate questions:

1. **Origin:** Which tool/model or human process created or materially transformed this artifact?
2. **Traceability:** Which task, source revision, inputs and execution evidence relate to it?
3. **Quality:** Was the artifact independently reviewed and verified against its acceptance criteria?
4. **Disclosure:** Does the intended use, audience, jurisdiction, contract or policy require an AI-use disclosure or content label?

A watermark may help with the first question. It cannot answer the other three.

## 2. Transcript claims: current status and corrections

The supplied video explains probabilistic text watermarking using a SynthID-style approach. A model changes the source of randomness used when choosing among semantically equivalent next-token candidates. The resulting statistical pattern can be checked by a detector with the corresponding key. It is not a hidden character, extra whitespace, or a visible mark.

The video was recorded before the announced rollout. Its time-sensitive statements must not be copied as current facts:

- The EU AI Act Article 50 transparency obligations apply from **2 August 2026**. The rule is not simply “all AI-written text everywhere must be labelled by every user.” Article 50 distinguishes provider marking obligations from deployer disclosure obligations and defines scope and exceptions.
- Anthropic's current documentation says supported Claude models mark generated text, and supported generated files may carry C2PA Content Credentials. Marking is applied at the model level and Anthropic says it is available worldwide for supported models, not only to users physically in the EU.
- Anthropic's current model-support table and rollout notes are authoritative for model/version coverage. Do not hard-code the video's predicted future model names or assume every older model, parameter configuration, product surface, or file type has identical coverage.
- Anthropic describes text-watermark detection as a restricted/private-preview capability for eligible organizations. Do not assume a public detector or universal cross-provider detection API exists.
- A detected mark indicates likely involvement by the relevant provider; it does not identify a person, prove sole authorship, establish ownership, or prove that a passage is wholly AI-written.
- A missing mark does not prove human authorship. Short samples, factual/exact outputs, transformations, translations, non-default generation settings, unsupported models and metadata stripping can weaken or remove detectable signals.
- Watermarking is sparse where output choices must be exact. Ordinary code generation therefore has less opportunity for this type of watermark than flexible prose; comments and other discretionary wording may still contain it. Never assume source code is either always watermarked or categorically exempt.
- A watermark is not a quality check. Human review, tests, static analysis, security review and source verification remain necessary.

The SynthID analogy in the video is useful as a mental model, but the implementation is a statistical token-selection signal, not a literal equivalent of changing image pixels.

## 3. Legal and policy interpretation

Article 50 of Regulation (EU) 2024/1689 contains distinct obligations:

- **Provider-side marking (Article 50(2)):** providers of AI systems, including general-purpose AI systems, that generate synthetic audio, image, video or text must ensure outputs are marked in a machine-readable format and detectable as artificially generated or manipulated, subject to the Act's scope and exceptions.
- **Deployer-side disclosure (Article 50(4)):** deployers using an AI system to generate or manipulate image, audio or video constituting a deepfake must disclose that fact. Deployers using an AI system to generate or manipulate text published to inform the public on matters of public interest must disclose AI generation/manipulation unless the content has undergone human review or editorial control and a natural or legal person holds editorial responsibility. Other provisions cover emotion recognition and biometric categorisation.
- **Application date:** the Commission states that Article 50 applies from 2 August 2026. A limited transition applies to certain systems placed on the market before that date for the marking/detection obligation; do not generalize it into a blanket exemption.

This guide is engineering policy, not legal advice. Product owners must assess the actual system role (provider/deployer), intended use, audience, jurisdiction, sector rules, contractual requirements and applicable exceptions with qualified counsel or compliance owners. A generic model watermark does not by itself satisfy every disclosure duty.

## 4. Marking and provenance mechanisms

Keep these mechanisms distinct:

| Mechanism | What it can provide | What it cannot establish |
|---|---|---|
| Provider text watermark | Statistical evidence that a specific provider/model family likely generated or processed text | Human identity, sole authorship, correctness, ownership, or universal AI detection |
| C2PA Content Credentials | Signed, machine-readable provenance assertions attached to supported media/files | Complete history if metadata is stripped; truth of every assertion; authorship of unrelated content |
| Run/artifact provenance record | Traceability to task, execution, model/provider evidence, source revision, edits and verification | Cryptographic proof unless the record/signature design actually provides it |
| Human review and engineering checks | Evidence that a named reviewer inspected the relevant artifact and that specified checks ran | Automatic legal compliance or correctness beyond the scope of the review |
| Generic AI-text detector | A probabilistic classifier or stylistic signal | Reliable proof of AI or human authorship; a basis for punitive decisions by itself |

Do not conflate invisible text watermarks with C2PA metadata. They are complementary approaches with different formats, coverage and failure modes.

## 5. Target operating model

Reuse current platform owners:

- **Global Brain:** reviewed, reusable policy and knowledge; preserve source provenance and review state.
- **Project Brain:** project-specific architecture, decisions, evidence and artifact references; never copy private project data into the public template repository.
- **Agent Intelligence:** provider-neutral role/workflow policy and context compilation; surface relevant disclosure, provenance and review requirements to agents.
- **Engineering OS:** task acceptance criteria, ownership, approvals and verification state.
- **AI Coding Hub:** execution/run metadata, provider/model evidence, artifact storage references, usage and audit events.
- **Remote workers:** create artifacts and test evidence in isolated workspaces; they do not own canonical task state or approve their own completion.
- **This template repository:** reusable policy, schemas/contracts, examples, synthetic fixtures, validators and installer projections only.

Do not create a parallel memory database, task ledger, provider registry, model router, execution ledger or artifact store. Before implementation, map the proposed fields onto existing run, artifact, provenance and evidence contracts. Extend the canonical owner only where a demonstrable field-level gap exists.

## 6. Minimum artifact provenance contract

For every material AI-assisted engineering artifact, preserve the smallest useful metadata record alongside the owning run/task/artifact record. Use references rather than duplicating large prompts or outputs.

Suggested fields (names are illustrative until reconciled with existing schemas):

| Field | Purpose |
|---|---|
| `artifact_id`, `artifact_type`, `artifact_uri` | Stable identity, kind and controlled storage reference |
| `task_id`, `run_id`, `project_scope` | Link to canonical task, execution and authorization scope |
| `provider_id`, `model_id`, `model_version` | Identify the observed provider/model; preserve unknown values as unknown |
| `generated_at`, `transformation` | Time and operation: generated, edited, translated, summarized, reviewed, or mixed |
| `source_revision`, `input_refs`, `content_digest` | Reproducible source references and integrity check; do not expose private paths |
| `human_contribution` | Optional, factual description of human edits/decisions; do not infer identity or effort |
| `review_status`, `reviewer_ref`, `reviewed_revision` | Independent review state tied to the exact artifact revision |
| `verification_refs` | Test, lint, type-check, security, accessibility or other evidence references |
| `marking_status` | `unknown`, `provider_claimed`, `detected`, `not_detected`, `unsupported`, or `not_checked` |
| `marking_method`, `detector_provider`, `checked_at` | Optional evidence about the mechanism and check; never infer from provider name alone |
| `disclosure_decision`, `disclosure_basis`, `disclosure_text_ref` | Whether disclosure is required/voluntary/not applicable and the policy/legal basis |

Contract rules:

1. Distinguish provider-reported capabilities from independently observed detector results.
2. Missing metadata means **unknown**, not human-authored or unwatermarked.
3. Preserve provenance across edits by creating a new artifact revision linked to its parent; do not overwrite history.
4. A mixed human/AI artifact can have multiple contributors and transformations. Avoid binary “AI-written/human-written” labels when the process was mixed.
5. Store raw prompts and outputs only under existing data-classification, retention and access controls. Public fixtures must be synthetic and redacted.
6. Do not put credentials, account identifiers, private paths, user content or detector keys in public schemas, logs, PRs or Brain knowledge.
7. Do not make a watermark check a required merge gate unless a specific legal/product requirement justifies it. Correctness, security and acceptance evidence remain the gates.

## 7. Engineering workflow requirements

### Before generation

- Identify artifact audience and intended use: internal engineering, customer-facing, public-interest publication, regulated content, or another category.
- Inspect project policy and applicable jurisdiction/contract requirements.
- Tell the agent whether disclosure, source citation, human editorial control or approval is required.
- Set artifact scope, allowed sources, data classification and reviewer.

### During generation and editing

- Record provider/model identity only from actual runtime evidence.
- Keep generated content linked to its task and source revisions.
- Preserve source citations for research and factual claims.
- Distinguish generated, edited, translated, summarized and human-authored portions where materially relevant.
- Never paraphrase, translate, obfuscate or otherwise alter content for the purpose of evading watermark detection or disclosure.

### Before acceptance

- Review the actual diff/artifact, not only the agent's summary.
- Verify requirements, factual claims, source links and licensing where relevant.
- Run the project's real tests, static analysis, type checks, security checks and build.
- For code, review correctness, maintainability, security, accessibility and performance; test generated code exactly as human-written code.
- For public or regulated content, obtain the designated human editorial/compliance approval and apply the required disclosure.
- Record reviewer, exact artifact revision, commands, exit codes and evidence references.
- The implementing agent cannot mark its own work independently verified.

### After acceptance

- Retain the artifact and evidence under existing retention rules.
- Promote reusable lessons to Global Brain only through the existing review/promotion workflow.
- Preserve source and project scope; do not turn one project's private artifact into global knowledge.
- Revisit the disclosure decision when audience, jurisdiction, distribution channel or content changes.

## 8. Provider and language compatibility

This is a provider-neutral policy, not a language-specific feature.

- **Claude:** use Anthropic's current supported-model table and official marking documentation. Coverage varies by model/version, output surface, settings and file type.
- **Other model providers:** record only documented provider capabilities. Do not assume SynthID, Claude's watermark key, detector compatibility, or equivalent behavior across providers.
- **Local/open-weight models:** marking may be absent, optional, custom, or unverified. Record the actual runtime and marking configuration; never infer from the model family.
- **Programming languages:** TypeScript, JavaScript, PHP, Python, Java, Go, Rust and other languages require no special watermarking skill. Their engineering quality gates remain language/project-specific and are selected through the existing technology capability catalog.
- **Human languages:** detector performance and marking coverage can vary with language, sample length, translation and rewriting. Do not claim equal detection quality across languages without provider evidence.
- **Files/media:** inspect C2PA only for supported formats and use a trusted verifier. A format conversion, re-save, screenshot or metadata-stripping operation may remove credentials.

Do not install a third-party “AI detector” or add an MCP server as a default dependency. Any future integration requires a concrete compliance use case, documented provider/API terms, privacy/security review, a false-positive evaluation, and human oversight.

## 9. Implementation phases for future agents

| Phase | Work | Acceptance criteria |
|---|---|---|
| P0 — Contract audit | Inspect existing Brain provenance, Hub run/artifact records, Engineering OS evidence, Agent Intelligence context and schemas | Field-by-field gap matrix; no duplicate ledger or source of truth |
| P1 — Policy integration | Add provider-neutral provenance/review/disclosure guidance to canonical policy and agent context | Claude, Codex, Cursor, Gemini and Grok projections remain consistent; no provider gains extra permissions |
| P2 — Schema extension | Extend the existing artifact/evidence schema only for confirmed gaps; add synthetic fixtures | Backward-compatible migration/defaults; unknown states preserved; schema and validator tests pass |
| P3 — Workflow enforcement | Add task-level prompts/checklists and action-bound human review for relevant artifact classes | Agents cannot self-approve; public/regulated disclosure decisions are explicit |
| P4 — Provider adapters | Add optional provider marking metadata or detector adapters only where official APIs exist and a real requirement exists | Capability evidence is versioned; unavailable/unsupported is explicit; no generic detector assumptions |
| P5 — Pilot and evaluation | Pilot on internal documentation and code artifacts; measure provenance completeness, review completion, false-positive risk and operator burden | Baseline and results recorded; no claim of watermark detection accuracy without representative labelled data |
| P6 — Release | Document migration, rollback, privacy, retention and operator runbooks | Independent security/privacy review, CI evidence, human approval and staged rollout |

Implementation belongs in the existing owning runtime repositories. This public kit should receive only reusable policy, contracts, synthetic examples, provider projections and validators.

## 10. Risks and failure handling

- **False accusation:** never use generic detector output or absent watermark as proof of misconduct or authorship.
- **False confidence:** a detected mark does not prove correctness, ownership, sole authorship or policy compliance.
- **Provider drift:** model support and detection access change; use dated provider documentation and runtime capability evidence.
- **Metadata loss:** preserve independent run/artifact provenance; do not rely solely on file metadata.
- **Privacy leakage:** store only necessary metadata; keep raw content, prompts, identities and secrets in their authorized systems.
- **Policy mismatch:** route uncertain legal/disclosure decisions to a human owner; fail closed for publication where required approval is missing.
- **Self-review bias:** the implementing agent cannot be the sole reviewer or verifier.
- **Vendor lock-in:** keep provider adapters optional behind neutral contracts; never make one vendor's watermark a universal platform standard.

Rollback should disable the optional marking/detection adapter or revert the schema projection without deleting canonical artifacts or historical provenance. Preserve backward compatibility and record any migration reversal.

## 11. Acceptance criteria

- [ ] Existing artifact, run, Brain provenance and evidence owners are inspected before implementation.
- [ ] A documented field-level gap justifies every new field or schema.
- [ ] No second artifact ledger, detector service, task store, provider registry or orchestration runtime is introduced.
- [ ] Provider/model/marking support can be unknown, partial, unsupported or stale.
- [ ] Human review and engineering verification are independent of watermark status.
- [ ] Disclosure policy distinguishes provider obligations from deployer obligations and uses the actual context of use.
- [ ] Mixed authorship and artifact revisions are representable without misleading binary labels.
- [ ] Privacy, retention, authorization, redaction and project/global scope are tested.
- [ ] Synthetic fixtures cover detected, not-detected, unknown, unsupported, edited, translated, short-sample and metadata-stripped cases.
- [ ] CI validates schemas, fixtures and provider-neutral policy projections.
- [ ] A human owner approves any legal interpretation, external detector integration, permission change or production rollout.

## 12. References

- Anthropic, [How Claude's text watermark works](https://www.anthropic.com/news/claude-text-watermark) (published 14 August 2026; updated 1 September 2026).
- Anthropic Help Center, [How Claude marks AI-generated content](https://support.claude.com/en/articles/16266773-how-claude-marks-ai-generated-content) (current model coverage, C2PA and detection limitations).
- European Commission, [Guidelines on transparency obligations](https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations) (Article 50 application and provider/deployer scope).
- European Commission, [FAQs on Article 50 transparency obligations](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act).
- EUR-Lex, [Regulation (EU) 2024/1689, Article 50](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng/pdf).
- Google DeepMind, [Watermarking AI-generated text and video with SynthID](https://deepmind.google/blog/watermarking-ai-generated-text-and-video-with-synthid/).

**State:** Proposed reusable policy and implementation specification. No detector, provider adapter, runtime service, schema migration, local Brain installation or application behavior is implemented by this document.
