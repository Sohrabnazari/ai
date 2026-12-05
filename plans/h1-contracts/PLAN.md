# Plan: H1 contracts slice

Goal: turn the proposed control-plane API, identity model and audit event in `docs/platform-api-and-storage-contracts.md` into machine-checked contracts, so H1 runtime work starts from a tested spec. H1 stays blocked on the H0 gate for runtime work; this slice is contracts only and needs no runtime.

## Scope

1. `schemas/h1-identity.schema.json`: organization, membership, project, repository and integration connection records (the "Identity and projects" tables).
2. `schemas/h1-audit-event.schema.json`: the `audit_events` row, plus a canonical `payload_hash` rule (SHA-256 of sorted-key compact JSON).
3. `schemas/h1-control-plane-api.schema.json` and `registry/h1-control-plane-api.json`: one row per documented endpoint with auth, authorization scope, permission, idempotency, audit and execution-control flags.
4. `tools/h1_contracts.py`: validators for the invariants the schema cannot express, and a drift check against the endpoint list in the doc.
5. `tests/platform/test_h1_contracts.py` and a CI step.

## Invariants checked

- Every write (POST, PATCH, DELETE) is authenticated, project-authorized where it has a project scope, and audited.
- Every POST that can duplicate an effect requires an idempotency key; `POST /policies/resolve` is the only pure POST and is marked `natural`.
- No request field accepts a shell command (`command`, `shell`, `cmd`, `script`).
- Cancel and resume are marked `managed_only`; observed sessions are not controllable.
- The endpoint list equals the list in the doc (no undocumented or missing endpoint).
- Operation ids are unique; every path parameter is declared.
- Audit `payload_hash` verifies against the payload, so an edited payload is detected. Audit records are append-only by contract (no update operation exists).

## Not in scope

No server, database migration, auth provider or runtime behaviour. The role names (`owner`, `admin`, `maintainer`, `member`, `viewer`) are proposed; the doc does not define them.

## Done when

The new tests pass locally and in CI, the existing validators still pass, and a PR is open for review.
