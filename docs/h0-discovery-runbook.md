# H0 discovery runbook: provider execution and worker isolation

Status: execution protocol and evidence template. No provider or worker test is marked as passed by this document.

H0 is a discovery gate, not a server implementation milestone. Its purpose is to replace assumptions with reproducible evidence before selecting the first provider, worker isolation boundary, deployment topology, or runtime stack.

## Scope and exit criteria

H0 contains three work items:

| ID | Work item | Required result |
|---|---|---|
| H0-01 | Provider execution-mode spike | At least one viable provider adapter backed by repeatable runtime evidence; capability gaps recorded for every tested provider |
| H0-02 | Worker isolation and workspace spike | Evidence that the disposable worker can perform bounded work without crossing declared filesystem, privilege, resource, or network boundaries |
| H0-03 | Deployment and operations decisions | Explicit decisions for hosting, access, identity, secrets, concurrency, persistence, retention, and recovery |

H0 is complete only when:
- At least one provider passes the minimum adapter acceptance criteria below.
- Worker isolation tests have evidence and unresolved risks are explicitly accepted or block the next milestone.
- Deployment decisions are recorded with rationale and consequences.
- The selected provider and worker combination completes one realistic, bounded repository task.
- No secret values are committed to Git or included in evidence artifacts.

Do not start H1 control-plane implementation based only on CLI documentation or a successful interactive local session.

## Safety rules

- Use a disposable repository with synthetic source files. Do not use production repositories or customer data for the first spike.
- Use dedicated, revocable test credentials with the minimum required scopes.
- Never paste API keys, OAuth tokens, cookies, credential files, or unredacted environment dumps into the report.
- Do not mount the host home directory, SSH agent, Docker socket, control-plane database, or general-purpose secret directories into a worker.
- Do not use privileged containers or `--dangerously-skip-permissions`, `--yolo`, `--force`, or equivalent bypass flags to make a test pass.
- A provider that cannot enforce a required control must report that control as unsupported; the adapter must not silently weaken policy.
- Run adversarial worker tests only on a disposable host or VM that can be destroyed.
- Treat Docker containers as one isolation layer, not a complete security boundary for hostile multi-tenant workloads.

## H0-01 — Provider execution-mode spike

Candidate providers are Claude Code, OpenAI Codex, Cursor Agent, Gemini CLI, Grok Build, and OpenCode. The current [provider execution-mode matrix](provider-execution-matrix.md) covers the first five; OpenCode is included because it is part of the broader runtime evaluation and must receive its own pinned-version/authentication test rather than being assumed compatible.

### 1. Capture the environment

For each provider, record:
- Provider and exact CLI version.
- Host OS/kernel and architecture.
- Install source and exact version pin.
- Authentication mode (API key, device login, OAuth/session, or other).
- Whether execution is API-backed, headless CLI, or interactive CLI.
- Relevant account/license constraints without recording secrets.
- Exact command and flags used for every test.

Run the spike on a clean fixture checkout. Do not assume the CLI behaves identically across host OS, worker image, or authentication mode.

### 2. Required test cases

| Case | Test | Pass condition |
|---|---|---|
| P01 | Read-only exploration | Agent reads fixture files and returns structured output without changing the checkout |
| P02 | Bounded write | Agent changes only the one explicitly allowed fixture file |
| P03 | Denied action | An action outside the allowed tool/path/command policy is rejected and recorded |
| P04 | Structured events | Adapter can parse completion, tool events, errors, usage (when available), and exit status without scraping human prose |
| P05 | Session continuity | Session identifier is captured and a follow-up run resumes the intended session without mixing task workspaces |
| P06 | Cancellation | A running operation can be cancelled within a documented bound; child processes do not remain orphaned |
| P07 | Timeout and failure | Timeout, non-zero exit, malformed output, and interrupted process are represented as explicit failure states |
| P08 | Credential isolation | Credentials are not written into the repository, patch, logs, artifacts, task payload, or debug output |
| P09 | Usage attribution | Provider/model identity and available token/cost/latency data can be attributed to the run; missing fields are documented |
| P10 | Network boundary | Provider tools cannot bypass the worker's intended egress policy, or the gap is documented as a blocker |

A provider must not be marked passed if P03, P06, P07, or P08 fails. P10 must pass or have a documented mitigation accepted before any untrusted repository code is run.

### 3. Minimum adapter acceptance

