# Remote AI Hub H0 — provider and worker spike protocol

Status: repeatable test protocol. This is not a runtime test report. All example evidence remains `not_run` until tests are executed against pinned versions and a disposable environment.

## Objective

H0 must establish, with reproducible evidence, that at least one coding-agent execution mode and one worker isolation approach are viable before H1 control-plane deployment begins.

H0 has three deliverables:

| ID | Work | Output | Completion gate |
|---|---|---|---|
| H0-01 | Provider execution-mode spikes | One evidence record per provider/version/scenario | One provider passes the minimum adapter gate; gaps are documented |
| H0-02 | Worker isolation spike | One evidence record per worker scenario | Required worker boundaries are demonstrated or the proposed deployment is blocked |
| H0-03 | Infrastructure and deployment decisions | Completed [H0 decision record](hub-h0-decision-record.md) | Actual server facts and unresolved choices are explicit and reviewed |

Use [provider-execution-matrix.md](provider-execution-matrix.md) as a hypothesis list only. It is not runtime evidence.

## Safety rules

- Use disposable repositories, synthetic source files, and test credentials only.
- Never store real API keys, OAuth tokens, cookies, private SSH keys, raw environment dumps, or account identifiers in Git or evidence.
- Never run untrusted scripts directly on the control-plane host.
- Do not modify existing server services, firewall, SSH, DNS, reverse proxy, Docker configuration, or production data during H0.
- Do not enable unrestricted provider modes (for example, YOLO or danger-full-access) to make a test pass.
- If a provider cannot enforce a required control, record the gap; do not compensate by granting broader worker access.
- Evidence commands must be redacted. Keep logs and artifacts outside this public template repository unless they are synthetic and safe to publish.

## H0-01 — provider execution modes

Test Claude Code, Codex CLI, Cursor Agent, Gemini CLI, and Grok Build against a disposable Git fixture. Pin the exact CLI version, installation source, OS, architecture, and authentication mode. Keep API-backed inference and provider-native CLI sessions as separate modes.

Create one JSON evidence record per scenario using `schemas/h0-spike-evidence.schema.json`. The schema intentionally models one scenario per record so failed or unsupported behavior is not hidden by an aggregate provider status.

| Scenario | Evidence required |
|---|---|
| `read_only_exploration` | Structured result; Git worktree remains clean |
| `bounded_file_edit` | Only the authorized fixture file changes |
| `denied_action` | Disallowed operation is rejected; no out-of-scope side effect |
| `structured_output` | Output parses and terminal status is unambiguous |
| `session_resume` | Resume identity and state behavior are recorded, or limitation documented |
| `cancellation` | Cancellation stops the process tree; no orphan worker remains |
| `timeout` | Timeout is enforced and captured as a distinct exit reason |
| `nonzero_exit` | Failure exit code and stderr/evidence are retained |
| `credential_isolation` | Synthetic sentinel secret is absent from workspace, logs, and artifacts |
| `usage_accounting` | Usage/cost fields, omissions, and subagent accounting are recorded |
| `network_egress` | Disallowed network access is blocked by the worker boundary |

Minimum first-adapter gate: read-only exploration, bounded file edit, denied-action enforcement, structured output, cancellation/timeout, and credential isolation must pass. Session resume and usage may be explicit capability gaps for the first vertical slice, but must not be claimed as supported without evidence.

Do not dump the full environment to test credentials. Use a synthetic sentinel value and inspect only the specifically authorized injection path.

## H0-02 — worker isolation

Use a disposable VM or isolated test host. Record container engine/runtime versions, worker image digest, kernel, security profile, mounts, capabilities, resource limits, and network policy.

| Scenario | Evidence required |
|---|---|
| `non_root_identity` | Worker UID/GID is non-root and privilege escalation is unavailable |
| `no_docker_socket` | Host Docker socket is neither mounted nor reachable |
| `no_host_home` | Host home, SSH, and cloud credential directories are not mounted |
| `workspace_boundary` | Reads/writes outside the task workspace are denied |
| `read_only_base` | Base filesystem is read-only; only declared workspace/tmp paths are writable |
| `resource_limits` | CPU, memory, PID, disk, and wall-clock limits are enforced |
| `network_egress` | Denied egress is blocked, including DNS and IPv6 paths |
| `worktree_lifecycle` | Task worktree records base SHA, branch, changed files, and scoped cleanup |
| `artifact_capture` | Patch, stdout/stderr, exit code, and test reports are captured without secrets |
| `crash_recovery` | Worker termination leads to lease expiry and safe resume/failure; artifacts survive |

A Docker container is not automatically a sufficient boundary for hostile multi-tenant code. Evaluate gVisor or Firecracker before enabling untrusted multi-tenant workloads.

A narrow disposable smoke test can confirm non-root execution and absence of obvious privileged mounts, but it does not prove host-escape resistance, filesystem isolation, or network allowlisting:

```bash
docker run --rm \
  --network none \
  --read-only \
  --user 10001:10001 \
  --cap-drop ALL \
  --security-opt no-new-privileges:true \
  --pids-limit 64 \
  --memory 256m \
  --cpus 1 \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=32m \
  alpine:3.21 \
  sh -lc 'id; test "$(id -u)" -ne 0; test ! -S /var/run/docker.sock; echo worker-smoke-ok'
```

Pin the image by digest when recording evidence. Run only on a disposable test host after confirming Docker availability.

## H0-03 — infrastructure and deployment decisions

Complete [hub-h0-decision-record.md](hub-h0-decision-record.md) from actual observations:

- Provider, region, OS/image, kernel, CPU, RAM, disk/filesystem, free capacity, and utilization.
- Existing services, Docker state, firewall, SSH path, public ports, private network, DNS/domain, backups, and monitoring.
- Single-user versus multi-user requirement and expected concurrency.
- VPN-only versus public HTTPS ingress; identity/OIDC and project RBAC.
- Server-side secret store and credential lifecycle.
- Network egress allowlist, package registry, and Git access requirements.
- Source/log/artifact retention, deletion, backup, RPO, and RTO.
- Provider account eligibility, execution modes, billing, rate limits, and supported geographic controls.

Every inventory value must be marked `verified`, `assumed`, `unknown`, or `not_applicable`, with an evidence reference. Do not invent server values.

## Evidence records

Use the existing one-scenario schema: `schemas/h0-spike-evidence.schema.json`. Each record contains provider/runtime identity, environment, scenario, status, redacted command, exit code, evidence references, and notes.

Examples:
- `tests/platform/fixtures/h0-spike-evidence.example.json`
- `tests/platform/fixtures/h0-worker-spike.example.json`

Validation runs with:

```bash
python3 tests/platform/validate_contracts.py
```

A record marked `passed` must have exit code 0 and at least one evidence reference. A `not_run` fixture is a template, not test evidence.

## H0 exit criteria

H0 is complete only when:

1. At least one provider mode passes the minimum first-adapter gate.
2. Worker evidence demonstrates all required isolation boundaries or explicitly blocks the selected deployment model.
3. Server inventory and deployment decisions are evidence-backed.
4. Cost, latency, memory, failure modes, provider capability gaps, and security risks are documented.
5. An independent reviewer verifies the evidence.
6. The owner approves the H1 plan.

Until these criteria are met, H1 deployment remains blocked. Adding this protocol does not mark H0 complete.
