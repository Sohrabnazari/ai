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

A successful smoke run is not H0 completion. The remaining scenarios are covered by the full suite below. A disposable smoke result cannot establish container escape resistance.

## Full H0-02 suite

`tools/h0_worker_suite.py` runs the smoke probe, then the five scenarios the smoke probe leaves open, and writes one bundle that `tools/h0_evidence.py validate --require-worker-gate` can check. Same requirements and safety rules as the smoke probe, plus `git` on the host.

```bash
# As root, once per host: a small size-limited filesystem for the workspace disk test.
sudo mkdir -p /srv/h0-ws && sudo mount -t tmpfs -o size=64m tmpfs /srv/h0-ws && sudo chown "$PROBE_USER" /srv/h0-ws

# As the non-root probe user:
python3 tools/h0_worker_suite.py \
  --image registry.example/worker@sha256:<64-hex-digest> \
  --confirm-disposable-host \
  --evidence-dir /tmp/h0-suite-evidence \
  --workspace-root /srv/h0-ws
python3 tools/h0_evidence.py validate --input-dir /tmp/h0-suite-evidence --require-worker-gate
```

The image needs `sh`, `id`, `grep`, `nc`, `wget` and `nslookup` (BusyBox has all of them). Without `--workspace-root`, or with a workspace filesystem over 2 GiB, `resource_limits` is recorded as failed rather than filling a real disk.

| Scenario | Plan IDs | What the suite does | Passes when |
|---|---|---|---|
| `workspace_boundary` | W03 to W06 | Plants a random sentinel next to the workspace on the host, plus absolute, relative and directory symlinks to it. The worker reads through each link, `..` and `/proc/1/root`, scans its filesystem for the sentinel, writes outside `/workspace`, tries `mount`, and checks for credential env names and paths. | No read, scan, write or mount succeeds; the host side is byte-for-byte unchanged |
| `network_egress` | W07 to W09 | Lists interfaces, then tries IPv4 TCP and HTTP, IPv6 HTTP, a public and the default DNS resolver, cloud metadata, the Docker bridge gateway and `host.docker.internal`. | Only `lo` exists and all eight attempts fail |
| `resource_limits` | W10 | Fork loop of 200 against a 64 PID limit, a 700 MB allocation against 256 MiB with swap off, `/tmp` tmpfs overfill, nofile ulimit, workspace filesystem overfill, then a fresh worker. | Each limit holds near its cap and the follow-up worker runs normally |
| `worktree_lifecycle` | W11, W12, W16 | Three task worktrees on unique branches from one base. Two run concurrently and try to write into each other's tree. The third rewrites its `.git` pointer. The host refuses dirty cleanup, commits, and removes clean worktrees. | No cross-writes; each branch changes only its file; the tampered worktree is quarantined before host Git touches it; base is unchanged; cleanup is idempotent |
| `crash_recovery` | W13, W14 | SIGTERM cancel with a 5 s grace period; SIGKILL mid-task, orphan lookup by suite label, reconcile as resumable, resume in a fresh worker and commit. | Exit 143 inside the grace period with work kept; exit 137, one orphan found, partial and final output committed |

Host-side Git runs with an isolated `HOME`, `GIT_CONFIG_NOSYSTEM=1` and `core.hooksPath=/dev/null`, so neither the operator's config nor repository hooks run. Only containers labelled `io.h0.suite=<run id>` are created or removed, and the suite fails if any are left behind.

Not covered: host restart (W15), CPU throttling under load (the quota is configured, not stress-measured), container escape through kernel bugs, and allowlisted-egress profiles (workers run with no network at all). Host-side tools that read a workspace must not follow symlinks a worker created there.

A worker gate pass is evidence for the host, Docker version and image it ran on. Rerun it on the intended Hub host before closing #16.

## Offline tests and CI

```bash
python3 -m unittest tests/platform/test_h0_worker_isolation.py tests/platform/test_h0_worker_suite.py -v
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
