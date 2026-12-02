# Engineering OS ownership and concurrency contract (E3)

Status: Phase 9 contract and validation slice. This defines claims and conflict rules; it does not implement a distributed scheduler.

## Ownership model

A task may acquire a lease over one or more normalized repository-relative paths. A write claim is exclusive. Read-only claims may coexist with other read-only claims, but conflict with an active write claim over the same path or an ancestor/descendant path.

A claim is scoped to one project, task, worker, workspace, and base revision. It is not a general lock on a repository or a substitute for Git branch isolation.

## Claim lifecycle

- Acquire: validate task approval, project authorization, clean workspace identity, path normalization, and conflicts before issuing a lease.
- Renew: extend the lease only for the same owner and increment the fencing token.
- Release: mark the claim released; never erase its history.
- Expire: a lease past expires_at is no longer authoritative. A new owner receives a strictly greater fencing token for the same resource scope.
- Reconcile: on worker loss or uncertain state, expire/revoke the lease and inspect the workspace before allowing another writer.

## Conflict rules

- Two active write claims conflict when any claimed paths are equal or one is a directory ancestor of the other.
- A read claim conflicts only with an active write claim on an overlapping path.
- Claims from different projects never share a workspace or path namespace.
- Disjoint paths may run concurrently only when generated outputs, migrations, package lockfiles, and external side effects are also declared non-conflicting.
- Unknown or unnormalized paths fail closed. Reject absolute paths, parent traversal, empty segments, and platform-specific alternate separators.
- A stale worker must be rejected when its fencing token is lower than the latest token, even if it continues running.

## Lease and fencing invariants

- Lease timestamps are UTC RFC 3339 date-times; expires_at must be later than acquired_at.
- Fencing tokens are monotonically increasing per project/resource scope and are never reused.
- A worker may write only while its claim is active and its token is current.
- A claim cannot expand its path set in place. Acquire a new claim after a new plan approval.
- Claim release/expiry is append-only audit history; task state remains owned by Engineering OS.

## Contract files

- Schema: ../schemas/ownership-claim.schema.json
- Fixture: ../tests/platform/fixtures/ownership-claim.json
- Conflict and path-normalization regression checks: ../tests/platform/validate_next_phase.py

## Acceptance

E3 contract readiness requires path-overlap tests (including parent/child paths), read/write compatibility tests, stale-token rejection, lease-expiry handling, project isolation tests, and scheduler crash/recovery tests. The current repository adds the contract and deterministic validation only; no live scheduler is claimed.
