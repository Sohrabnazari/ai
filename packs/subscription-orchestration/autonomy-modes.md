# Autonomy modes

The mode is selected per project and may be overridden per session. The most restrictive project policy wins.

| Capability | Supervised | Semi-autonomous | Highly autonomous |
| --- | --- | --- | --- |
| Explore and plan | Claude proposes; human confirms | Claude proceeds within project scope | Claude proceeds within project scope |
| Bounded implementation | Human approves each task | Auto-start eligible tasks | Auto-start eligible tasks |
| Tests and lint | Run after approval | Automatic | Automatic |
| Retry implementation | Human authorizes | One bounded retry, then escalate | Policy-limited retries, then escalate |
| Review | Claude + human | Grok read-only, then Claude | Grok read-only, then Claude |
| Commit | Human approval | Policy-based; default ask | Allowed only on task branch if enabled |
| Push / PR creation | Ask | Ask | Allow only when explicitly enabled |
| Merge | Human only | Human only | Human only by default |
| Production deploy | Human only | Human only | Human only |
| Secrets / credentials | Deny agent access | Deny agent access | Deny agent access |
| Destructive Git / shell | Deny or ask | Deny or ask | Deny or ask |

## Defaults

- Default mode: `semi_autonomous`.
- Default implementation concurrency: `1`.
- Maximum initial concurrency: `2`, only for disjoint file ownership and supported subscription sessions.
- Automatic retries: `1` for a clearly bounded implementation failure.
- Human approval is mandatory for merge, production deployment, secret access, permission changes, force push, branch deletion, destructive reset and database migrations.
- `highly_autonomous` does not disable safety boundaries.

## Policy precedence

`deny > ask > allow`. Provider permissions are not a security boundary by themselves; use OS-level worktree isolation, least-privilege credentials and repository protections. A task cannot widen its own permissions.
