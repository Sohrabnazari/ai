# Research ingestion and knowledge harvesting (W8, E9)

Offline contract for two milestones that share one candidate shape. It extends B3 ingestion and B6 promotion (`tools/brain_contracts.py`) and the E6 approval pattern (`tools/approval_binding.py`); it does not replace them.

Files: `tools/research_harvest.py`, `schemas/research-harvest.schema.json`, `registry/research-harvest.example.json`, `tests/platform/test_w8_e9_ingestion_harvesting.py`. Source metadata stays in `registry/agent-research-sources.json` (`schemas/agent-research-source.schema.json`).

## W8 intake

`intake_source` takes a source id and the research-source registry entries, looks the source up (unknown ids are refused) and records a metadata-only receipt per revision. The key is source id, content hash and license status: repeating all three returns the existing receipt and leaves the ledger unchanged. A new hash, or the same hash with a changed license status (for example verified to restricted), appends revision n+1 that names the revision it supersedes. Candidates built on an older revision are stale. Sources that are not `metadata-only`, or that are a runtime dependency, are refused. License status is read from the registry entry, never from the caller. Candidate content is capped at 2000 characters, so a candidate is a short proposer-written summary; the cap limits copying but does not detect it.

## E9 harvesting

`harvest_task` accepts only a task with status `done`, a task id, a project id, evidence entries (kind, ref, sha256 digest) and at least one learning. Each learning becomes a candidate in the task's scope with `review_status: proposed`. Harvest scope may be `private` or `project`; `global` or any other scope is refused, because widening goes through the promotion approval. The idempotency digest covers learnings, evidence, consent, scope, sensitivity, redaction flag and project id. Evidence and learning order are ignored and whitespace runs are collapsed before hashing; the stored content is left as written. Re-harvesting equivalent output is a no-op; any other change, including consent moving from `unknown` to `granted`, adds a ledger revision and the earlier candidates become stale. Task consent defaults to `unknown`. Candidate ids hash the canonical JSON of source, revision, title and content.

## Candidate

A B6 record plus `kind`, `review_status` (`proposed`, `approved`, `rejected`, `stale`, `promoted`), `license_status`, `consent` (`granted`, `denied`, `unknown`) and `provenance` (source kind, source id, task id for task learnings, source revision and hash, evidence list). `state` is the B6 lifecycle state.

## Promotion

1. `request_promotion` builds a pending approval whose payload names the target scope and the candidate content hash, provenance, license, consent, sensitivity and source references. Review state is excluded.
2. A human other than the requester decides through `approval_binding.decide`; agents and self-approval are refused there.
3. `promote` requires the intake ledger and an explicit `now` (no wall clock is read; missing values are an error). It does not trust a dict marked approved: it re-checks the capability, that the decider is not the requester, and that the stored payload hashes to the recorded hash. It then recomputes the payload from the candidate as it is now and calls `approval_binding.check`. Any change to content, title, provenance, flags or target scope gives a different hash and the approval no longer applies. Expiry and policy version change also invalidate it.
4. A passing check runs `brain_contracts.review` and, for `global`, `brain_contracts.promote`. The output records `approval_id` and `approval_hash`; the input is not mutated.

Blocks: license not `verified` or `not_applicable`; consent not `granted`; missing provenance; redaction not checked; candidate `stale`, `rejected` or already `promoted`. `mark_stale` and the required ledger in `promote` block candidates whose source has a newer revision (new hash or changed license).

Scope: order is private, project, global. Narrowing is refused. Widening needs `allow_widening=True` at request time, which is part of the approved payload, so an in-scope approval cannot be reused for a wider scope. The project id is carried unchanged.

## Assumptions (normative docs are silent)

- Consent values, the `stale` status and the receipt fields are this contract's own vocabulary.
- Task consent is supplied by the task record; who may grant it for a project is not defined here.
- Widening to `global` uses the B6 sensitivity rule (public or internal only).
- Approval `base_revision` is the candidate content hash; `policy_version` is passed by the caller.
- The ledger and candidates are plain data; durable storage is left to a runtime.

## Not delivered

No runtime enforcement, ingestion worker, review inbox UI, scheduled harvest, retrieval integration or live evidence. Detecting cross-project leakage inside candidate text, and approving consent itself, are out of scope. The roadmap rows for W8 and E9 are left to the maintainers.
