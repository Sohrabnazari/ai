# Personal Visibility V4, V11 and V14: offline contracts

Offline-only deliverables for three milestones. Nothing here is live evidence: no accounts were read, no pages were fetched, no real people appear, and every fixture is labelled `synthetic: true`, `live_evidence: false`. The validators reject documents that omit either flag.

| Milestone | Contract | Schema | Fixture |
|---|---|---|---|
| V4 brand positioning, pillars, workflows | pillar model plus profile, content, community and weekly workflow specs | `schemas/personal-visibility-brand-model.schema.json` | `tests/platform/fixtures/personal-visibility-brand-model.synthetic.json` |
| V11 networking and relationship context | relationship records with consent and source, outreach drafts | `schemas/personal-visibility-relationship-context.schema.json` | `tests/platform/fixtures/personal-visibility-relationships.synthetic.json` |
| V14 community and event discovery | items with source URL and retrieval timestamp, freshness window | `schemas/personal-visibility-community-discovery.schema.json` | `tests/platform/fixtures/personal-visibility-discovery.synthetic.json` |

Tool: `tools/personal_visibility_v4_v11_v14.py` (stdlib only). Tests: `tests/platform/test_v4_v11_v14_visibility_contracts.py`.

```
python3 tools/personal_visibility_v4_v11_v14.py brand tests/platform/fixtures/personal-visibility-brand-model.synthetic.json
python3 tools/personal_visibility_v4_v11_v14.py relationships tests/platform/fixtures/personal-visibility-relationships.synthetic.json
python3 tools/personal_visibility_v4_v11_v14.py discovery tests/platform/fixtures/personal-visibility-discovery.synthetic.json --now 2026-12-06T12:00:00Z
```

## Invariants (each has negative tests)

- Pillars carry an audience, an evidence requirement (description plus acceptable sources) and a claim limit stating what may not be claimed. Pillars stay `hypothesis` until a `confirmation_ref` points at real audit evidence (V8, which stays blocked).
- All four workflows (profile, content, community, weekly) must exist with a cadence and steps. Any `external_facing` step needs a `human_approval` object.
- Relationship records carry a consent state and a source. `mark_outreach_ready` refuses unless consent is `granted` with an evidence reference, and the validator rejects stored `ready_for_human_send` drafts without granted consent. "Ready" only means a human may send; the tool never sends.
- Discovery items carry an http(s) `source_url` and a timezone-aware `source_retrieved_at`. Items older than `freshness_window_days` are flagged `stale` and excluded from `recommended`. Items with a future retrieval time, events already started, and human-rejected items are also excluded.
- Draft-first: states such as `published`, `sent`, `posted`, `scheduled` are rejected anywhere in a document. Tool output carries `safety` flags all false.
- Every external-facing item (workflow step, outreach draft, discovered item) requires `human_approval`. This reuses the approval concept of `social-action-approval.schema.json` (exact-payload approval for real actions); this contract is the earlier, payload-free draft-stage gate and does not replace it.

## Relation to the OS pack relationship schema

`packs/personal-visibility-os/schemas/relationship.schema.json` uses a coarse `consent` enum: `unknown`, `user_provided`, `explicitly_consented`, `do_not_contact`. The V11 contract here is a finer, evidence-bearing state machine and is not a replacement. Mapping: `none` -> `unknown`; `requested` -> `unknown` (consent pending); `granted` -> `explicitly_consented` (requires `evidence_ref` and `recorded_at`); `declined` and `withdrawn` -> `do_not_contact`. The pack's `user_provided` (user supplied the contact) corresponds to `source.kind = user_provided` here and never counts as consent for outreach.

## Validation behaviour

Validators return error lists and do not raise on malformed input (`evaluate_discovery` and `mark_outreach_ready` raise `VisibilityError`). Unknown keys are rejected wherever the schemas set `additionalProperties: false`. Any key or string value naming a published, sent, scheduled, posted, submitted or delivered state is rejected after trimming and case folding. A workflow step whose action text mentions publish, post, send, message, email, comment, reply, submit or share is treated as external-facing whatever its flag says. Every workflow under `workflows` is validated, not only the four required ones. A `source_retrieved_at` more than one minute in the future is excluded from recommendations.

## Assumptions (docs were silent)

- Freshness is measured from `source_retrieved_at` to the evaluation time, not from when the event was announced. The window is declared per document, with no default.
- Consent evidence is an opaque reference string; the repository stores no consent text or contact details.
- Roles in workflow steps use the six role names from `personal-visibility-agency.md` plus the OS roles from `personal-visibility-os-architecture.md`; the schema does not enumerate them.
- Pillar content in the fixture is an illustrative hypothesis, not the user's confirmed positioning.
- Fixture URLs use the reserved `.invalid` TLD so they cannot resolve.

## Not delivered

Real profile audit (V8), live source retrieval, any real contact or consent capture, adapter wiring to a publishing or messaging provider, and measured outcomes. Registry, roadmap, CI and README entries are left to the lead.
