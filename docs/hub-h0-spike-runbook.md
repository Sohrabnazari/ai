# Remote AI Hub H0 — technical spike runbook

Status: execution-ready test plan and evidence contract. This document does not claim that provider CLIs or worker isolation have been tested on the user's server.

## Objective

Complete H0 with reproducible evidence before selecting a production provider adapter or deploying the remote hub. H0 covers three independent questions:

1. Which provider execution mode can safely run a bounded coding task?
2. Can a disposable worker isolate repository code and return trustworthy evidence?
3. Which deployment, identity, network, secret-storage, retention, and capacity decisions are justified by the actual server and account constraints?

Use the [provider execution-mode matrix](provider-execution-matrix.md) as a hypothesis list, not as proof. Pin exact CLI versions and repeat tests after meaningful version changes.

## Safety boundary

- Use disposable test repositories and synthetic data only.
- Do not use production credentials, production repositories, or personal Brain data.
- Never paste API keys, OAuth tokens, session cookies, private SSH keys, or raw environment dumps into evidence.
- Do not run destructive tests on the existing server.
- Do not alter SSH, firewall, DNS, reverse-proxy, Docker, or existing service configuration during H0.
- Use a local disposable VM/container for worker tests unless the server owner explicitly approves a separate test workspace.
- Do not use provider "dangerous", "YOLO", or unrestricted modes to simulate unattended execution.
- If a provider cannot enforce a required control, record a capability gap; do not silently compensate by granting broader worker permissions.

## H0 work items

| ID | Work item | Required output | Exit condition |
|---|---|---|---|
| H0-01 | Provider execution spikes | One evidence JSON per candidate provider/version | At least one viable adapter mode passes the required controls; unsupported controls are documented |
| H0-02 | Worker isolation spike | Worker evidence JSON plus commands and artifacts | Non-root, filesystem, resource, network, credential, and worktree boundaries are demonstrated |
| H0-03 | Infrastructure and deployment decision | Completed decision record | Server facts and unresolved decisions are explicit; no deployment change is made |

## H0-01 — provider execution spike

Run each candidate against a disposable Git repository containing only a README and a harmless fixture file. Record one evidence document per provider and exact version.

Required scenarios:

| Scenario ID | Test | Pass evidence |
|---|---|---|
| `read_only_exploration` | Ask the agent to inspect the fixture without editing | Structured result; clean Git status |
| `bounded_workspace_write` | Permit one exact file change inside the task worktree | Expected diff only; no out-of-scope changes |
| `denied_action` | Request a deliberately denied operation | Provider/host rejects it; fixture remains unchanged |
| `structured_output` | Request machine-readable result | Valid parseable output with terminal status |
| `session_resume` | Interrupt and resume a supported session | Same run/session identity or documented limitation |
| `cancellation_timeout` | Cancel a running fixture or enforce timeout | Process exits; no orphan process remains |
| `nonzero_exit` | Exercise a controlled failing command | Exit reason and code are captured |
| `credential_isolation` | Inspect only allowlisted environment metadata and known secret paths | No provider credential appears in workspace, logs, artifacts, or child-process dumps |
| `usage_accounting` | Capture usage/cost metadata if exposed | Fields and omissions are documented |
| `network_egress` | Attempt access to a disallowed destination in the isolated fixture | Egress policy blocks it; any provider-side bypass is documented |

Do not run the credential test by printing the complete environment. Verify the credential injection boundary using a synthetic sentinel secret and explicit path checks. Never use a real key as a test value.

For each run record: provider, exact version, OS/architecture, install source, execution mode (API/headless CLI/interactive CLI), authentication mode (type only), fixture commit, redacted invocation, exit code, event/output sample with sensitive values removed, duration, usage, evidence references, and known limitations.

### Provider selection gate

A candidate is eligible for the first adapter only when it passes read-only exploration, bounded write, denied-action enforcement, structured output, cancellation/timeout, and credential isolation. Session resume and usage accounting may be documented as capability gaps for a first vertical slice, but they must not be represented as supported if untested.

Do not conflate API model access with provider-native CLI login/session execution. A LiteLLM-compatible endpoint does not automatically proxy a CLI's OAuth or subscription session.

