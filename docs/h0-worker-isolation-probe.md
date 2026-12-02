# H0-02 Docker worker-isolation smoke probe

Status: implemented as an opt-in local smoke utility. It is not a container escape test, a hostile-code security assessment, or proof of production worker isolation.

## Purpose

The H0 protocol already defines ten worker scenarios. The existing Workspace Manager conformance contract and H0 evidence schema remain canonical. This utility adds a narrow executable probe for the controls that can be checked safely in a disposable Docker environment without installing software, pulling images, or changing host services.

## Requirements

- Disposable Linux test host; do not run against a production or shared multi-tenant Docker host.
- Docker CLI and a reachable daemon.
- A worker image already present locally and referenced by immutable digest: `name@sha256:<64 lowercase hex>`.
- The image must contain `sh`, `id`, and `grep`.
- Invoke as a non-root host user. The worker runs with that host UID/GID.
- Docker daemon access is privileged. Review the command and use a dedicated disposable host/account.

## Commands

Check daemon availability and local image identity without creating a container:

```bash
python3 tools/h0_worker_isolation.py doctor \
  --image registry.example/worker@sha256:<64-hex-digest>
```

Run the smoke test only after reviewing the host boundary:

```bash
python3 tools/h0_worker_isolation.py smoke \
  --image registry.example/worker@sha256:<64-hex-digest> \
  --confirm-disposable-host \
  --evidence-dir /tmp/h0-worker-evidence
```

The image must already exist locally. The tool never pulls an image. It does not build images, change Docker daemon settings, create networks/volumes, mount the Docker socket, or modify host services. It creates one uniquely named container, inspects its effective configuration, starts it, and removes only that container in a cleanup path.

## Controls checked

| Scenario | Probe | Evidence status |
|---|---|---|
| `non_root_identity` | Container UID is non-zero; effective Linux capabilities are zero; no-new-privileges is set | Passed only if runtime checks succeed |
| `no_docker_socket` | No Docker socket mount; conventional socket path absent in container | Passed only if both checks succeed |
| `no_host_home` | Only the synthetic workspace bind mount is allowed; no host home/SSH mount | Passed only if Docker inspect confirms |
| `workspace_boundary` | Only declared mount targets and a workspace write are checked | `not_supported`; adversarial path traversal/symlink tests remain unrun |
| `read_only_base` | Root filesystem write attempt is rejected | Passed only if runtime check succeeds |
| `resource_limits` | PID, memory, and CPU limits are inspected | `not_supported`; disk/wall-clock and exhaustion enforcement remain untested |
| `network_egress` | Network mode is configured as `none` | `not_supported`; host-level egress and bypass attempts are not tested |
| `worktree_lifecycle` | Persistent checkout, task worktree, cancellation, and cleanup | Not covered by this smoke probe |
| `artifact_capture` | Redacted smoke artifact and scenario evidence files are written with mode 0600 | Passed only when `--evidence-dir` is supplied and files are created |
| `crash_recovery` | Worker interruption, lease expiry, resume, and recovery | Not covered by this smoke probe |

The container is created with network mode `none`, read-only root filesystem, current non-root UID/GID, all Linux capabilities dropped, no-new-privileges, PID/memory/CPU limits, a bounded tmpfs, and exactly one writable synthetic workspace bind mount.

The probe verifies configuration and a small in-container behavior test. It does not test workspace escape attempts, malicious kernel behavior, DNS/IPv6 bypasses, disk exhaustion, CPU/memory exhaustion, host namespace escape, gVisor/Firecracker, or multi-tenant isolation.

## Evidence

When `--evidence-dir` is supplied, the utility writes one JSON record per emitted scenario plus a redacted artifact under `artifacts/`, using the existing `schemas/h0-spike-evidence.schema.json` contract. Passed records link to the artifact by relative reference and SHA-256. Files are created exclusively with mode 0600; existing evidence files are never overwritten. Keep real evidence outside this public repository and review it before sharing.

A successful smoke run is not H0 completion. H0-02 still requires the remaining scenarios in `docs/h0-spike-protocol.md`, including adversarial workspace boundary, resource exhaustion, worktree lifecycle, crash recovery, and a separate network-egress/bypass test. A disposable smoke result cannot establish container escape resistance.

## Offline tests and CI

```bash
python3 -m unittest tests/platform/test_h0_worker_isolation.py -v
```

The tests use mocked Docker responses and do not require Docker, pull images, launch containers, or contact a provider. CI therefore validates command construction and evidence handling, not real worker isolation.

## Safety and acceptance boundary

- No host shell invocation; Docker is called with argument arrays.
- No image pull; the supplied reference must be digest-pinned and already local.
- Host Docker CLI receives a minimal environment; provider API keys and proxy variables are not forwarded.
- No environment variables or raw Docker stderr are written to evidence.
- Smoke requires explicit `--confirm-disposable-host` and rejects a root host user.
- Evidence files are owner-only and exclusive-create.
- The tool does not authorize H1 or mark H0 complete.
