# Engineering OS ownership claims and concurrency policy

E3 contract definition only; no distributed scheduler or lock service is implemented here.

- `shared_read` claims may overlap. `exclusive_write` conflicts with every overlapping claim.
- Paths are repository-relative POSIX paths. Reject absolute paths, traversal, empty segments, NUL, backslashes, and symlink escapes.
- Overlap is segment-aware: `src/ui` overlaps `src/ui/Button.tsx`, not `src/uikit`.
- Multi-path acquisition is atomic: acquire all or none. Claims are scoped to one project workspace.
- Acquire before implementation; renew leases before expiry; release on completion/cancellation. Reclaiming expired claims increments a monotonic project fencing token.
- Every write-capable operation must present the current fencing token. Stale workers are rejected. A lease is coordination, not a sandbox.

Conflict matrix:

| Existing | New shared_read | New exclusive_write |
|---|---|---|
| shared_read | Allow | Reject |
| exclusive_write | Reject | Reject |

Scheduler transaction: normalize paths; load active claims; check segment-aware overlaps; return conflicts without partial grants; otherwise allocate fencing token and persist all paths atomically. Use DB transactions or a lock service; in-memory mutexes do not work across processes/restarts.

Contracts: [claim schema](../schemas/ownership-claim.schema.json), [policy registry](../registry/ownership-policy.json), [fixture](../tests/platform/fixtures/ownership-claim.json), [pure helper](../core/contracts/ownership.py).

Runtime acceptance: atomic multi-path acquisition, read/read compatibility, write conflicts, parent/child overlap, lease expiry, stale-token rejection, restart recovery, and project isolation.