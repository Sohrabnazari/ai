# Engineering OS ownership claims and concurrency policy

Status: E3 contract definition. This repository defines the claim envelope and conflict policy; it does not implement a distributed scheduler or lock service.

## Claim model
- `shared_read`: multiple readers may overlap.
- `exclusive_write`: conflicts with every other claim on an overlapping path.
- Paths are normalized POSIX repository-relative paths. Reject absolute paths, traversal, empty segments, NUL, backslashes, and symlink escapes.
- Path overlap is segment-aware: `src/ui` overlaps `src/ui/Button.tsx`, but not `src/uikit`.
- Multi-path acquisition is atomic: acquire all requested paths or none.
- Claims are scoped to one project workspace. Cross-project claims are invalid.

## Lease and stale-worker safety
1. Acquire claims transactionally before implementation.
2. Renew before expiry using a heartbeat.
3. Reclaiming an expired claim increments a monotonically increasing project fencing token.
4. Every write-capable operation presents the current fencing token. A stale worker is rejected even if it continues running.
5. Release on completion/cancellation; expiry is a recovery mechanism, not normal cleanup.
6. Record acquire, renew, release, expiry, and revoke events in the audit log.

A lease is coordination, not a security boundary. Worker filesystem permissions and workspace isolation must independently prevent writes outside the claim.

## Conflict matrix
| Existing claim | New shared_read | New exclusive_write |
|---|---|---|
| shared_read | Allow | Reject |
| exclusive_write | Reject | Reject |

## Scheduler transaction
1. Normalize and validate every requested path.
2. Load active, unexpired claims for the same project.
3. Check all requested paths against all active claims using segment-aware overlap.
4. If any conflict exists, return conflicting claim/task identifiers without granting partial ownership.
5. Otherwise allocate the next fencing token and persist all path claims atomically.
6. Return claim ID, lease expiry, and fencing token.

Use database transactions/uniqueness or a dedicated lock service. An in-memory mutex is insufficient across multiple hub processes or restarts.

## Contracts and reference helper
- [Ownership claim schema](../schemas/ownership-claim.schema.json)
- [Ownership policy registry](../registry/ownership-policy.json)
- [Claim fixture](../tests/platform/fixtures/ownership-claim.json)
- [Pure path/conflict helper](../core/contracts/ownership.py)

## Runtime acceptance gate
E3 is not complete until concurrent tests prove atomic multi-path acquisition, read/read compatibility, read/write and write/write exclusion, parent/child path conflict, lease expiry, stale fencing-token rejection, restart recovery, and project isolation.