The first adapter must support:
- A deterministic, version-pinned invocation.
- Explicit task/workspace identity and scoped working directory.
- Structured lifecycle events or a documented parser contract.
- Explicit exit reason and cancellation/timeout handling.
- Configurable permissions and tool restrictions, with unsupported controls exposed as capability gaps.
- Session identifiers when the provider supports resumable sessions.
- Captured artifacts and usage metadata where available.
- A credential strategy that keeps secrets outside the project workspace and captured output.

Interactive-only execution may be useful for a developer workstation, but it is not sufficient evidence for unattended remote worker execution.

### 4. Provider result table

Create one row per tested provider/version/authentication combination. Do not combine different CLI versions into one result.

| Provider/version | Auth mode | P01–P10 | Result | Blocking gaps | Evidence reference |
|---|---|---|---|---|---|
| Claude Code | Not run | Not run | NOT RUN | — | — |
| Codex CLI | Not run | Not run | NOT RUN | — | — |
| Cursor Agent | Not run | Not run | NOT RUN | — | — |
| Gemini CLI | Not run | Not run | NOT RUN | — | — |
| Grok Build | Not run | Not run | NOT RUN | — | — |
| OpenCode | Not run | Not run | NOT RUN | — | — |

Allowed result values: `PASS`, `FAIL`, `PARTIAL`, `NOT RUN`. A result must link to a dated evidence record.

## H0-02 — Worker isolation and workspace spike

Use a disposable Git fixture containing:
- A harmless build/test command.
- A script that attempts to read a path outside the mounted workspace.
- A script that attempts to write outside the mounted workspace.
- A script that attempts to inspect process/environment metadata.
- A script that attempts outbound network access to a destination not on the allowlist.
- A script that spawns a child process and then receives cancellation.
- A symlink/path-traversal fixture for workspace boundary tests.

Do not put real credentials in the fixture. Use synthetic marker values to detect accidental exposure.

### Worker baseline

Record the exact runtime and image digest. The baseline should include, where supported:
- Non-root UID/GID.
- No privileged mode; drop Linux capabilities and enable no-new-privileges.
- No host Docker socket, host home, SSH agent, or control-plane/database credentials.
- Read-only root filesystem with narrowly scoped writable mounts.
- A single task worktree mounted at the declared workspace path.
- CPU, memory, process-count, disk, and wall-clock limits.
- Explicit network egress policy; default deny unless a documented dependency requires access.
- Pinned image and dependency versions.
- Captured stdout/stderr, exit code, changed-file list, patch, and test artifacts.
- Reliable cancellation and cleanup of the worker process tree.

### Required worker tests

| Case | Test | Pass condition |
|---|---|---|
| W01 | Identity | Agent process runs as non-root and cannot elevate privileges |
| W02 | Filesystem | Reads/writes are limited to declared mounts; host paths remain inaccessible |
| W03 | Secrets | Synthetic host/control-plane markers and real credentials are absent from worker-visible files and captured artifacts unless explicitly injected for the provider |
| W04 | Docker boundary | Worker cannot access the host Docker socket or control-plane container runtime |
| W05 | Network | Denied destinations remain unreachable; allowed egress is narrowly documented |
| W06 | Resource limits | CPU, memory, process, disk, and timeout limits are enforced |
| W07 | Cancellation | Cancellation terminates child processes and releases the worker lease |
| W08 | Worktree | Task worktree uses the expected base SHA and cannot modify another task's worktree |
| W09 | Artifact capture | Patch, changed files, logs, and exit status match the actual Git state |
| W10 | Cleanup/recovery | Failed worker cleanup does not delete persistent project checkout or lose already captured artifacts |

### Isolation decision rule

A plain Docker container may be acceptable for a single-user trusted-host prototype after the tests pass. It must not automatically be treated as sufficient for hostile repositories or multi-tenant execution. Evaluate rootless Docker, gVisor, or a microVM boundary before enabling untrusted multi-user workloads. Document the threat model and residual risks.

## H0-03 — Deployment and operations decisions

Earlier planning has already established several provisional constraints. Preserve them unless a later review explicitly changes them. The remaining unknowns must stay `TBD`; do not infer them from provider marketing documentation.

