# H0 remaining work: issues #15, #16, #17

Status of the three H0 issues as of 2026-12-03, with the smallest next action for each. The contracts, schemas and offline tools are merged. What remains needs live runs on a suitable host or owner decisions, so the issues stay open. Plans: [docs/h0-implementation-plans/](h0-implementation-plans/README.md).

## What exists on `main`

| Piece | PR | Does |
|---|---|---|
| H0 protocol and evidence schema | #14, #24 | Scenario definitions and the evidence format |
| Claude Haiku headless smoke harness | #61 | Bounded Claude Code run |
| Subscription CLI preflight | #85 | Version and discovery for Claude and Grok; claims no authentication |
| Redacted host inventory collector | #72 | `tools/h0_inventory.py`, read-only, no credentials, no network |
| Docker worker-isolation smoke probe | #86 | `tools/h0_worker_isolation.py doctor|smoke`, opt-in |
| Evidence bundle validator | #132 | `tools/h0_evidence.py`; same-version and digest gates, artifact hashes |
| Deployment, identity and secrets proposal | #84 | ADR, profile, schema, validator |

## Run on 2026-12-03

- `h0_inventory.py` ran on the maintainer's workstation. It exited 0 and recorded no credential, environment or network access. The file is kept outside the repo, because it describes a personal host; it is input for #17, not evidence of the target host.
- `subscription_provider_preflight.py doctor` ran for Claude and Grok. Both CLIs were found. Authentication is `unknown`, model discovery was not run, and no API billing was used. That is the most the tool claims.
- CLIs present on the workstation: Claude Code, Codex, Cursor Agent, Grok, OpenCode. Gemini CLI is not installed, so it has no H0-01 coverage here.
- Not run: the isolation probe, any provider task, any scenario. The workstation is not a disposable host, and its local Docker images are work images, not trusted probe images.

## #15 H0-01 provider CLI execution contracts

Blocked on: running pinned-version scenarios on a disposable host and repository, with each provider's own login.

| Step | Owner | Done when |
|---|---|---|
| Pick the disposable host and a synthetic repository | Maintainer | Host named in the private record, not in this repo |
| Install and pin CLI versions: Claude Code, Codex, Cursor Agent, Grok, Gemini | Maintainer | Exact versions recorded; Gemini installed or dropped from scope |
| Authenticate each provider by its own login, then record the auth type only | Maintainer | Auth mode noted per provider; no token or cookie copied |
| Run read-only, bounded-write, denied-action, structured-output, cancel and timeout, resume, usage and network scenarios | Agent, with approval per provider run | One evidence file per provider per scenario |
| Extend the harness to Codex, Cursor and Gemini; reuse #61 and #85 for Claude and Grok | Agent | Adapters exist for every provider in scope |
| Validate with `python3 tools/h0_evidence.py` | Agent | Bundle passes the same-version gate |
| Choose the first provider | Maintainer | Selected only after the minimum adapter gate passes |

Provider runs spend subscription quota. Approve each provider run before it starts.

## #16 H0-02 isolated worker and Git workspace lifecycle

Blocked on: a disposable Linux host and a digest-pinned image that is already local.

1. On that host: `python3 tools/h0_worker_isolation.py doctor`, then `smoke` with the pinned digest. The tool never pulls images.
2. Complete the scenarios the smoke probe does not cover: adversarial workspace boundary, egress, DNS and IPv6 bypass, resource exhaustion, task worktree lifecycle, cancellation and crash recovery. Write one evidence file per scenario.
3. Validate the bundle with `tools/h0_evidence.py`. Record residual risks. A smoke pass is not a container-escape assessment.

## #17 H0-03 deployment, identity and secrets

Blocked on owner decisions. The agent can prepare the options table; it cannot decide.

| Decision | Options to compare | Needs first |
|---|---|---|
| Scope | Single-user, private VPN-only access (proposed in #84) | Maintainer sign-off |
| Target host | Inventory from the intended host, checked by hand | `h0_inventory.py` run on that host |
| VPN | Maintainer's choice | Host decision |
| Identity provider | Maintainer's choice | Scope |
| Secret store | Maintainer's choice | Host and identity |
| Provider eligibility, execution and billing | Based on #15 evidence | #15 |
| Retention, backup, RPO, RTO, resource envelope, budget | Maintainer's numbers | Host |

## Order

1. Maintainer picks the disposable host (unblocks #15, #16 and the #17 inventory).
2. #15 and #16 run in parallel on that host.
3. #17 decisions follow the inventory and the #15 evidence.
4. H1 stays unauthorized until the #15 and #16 evidence has been reviewed.

## Closing rule

Close an issue only when its evidence validates and the maintainer has reviewed it. Synthetic fixtures prove the tooling, not the providers or the worker boundary.
