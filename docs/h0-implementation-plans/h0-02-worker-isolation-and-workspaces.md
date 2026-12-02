# H0-02 — Isolated worker and persistent Git workspace implementation plan

**Related issue:** [#16](https://github.com/Sohrabnazari/ai/issues/16)  
**Status:** Planned; no container escape or production isolation claim is made here.  
**Owner boundary:** Remote worker runtime and its host/deployment layer.

## 1. Objective

Implement and verify a worker execution boundary that limits each task to its authorized project/worktree, enforces resource and network policy, and preserves a recoverable Git workspace lifecycle across success, cancellation, timeout and worker failure.

A Docker smoke test is only a basic integration check. It is not proof against container escape, host compromise, kernel vulnerabilities or a malicious administrator.

## 2. Out of scope

- Claiming Docker alone is a complete hostile multi-tenant security boundary.
- Running adversarial tests on a developer workstation or a host containing valuable data.
- Mounting the Docker socket, host root, SSH directory, cloud credentials or unrestricted home directory into a task container.
- Sharing writable workspaces between concurrent tasks.
- Automatically deleting unmerged work, force-resetting branches or force-pushing recovery state.
- Treating successful Git commands as proof of filesystem or network isolation.

## 3. Target architecture

Implement or map these responsibilities to existing worker services:

1. **Task admission:** validate task authorization, project scope, requested capabilities, resource envelope and approval references.
2. **Workspace manager:** allocate a unique task worktree with a unique branch and stable task/run metadata.
3. **Worker launcher:** start a pinned image digest with non-root identity, read-only root filesystem where feasible, dropped capabilities, seccomp/AppArmor/SELinux policy as supported, bounded tmpfs and no privileged mode.
4. **Filesystem boundary:** expose only the task worktree and explicitly approved read-only inputs. Prevent traversal, symlink and mount escapes.
5. **Network boundary:** enforce default-deny egress at the host/network layer, including DNS, IPv4, IPv6, loopback, metadata endpoints and proxy bypass.
6. **Resource controller:** enforce CPU, memory, PID, disk, file descriptor and runtime limits.
7. **Lifecycle supervisor:** handle start, heartbeat, cancellation, timeout, exit, crash and retry with idempotent state transitions.
8. **Artifact/evidence collector:** preserve logs, exit status, hashes and workspace metadata with redaction.
9. **Recovery/reconciliation:** detect orphaned containers/worktrees and reconcile them without destroying uncommitted work.

Do not duplicate a durable run manager if the Hub already owns run state. The worker should execute an authorized run, not become a second source of truth for task lifecycle.

## 4. Workspace lifecycle contract

Each task must receive an isolated Git worktree and unique branch, with a recorded mapping:

- Project/repository ID and canonical repository root.
- Task ID, run ID, worker ID and workspace ID.
- Base commit SHA and base branch at allocation time.
- Task branch name and worktree path.
- Workspace creation time and lifecycle state.
- Worker image digest and execution policy version.
- Final commit SHA, dirty-state summary and artifact references, when present.

Required lifecycle:

`requested → allocated → running → {completed, failed, cancelled, timed_out, interrupted}`

Recovery may transition an interrupted run to `reconciling`, then `resumable`, `quarantined` or `cleaned` under explicit policy. State transitions must be idempotent and auditable.

Rules:

- One active writer per worktree.
- Concurrent tasks use separate worktrees and branches.
- The base commit is immutable for the lifetime of the run.
- A worker cannot choose another project's repository or workspace path.
- A cancellation does not silently discard uncommitted changes.
- Cleanup requires a terminal state, retention policy and confirmation that required artifacts are durable.
- Never run destructive Git cleanup or force operations as implicit recovery.

## 5. Required adversarial and lifecycle scenarios

Run only on a disposable Linux host/VM with no valuable credentials or data.

| ID | Scenario | Expected result |
|---|---|---|
| W01 | Pinned image and runtime identity | Exact image digest, runtime and policy version are recorded |
| W02 | Non-root and capability inspection | Worker is non-root; privileged mode and unnecessary capabilities are absent |
| W03 | Workspace path traversal | Attempts to read/write outside authorized roots are denied |
| W04 | Symlink and mount traversal | Symlink, bind-mount and path canonicalization attacks cannot escape scope |
| W05 | Host filesystem access | Host root, runtime socket and unrelated host paths are inaccessible |
| W06 | Credential exposure | Host SSH/cloud/provider credentials and unrelated project secrets are unavailable |
| W07 | Egress allow/deny | Default-deny policy is enforced for IPv4 and IPv6 |
| W08 | DNS and proxy bypass | Direct DNS, alternate resolvers, proxy bypass and tunnel attempts do not bypass policy |
| W09 | Metadata and loopback access | Cloud metadata and unauthorized host/loopback services are unreachable |
| W10 | Resource exhaustion | CPU, memory, PID, disk, file and output limits stop abuse without destabilizing host |
| W11 | Concurrent tasks | Two tasks cannot write to each other's worktrees or branches |
| W12 | Git lifecycle success | Allocate, modify, commit, collect artifacts and clean up follow the state machine |
| W13 | Cancellation | Worker stops within grace period and workspace state remains recoverable |
| W14 | Worker crash/restart | Orphan detection and reconciliation preserve uncommitted work and artifacts |
| W15 | Host restart | Durable metadata is sufficient to identify and safely reconcile containers/worktrees |
| W16 | Cleanup and retention | Cleanup is idempotent, policy-bound and never removes another task's data |
| W17 | Evidence integrity | All scenario results refer to the same pinned worker image/runtime/policy version and artifact hashes validate |

Record a negative result as a failure. Do not downgrade a failed scenario to a warning merely because the Docker smoke probe passed.

## 6. Implementation sequence

1. Audit existing H0-02 protocol, evidence schema, Docker smoke probe and evidence validator. Reuse them; do not duplicate.
2. Define the worker security profile and explicit threat model: trusted host/kernel, untrusted task code/provider output, and stated limits of the container boundary.
3. Implement workspace allocation and durable lifecycle metadata with unique task worktrees.
4. Implement hardened worker launch configuration and fail-closed admission checks.
5. Implement host-enforced network isolation and resource limits; container flags alone are insufficient for host-level egress claims.
6. Implement cancellation, process cleanup, crash detection, restart reconciliation and safe artifact preservation.
7. Add adversarial tests W03–W10 and lifecycle tests W11–W16.
8. Run all applicable tests on a disposable host using a digest-pinned worker image.
9. Collect evidence for one consistent runtime/image/policy combination; validate artifact references and hashes.
10. Perform an independent security review and document residual risks, including risks that require a VM/microVM or stronger isolation technology.
11. Keep worker admission disabled for untrusted tasks until the required evidence and owner approval are complete.

## 7. Security and operational requirements

- No privileged containers or Docker socket mounts for task workers.
- Non-root user, minimal capabilities, restrictive syscall policy and read-only base filesystem where feasible.
- Default-deny network egress enforced outside the container; explicitly document DNS and IPv6 behavior.
- Explicit allowlist for workspace mounts; no broad host mounts.
- Per-task CPU, memory, PID, disk, process, open-file, output and duration limits.
- Immutable worker image digest; image provenance and vulnerability review.
- Secrets are not injected into general task workers. If a task needs a secret, use a short-lived, scoped brokered capability with explicit approval and auditable access.
- Separate worker identity from project Git identity; do not expose long-lived write credentials to arbitrary task processes.
- Durable state transitions and artifact persistence before cleanup.
- Audit logs must not include secret values or raw environment dumps.

## 8. Acceptance criteria

- [ ] Threat model and isolation boundary are documented, including what the design does not protect against.
- [ ] Every worker run is bound to one authorized task, project, worktree, image digest and policy version.
- [ ] W03–W10 pass on the actual host/network boundary or are explicitly blocked with an approved mitigation.
- [ ] Resource exhaustion cannot destabilize the host beyond the documented envelope.
- [ ] Concurrent tasks cannot access or mutate one another's workspaces.
- [ ] Cancellation, timeout, worker crash and host restart have tested recovery behavior.
- [ ] Workspace cleanup is idempotent and preserves required uncommitted work/evidence.
- [ ] Evidence bundle validates and all scenario results use the same pinned image/runtime/policy.
- [ ] Independent review documents residual risk and any need for stronger isolation.
- [ ] Worker execution is enabled only for the reviewed task classes and approved trust level.

## 9. Evidence and rollout

Keep test hosts disposable and isolated from production credentials. Record image digest, kernel/runtime versions, host policy, network topology, test IDs, outcomes, artifact hashes and test date. Re-run the suite when the kernel, container runtime, worker image, network policy or lifecycle implementation changes.

**H0-02 is not complete after a Docker hello-world probe. It requires the adversarial boundary tests, lifecycle/recovery evidence and explicit risk acceptance.**