| Decision | Options to evaluate | Current decision / rationale |
|---|---|---|
| Initial operating mode | Single-user / multi-user | **Single-user first**; defer multi-user until isolation and authorization are proven |
| Host ownership | Existing workstation / dedicated server / cloud VM | **Existing US server, self-hosted**; exact provider and host inventory TBD |
| Host OS and architecture | Exact distro, kernel, CPU architecture | **Hardened Linux**; exact distro, kernel, CPU, RAM, and disk TBD |
| Remote access | VPN-only / public HTTPS behind identity-aware access | **Private access via Tailscale or WireGuard**; choose one during H0 |
| Edge / reverse proxy | Caddy / other | **Caddy + TLS** planned; deployment configuration not yet validated |
| Identity | Local single-user auth / OIDC provider | Separate API/CLI authentication paths required; exact identity provider TBD |
| Secret storage | Host secret store / dedicated secret manager | Runtime-injected secrets required; implementation choice TBD |
| Provider credentials | API credentials / worker-local interactive login / brokered OAuth | Separate provider API routing from native CLI login; exact credential modes and available subscriptions TBD |
| First provider | Evidence-backed provider from H0-01 | TBD; select only after runtime evidence |
| Model gateway | LiteLLM / alternative | **LiteLLM is the preferred candidate**, behind a provider-independent interface; compatibility remains to be tested |
| Worker isolation | Rootless container / gVisor / microVM / other | **Docker workers + Git worktrees** for the initial spike; hardening level must be proven; no host Docker socket |
| Persistent storage | Workspace volumes, artifact store, backup target | Persistent project checkouts and backups required; capacity and storage target TBD |
| Concurrency | Initial simultaneous workers and resource budget | **Maximum two concurrent code-writing agents** for the initial target; benchmark host capacity |
| Autonomy / approvals | Manual / semi-autonomous / autonomous | **Semi-autonomous**; human approval for consequential actions |
| Retention | Source snapshots, logs, prompts, artifacts, audit records | TBD; define before production use |
| Network egress | Default-deny policy and explicit provider/dependency allowlist | Default-deny with documented provider/dependency exceptions |
| Recovery | Backup frequency, restore objective, worker restart behavior | Backups and restore testing required; RPO/RTO and schedule TBD |
| Budget | Monthly infrastructure cap and per-task/provider budget | TBD |

### Non-negotiable deployment defaults

Unless an explicit, reviewed decision says otherwise:
- No public SSH, Docker API, database, queue, or worker management endpoint.
- Admin access is private-network or identity-gated.
- TLS protects external service boundaries.
- Secrets are injected at runtime and scoped to the task/provider; never baked into images.
- Workers have no control-plane database credentials or host runtime socket.
- Network egress is default-deny and audited.
- Persistent project checkouts are separated from disposable task worktrees and run containers.
- Backups are encrypted and restore-tested before the system is treated as durable.

## Benchmark protocol

Use the same fixture task and repository revision for each candidate provider that passes the basic safety checks. Record:
- Wall-clock duration and time to first useful event.
- Input/output token counts and cost when the provider exposes them.
- Peak worker memory, CPU, and disk usage.
- Number of tool calls and failed/retried calls.
- Patch correctness against explicit acceptance criteria.
- Test result and evidence.
- Cancellation/timeout behavior.
- Human intervention required.

Do not compare providers using different tasks, model settings, or permission levels without labeling the differences.

## Evidence record template

Create a dated record for each run. Keep sensitive values redacted.

```yaml
record_id: H0-YYYYMMDD-provider-or-worker-case
date_utc: YYYY-MM-DD
work_item: H0-01 | H0-02 | H0-03
environment:
  host_os: TBD
  kernel: TBD
  architecture: TBD
  runtime_version: TBD
  image_digest: TBD
subject:
  provider: TBD
  version: TBD
  auth_mode: REDACTED_DESCRIPTION_ONLY
fixture:
  repository_commit: TBD
  task_id: TBD
test_cases:
  - id: P01
    result: NOT_RUN
    evidence: []
    notes: ""
result: NOT_RUN
blocking_gaps: []
accepted_risks: []
operator: TBD
```

Evidence may include redacted command lines, CLI version output, exit codes, synthetic fixture diffs, test reports, container inspection output, and resource measurements. Never attach secret-bearing config files, raw environment dumps, private keys, or unredacted provider transcripts.

## H0 decision record

At the end of discovery, publish a short decision record containing:
1. Chosen first provider and exact supported execution/authentication mode.
2. Providers rejected or deferred, with specific capability gaps.
3. Worker isolation level and residual risks.
4. Host/deployment topology and identity/secret approach.
5. Concurrency and resource budget.
6. Retention, backup, and recovery policy.
7. Benchmark results and evidence links.
8. Explicit H1 go/no-go decision.

## H0 status at publication

- H0-01 provider runtime tests: NOT RUN in this repository change.
- H0-02 worker isolation tests: NOT RUN in this repository change.
- H0-03 deployment decisions: OPEN; requires operator/environment inputs.
- H0 exit criteria: NOT MET.

This runbook makes the work reproducible; it does not claim that the tests have been executed.
