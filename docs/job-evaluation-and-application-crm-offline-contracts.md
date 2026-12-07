# Job evaluation (N5) and application CRM (N6): offline contracts

Status: offline contracts, tools, synthetic fixtures and tests. Live evidence is **live evidence not collected**. Nothing here claims runtime quality or production readiness. Builds on `docs/career-job-and-content-adapters.md` (N3 import records, N4 approval-bound drafts).

| Piece | N5 | N6 |
|---|---|---|
| Tool | `tools/job_evaluation.py` | `tools/application_crm.py` |
| Schema | `schemas/job-evaluation.schema.json` | `schemas/application-crm.schema.json` |
| Fixture | `tests/platform/fixtures/n5-job-evaluation.json` | `tests/platform/fixtures/n6-application-crm.json` |
| Tests | `tests/platform/test_n5_n6_contracts.py` | same file |

Both tools reuse `career_jobs` (import record validation, timestamp parsing) and the draft-first forbidden-state scan from `personal_visibility_v4_v11_v14`. Validators return error lists and do not raise on malformed input; builders raise the module error (`EvaluationError` or `CrmError`) for any malformed input. Stored-versus-recomputed comparisons use canonical JSON text, so `3.0` does not equal `3` and `true` does not equal `1`.

## N5: evaluation and tailored application preparation

- A **verified profile** is a list of claims (skill, employment, achievement, education), each with an evidence reference and `verified: true`. Unknown keys are rejected.
- An **evaluation** scores explicit criteria (id, weight 1..10, keywords, allowed claim kinds) against the profile. Each result lists the claim ids that satisfy it; the score is reported as numerator, denominator and percent. It is an untrusted suggestion: `decision` stays `not_decided`, `review_state` stays `pending`. It is bound to the job content hash and the profile hash. Validation recomputes results, score and suggestion from criteria and profile, so a forged score is refused.
- A **preparation** is built from claim ids only. Text, employers and dates are copied from the profile; the body is a deterministic rendering of the selected claims. The tool can reorder and omit claims, not add or alter them. Validation re-renders and compares, so an injected claim, changed employer or date, or edited body is refused even when the hash was recomputed to match.
- Approval is a record by a `human`, bound to one hash over job id, job content hash, evaluation hash, profile hash, ordered claim ids and body; the approval repeats the bound hashes and validation refuses any that no longer match. `approve_preparation` validates the draft first and needs an explicit non-empty approver allowlist. An approver id must match the id pattern, be on the allowlist, and not be a known tool id (`tool_ids`). `validate_bundle` requires an allowlist for any approved preparation, so an approval by an id outside it is refused at validation too. `approved_at` may not be in the future or before the job import time (`job_captured_at`, stored in the evaluation). `RESERVED_IDS` is only a secondary hint against obvious tool names and is not a security control; the allowlist is. Re-selecting claims yields a new draft with no approval.
- `submission_state` is the constant `not_submitted`, `auto_submit` is false, and `mark_submitted` always raises.
- Ids are ASCII lowercase (`[a-z][a-z0-9_-]*`) and compared exactly. Case-varied and unicode-lookalike ids are rejected rather than normalized; duplicates are also checked after NFKC and casefold. Keyword matching is ASCII-token based, so a lookalike letter in claim text does not match.

## N6: application CRM, interview feedback, analytics

- States: `prospect`, `applied_by_human`, `screening`, `interview`, `offer`, `rejected`, `withdrawn`, with a fixed transition table (`rejected` and `withdrawn` are terminal). State is derived from an append-only history and must equal the last event.
- Every change after creation needs an actor of type `human` with an id and a source; a `tool` actor is refused by `transition` and by validation of stored records, so `applied_by_human` can only come from a human-recorded event. A record's first event (`prospect`) may be created by a tool.
- A `human` actor id must match the id pattern, and may not equal any tool actor id anywhere in the CRM document. The reserved-name list is a hint, not a control. Event `seq` must be an exact integer.
- Feedback dates in the future (against `now`, default the system clock) are refused, as is feedback dated after a rejected or withdrawn event.
- Interview feedback carries a valid date, a stage the application actually reached, a source kind and reference, and a summary. The date may not precede the applied event.
- Analytics are computed from raw records only. Records cannot hold totals (unknown keys are rejected). A stored summary is accepted only if it equals the recomputation exactly; any difference is an error.
- Conversion rates state numerator and denominator ("reached from-stage" among records that ever reached it, so rejected and withdrawn records stay in the denominator). A zero denominator gives `rate: null`, `status: not_applicable`, never 0 or 1.
- Any key or value naming a submitted, sent, published or scheduled state, at any nesting depth, is refused.

## Not delivered

- No live applications and no submission of any kind. A human applies outside these tools and records it.
- No ATS or CRM sync, import or export, and no email or calendar integration.
- No real interview data or real job and profile data. Fixtures are synthetic.
- No LLM or semantic scoring: matching is a deterministic keyword check, and its quality is not claimed. Criteria are supplied by the caller; extracting them from a job description is not implemented.
- JSON Schema covers shape only. Hash bindings, recomputed scores, claim rendering, transition legality, actor rules and analytics agreement are enforced by the Python validators.
- Interview dates are not checked against state-event dates beyond not preceding the applied event, and feedback is free text with no PII scrubbing.