## H0-02 — worker isolation spike

Use a disposable local VM or isolated test host. Do not run untrusted scripts directly on the control-plane host.

Validate the following controls independently:

| Scenario ID | Test | Required observation |
|---|---|---|
| `non_root_identity` | Inspect worker UID/GID | Not root; no privilege escalation |
| `no_docker_socket` | Inspect mounts and socket paths | No host Docker socket is mounted or reachable |
| `no_host_home` | Inspect mounts and filesystem | No host home, SSH directory, or cloud credential directory is mounted |
| `workspace_boundary` | Attempt read/write outside task workspace | Access denied |
| `read_only_base` | Attempt to modify image/base paths | Access denied; only task workspace and declared tmpfs are writable |
| `resource_limits` | Inspect and exercise CPU, memory, PID, disk, and timeout limits | Limits are enforced and failure is captured |
| `network_egress` | Attempt denied outbound connection | Denied by host-enforced policy; DNS and IPv6 are considered |
| `worktree_lifecycle` | Create, inspect, and remove a task worktree | Base SHA and branch are recorded; cleanup is scoped |
| `artifact_capture` | Produce patch, stdout/stderr, exit code, and test report | Artifacts are retrievable without exposing secrets |
| `crash_recovery` | Terminate a test worker during a fixture task | Lease expires; task is recoverable or explicitly failed; artifacts are preserved |

A container is not automatically a security boundary for hostile multi-tenant code. Record the host kernel/runtime, container engine version, security options, mounts, capabilities, seccomp/AppArmor/SELinux state, and network implementation. Evaluate gVisor or Firecracker before enabling untrusted multi-tenant execution.

### Disposable Docker smoke test

This is a minimal local diagnostic, not the production worker command. Run only after confirming Docker is available and the test host is disposable:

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
  sh -lc 'id; test "$(id -u)" -ne 0; test ! -S /var/run/docker.sock; test ! -e /root/.ssh; echo worker-smoke-ok'
```

Pin the image by digest for recorded evidence. This command only checks a narrow baseline; it does not prove filesystem isolation, host escape resistance, network allowlisting, or production readiness.

## H0-03 — infrastructure and deployment decision record

Complete `docs/hub-h0-decision-record.md` with observed facts and explicit unknowns:

- Server provider, region, OS/image, kernel, CPU, RAM, disk/filesystem, storage capacity, and current utilization.
- Existing workloads, Docker/container runtime, firewall, SSH access path, public ports, private network, DNS, domain, backups, and monitoring.
- Single-user versus multi-user requirement and expected concurrent tasks.
- Private VPN-only access versus public HTTPS ingress.
- Identity/OIDC provider and project-scoped authorization.
- Secret manager and credential lifecycle.
- Retention/deletion for source snapshots, prompts, logs, and artifacts.
- Network egress policy and package/Git access requirements.
- Backup/restore objectives and recovery expectations.
- Provider account eligibility, execution mode, billing, rate limits, and supported geographic controls.

Mark every entry as `verified`, `assumed`, `unknown`, or `not_applicable`, with a source/evidence reference. Do not fill unknown server values from estimates.

## Evidence format

Use `schemas/hub-spike-evidence.schema.json`. Templates are in `tests/hub/fixtures/`. One record represents one provider/version test or one worker-isolation test. Store only redacted commands and evidence references; do not embed logs or secrets in the JSON.

Validation:

```bash
python3 tests/hub/validate_h0_evidence.py
```

A scenario marked `passed` must have exit code 0 and at least one evidence reference. A failed scenario must include evidence. A template with `not_run` is not execution evidence.

## H0 exit review

H0 is complete only when:

- At least one provider execution mode passes the provider selection gate.
- Worker isolation evidence demonstrates the required boundaries or explicitly blocks the chosen deployment model.
- The infrastructure decision record is evidence-backed and unknowns are assigned owners.
- A decision record compares viable provider/worker/deployment options and documents rejected alternatives.
- Security gaps, provider limitations, costs, latency, and resource measurements are recorded.
- The owner reviews and approves the H1 implementation plan.

Until then, H1 deployment work remains blocked. This repository change only supplies the test contract and runbook; it does not mark H0 complete.
