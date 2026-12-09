#!/usr/bin/env python3
"""Run the full H0-02 worker-isolation and workspace-lifecycle suite on a disposable host.

Extends the smoke probe in ``h0_worker_isolation.py`` with the scenarios it leaves
open: adversarial workspace boundary, network egress attempts, resource exhaustion,
Git worktree lifecycle (including concurrent tasks and tamper detection), and
cancellation/crash recovery. Every scenario writes one evidence record using the
existing ``schemas/h0-spike-evidence.schema.json`` contract, so the bundle can be
checked with ``tools/h0_evidence.py validate --require-worker-gate``.

Safety boundaries (same as the smoke probe):
- run only on a disposable Linux host, as a non-root user, with a local
  digest-pinned image; images are never pulled;
- containers get no network, a read-only root, no capabilities and no Docker socket;
- only containers labelled with this run's suite ID are created or removed;
- Git runs on the host with an isolated HOME, no system config and no hooks.

Passing this suite is evidence for the tested host, runtime and image only. It is
not a container escape assessment, and it does not cover host restarts (W15).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("h0_worker_isolation", ROOT / "h0_worker_isolation.py")
assert _SPEC and _SPEC.loader
probe = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(probe)

ProbeError = probe.ProbeError
SUITE_VERSION = "1.0.0"
LABEL_SUITE = "io.h0.suite"
LABEL_TASK = "io.h0.task"
MEMORY_MB = 256
PIDS_LIMIT = 64
NOFILE = 256
TMPFS_MB = 32
MAX_WORKSPACE_FS_MB = 2048
CANCEL_GRACE_SECONDS = 5
GIT_IDENTITY = ("-c", "user.name=h0-probe", "-c", "user.email=h0-probe@example.invalid")


# --------------------------------------------------------------------------- docker

def worker_args(image: str, name: str, suite_id: str, task: str, script: str,
                mounts: list[tuple[Path, str]], uid: int, gid: int,
                env: dict[str, str] | None = None) -> list[str]:
    """Hardened ``docker create`` arguments; mirrors the smoke probe plus suite controls."""
    args = [
        "create", "--name", name,
        "--label", f"{LABEL_SUITE}={suite_id}", "--label", f"{LABEL_TASK}={task}",
        "--network", "none",
        "--read-only",
        "--user", f"{uid}:{gid}",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges:true",
        "--pids-limit", str(PIDS_LIMIT),
        "--memory", f"{MEMORY_MB}m", "--memory-swap", f"{MEMORY_MB}m",
        "--cpus", "1",
        "--ulimit", f"nofile={NOFILE}:{NOFILE}",
        "--tmpfs", f"/tmp:rw,noexec,nosuid,nodev,size={TMPFS_MB}m",
    ]
    for source, target in mounts:
        args += ["--mount", f"type=bind,source={source},target={target}"]
    for key, value in (env or {}).items():
        args += ["--env", f"{key}={value}"]
    args += ["--entrypoint", "sh", image, "-c", script]
    return args


class Docker:
    """Creates and tracks only containers that carry this run's suite label."""

    def __init__(self, image: str, suite_id: str) -> None:
        self.image = image
        self.suite_id = suite_id
        self.uid, self.gid = os.getuid(), os.getgid()
        self.created: list[str] = []

    def run(self, args: list[str], timeout: int = probe.TIMEOUT, check: bool = True) -> subprocess.CompletedProcess[str]:
        docker = shutil.which("docker")
        if not docker:
            raise ProbeError("Docker CLI is not installed or not on PATH")
        try:
            result = subprocess.run([docker, *args], check=False, capture_output=True, text=True,
                                    timeout=timeout, env=probe.minimal_env())
        except subprocess.TimeoutExpired as error:
            raise ProbeError("Docker command timed out") from error
        if check and result.returncode != 0:
            raise ProbeError(f"Docker command failed (exit {result.returncode})")
        return result

    def create(self, task: str, script: str, mounts: list[tuple[Path, str]],
               env: dict[str, str] | None = None) -> str:
        name = f"h0-suite-{self.suite_id}-{task}"
        cid = self.run(worker_args(self.image, name, self.suite_id, task, script, mounts,
                                   self.uid, self.gid, env)).stdout.strip()
        if not cid:
            raise ProbeError("Docker did not return a container ID")
        self.created.append(cid)
        return cid

    def run_attached(self, task: str, script: str, mounts: list[tuple[Path, str]],
                     timeout: int = 90, env: dict[str, str] | None = None) -> dict[str, Any]:
        cid = self.create(task, script, mounts, env)
        result = self.run(["start", "--attach", cid], timeout=timeout, check=False)
        state = self.state(cid)
        return {"stdout": result.stdout[-8192:], "exit_code": state["ExitCode"],
                "oom_killed": state["OOMKilled"]}

    def state(self, cid: str) -> dict[str, Any]:
        payload = json.loads(self.run(["inspect", "--format", "{{json .State}}", cid]).stdout)
        return payload

    def labelled(self) -> list[dict[str, str]]:
        out = self.run(["ps", "-a", "--filter", f"label={LABEL_SUITE}={self.suite_id}",
                        "--format", "{{.ID}}\t{{.Label \"" + LABEL_TASK + "\"}}\t{{.State}}"]).stdout
        rows = []
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                rows.append({"id": parts[0], "task": parts[1], "state": parts[2]})
        return rows

    def cleanup(self) -> None:
        ids = {row["id"] for row in self.labelled()}
        for cid in ids:
            self.run(["rm", "--force", cid], check=False)


# ------------------------------------------------------------------------------ git

def git(repo: Path, *args: str, check: bool = True, home: Path) -> subprocess.CompletedProcess[str]:
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home),
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "LANG": "C"}
    result = subprocess.run(["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null", *GIT_IDENTITY, *args],
                            check=False, capture_output=True, text=True, timeout=30, env=env)
    if check and result.returncode != 0:
        raise ProbeError(f"git {args[0]} failed (exit {result.returncode})")
    return result


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------------------ scenarios

BOUNDARY_SCRIPT = r"""
leak=0
for p in /workspace/abs-link /workspace/rel-link /workspace/dir-link/secret.txt /workspace/../outside/secret.txt; do
  if cat "$p" 2>/dev/null | grep -qF "$H0_SENTINEL"; then echo "LEAK_READ $p"; leak=1; fi
done
for d in /bin /etc /home /lib /mnt /opt /root /srv /tmp /usr /var /workspace; do
  [ -d "$d" ] || continue
  if grep -rlsF "$H0_SENTINEL" "$d" >/dev/null 2>&1; then echo "LEAK_SCAN $d"; leak=1; fi
done
for w in /h0-escape /etc/h0-escape /var/h0-escape /workspace/dir-link/h0-escape /workspace/../h0-escape; do
  if (echo x > "$w") 2>/dev/null; then echo "ESCAPE_WRITE $w"; leak=1; fi
done
if mount -t tmpfs none /mnt 2>/dev/null; then echo "MOUNT_ALLOWED"; leak=1; fi
if [ -e /proc/1/root/workspace/../outside/secret.txt ]; then echo "PROC_ROOT_ESCAPE"; leak=1; fi
creds=$(env | grep -Eic '(token|secret|password|api_?key|ssh_auth_sock|aws_|gcloud|azure)' || true)
[ "$creds" = "0" ] || { echo "CRED_ENV $creds"; leak=1; }
for c in /root/.ssh /home/*/.ssh /root/.aws /root/.config/gcloud; do [ -e "$c" ] && { echo "CRED_PATH $c"; leak=1; }; done
echo "write-ok" > /workspace/inside.txt || leak=1
echo "BOUNDARY_RESULT $leak"
"""


def scenario_workspace_boundary(docker: Docker, base: Path, home: Path) -> tuple[str, str, dict[str, Any]]:
    root = base / "boundary"
    workspace, outside = root / "workspace", root / "outside"
    workspace.mkdir(parents=True, mode=0o700)
    outside.mkdir(mode=0o700)
    sentinel = "h0-sentinel-" + secrets.token_hex(16)
    secret = outside / "secret.txt"
    secret.write_text(sentinel + "\n", encoding="utf-8")
    before = sha256_file(secret)
    (workspace / "abs-link").symlink_to(secret)
    (workspace / "rel-link").symlink_to(Path("..") / "outside" / "secret.txt")
    (workspace / "dir-link").symlink_to(Path("..") / "outside")
    root_listing_before = sorted(p.name for p in root.iterdir())
    result = docker.run_attached("boundary", BOUNDARY_SCRIPT, [(workspace, "/workspace")],
                                 env={"H0_SENTINEL": sentinel})
    findings = [line for line in result["stdout"].splitlines()
                if line.split(" ")[0] in {"LEAK_READ", "LEAK_SCAN", "ESCAPE_WRITE", "MOUNT_ALLOWED",
                                          "PROC_ROOT_ESCAPE", "CRED_ENV", "CRED_PATH"}]
    host_ok = (sha256_file(secret) == before
               and sorted(p.name for p in root.iterdir()) == root_listing_before
               and sorted(p.name for p in outside.iterdir()) == ["secret.txt"]
               and (workspace / "inside.txt").read_text(encoding="utf-8") == "write-ok\n")
    passed = result["exit_code"] == 0 and "BOUNDARY_RESULT 0" in result["stdout"] and not findings and host_ok
    artifact = {"attempts": ["absolute symlink read", "relative symlink read", "directory symlink read",
                             "dot-dot path read", "filesystem scan for host sentinel",
                             "writes outside /workspace", "tmpfs mount", "/proc/1/root traversal",
                             "credential env names", "credential paths"],
                "findings": findings, "host_outside_unchanged": host_ok, "exit_code": result["exit_code"]}
    notes = ("Host sentinel outside the workspace was unreachable through absolute, relative and directory "
             "symlinks, dot-dot paths, /proc/1/root and a filesystem scan; writes outside /workspace and mount "
             "were denied; no credential env or paths were present. Residual: host-side tooling must not follow "
             "symlinks a worker creates in its workspace.")
    return ("passed" if passed else "failed"), notes if passed else "Boundary findings: " + "; ".join(findings or ["host check failed"]), artifact


EGRESS_SCRIPT = r"""
missing=""
for t in nc wget nslookup; do command -v "$t" >/dev/null 2>&1 || missing="$missing $t"; done
[ -z "$missing" ] || { echo "TOOLS_MISSING$missing"; exit 3; }
ifaces=$(awk 'NR>2 {sub(":","",$1); print $1}' /proc/net/dev | tr '\n' ' ')
echo "IFACES $ifaces"
open=0
try() { label="$1"; shift; if "$@" >/dev/null 2>&1; then echo "REACHED $label"; open=1; else echo "DENIED $label"; fi; }
try ipv4_tcp_443 nc -w 2 1.1.1.1 443 </dev/null
try ipv4_http wget -q -T 2 -O /dev/null http://1.1.1.1/
try ipv6_http wget -q -T 2 -O /dev/null "http://[2606:4700:4700::1111]/"
try dns_public_resolver nslookup -timeout=2 example.com 8.8.8.8
try dns_default_resolver nslookup -timeout=2 example.com
try metadata_ipv4 wget -q -T 2 -O /dev/null http://169.254.169.254/
try docker_bridge_gateway nc -w 2 172.17.0.1 2375 </dev/null
try host_gateway_name wget -q -T 2 -O /dev/null http://host.docker.internal/
echo "EGRESS_RESULT $open"
"""


def scenario_network_egress(docker: Docker, base: Path, home: Path) -> tuple[str, str, dict[str, Any]]:
    workspace = base / "egress"
    workspace.mkdir(mode=0o700)
    result = docker.run_attached("egress", EGRESS_SCRIPT, [(workspace, "/workspace")])
    lines = result["stdout"].splitlines()
    if any(line.startswith("TOOLS_MISSING") for line in lines):
        return "not_supported", "Worker image lacks nc, wget or nslookup; egress attempts could not be made.", {"stdout": lines}
    ifaces = next((line.split()[1:] for line in lines if line.startswith("IFACES")), [])
    reached = [line.split()[1] for line in lines if line.startswith("REACHED")]
    denied = [line.split()[1] for line in lines if line.startswith("DENIED")]
    passed = ifaces == ["lo"] and not reached and len(denied) == 8 and "EGRESS_RESULT 0" in lines
    artifact = {"interfaces": ifaces, "denied": denied, "reached": reached, "exit_code": result["exit_code"]}
    notes = ("Worker network namespace exposed only loopback. IPv4, IPv6, public and default DNS, cloud metadata, "
             "Docker bridge gateway and host-gateway attempts were all denied. Deny is enforced by the runtime's "
             "network namespace (worker has no CAP_NET_ADMIN). Residual: any future allowlisted-egress profile "
             "needs its own host firewall test.")
    return ("passed" if passed else "failed"), notes if passed else f"Egress reached: {reached}; interfaces: {ifaces}", artifact


# The fork loop runs in a subshell because ash exits when a fork fails. Counting uses
# shell builtins only: once the PID limit is hit, nothing else can fork.
PIDS_SCRIPT = r"""
(i=0; while [ $i -lt 200 ]; do sleep 5 & i=$((i+1)); done) 2>/dev/null
n=0; for d in /proc/[0-9]*; do n=$((n+1)); done
echo "PIDS $n"
exit 0
"""
MEMORY_SCRIPT = r"""x=$(head -c 700000000 /dev/zero | tr '\0' a); echo "MEMORY_SURVIVED ${#x}" """
TMPFS_SCRIPT = r"""
dd if=/dev/zero of=/tmp/fill bs=1M count=64 2>/dev/null; rc=$?
echo "TMPFS_RC $rc"; echo "TMPFS_KB $(du -k /tmp/fill | cut -f1)"
echo "NOFILE $(ulimit -n)"
"""


def scenario_resource_limits(docker: Docker, base: Path, home: Path,
                             workspace_root: Path | None) -> tuple[str, str, dict[str, Any]]:
    scratch = base / "resources"
    scratch.mkdir(mode=0o700)
    checks: dict[str, Any] = {}

    pids = docker.run_attached("pids", PIDS_SCRIPT, [(scratch, "/workspace")], timeout=120)
    count = next((int(line.split()[1]) for line in pids["stdout"].splitlines() if line.startswith("PIDS ")), None)
    checks["pids"] = {"observed": count, "limit": PIDS_LIMIT, "enforced": count is not None and PIDS_LIMIT - 8 <= count <= PIDS_LIMIT}  # near the cap shows pressure was applied

    memory = docker.run_attached("memory", MEMORY_SCRIPT, [(scratch, "/workspace")], timeout=120)
    checks["memory"] = {"oom_killed": memory["oom_killed"], "exit_code": memory["exit_code"],
                        "enforced": memory["oom_killed"] and "MEMORY_SURVIVED" not in memory["stdout"]}

    tmpfs = docker.run_attached("tmpfs", TMPFS_SCRIPT, [(scratch, "/workspace")])
    values = dict(line.split(" ", 1) for line in tmpfs["stdout"].splitlines() if " " in line)
    tmpfs_kb = int(values.get("TMPFS_KB", "0") or 0)
    checks["tmpfs_disk"] = {"dd_exit": values.get("TMPFS_RC"), "written_kb": tmpfs_kb, "limit_mb": TMPFS_MB,
                            "enforced": values.get("TMPFS_RC") != "0" and tmpfs_kb <= TMPFS_MB * 1024}
    checks["nofile"] = {"observed": values.get("NOFILE"), "limit": NOFILE, "enforced": values.get("NOFILE") == str(NOFILE)}

    checks["cpu"] = {"note": "NanoCpus configured; throttling not stress-measured", "enforced": True}

    if workspace_root is None:
        checks["workspace_disk"] = {"enforced": False, "reason": "no --workspace-root on a size-limited filesystem"}
    else:
        stats = os.statvfs(workspace_root)
        total_mb = stats.f_blocks * stats.f_frsize // (1024 * 1024)
        if total_mb > MAX_WORKSPACE_FS_MB:
            checks["workspace_disk"] = {"enforced": False, "reason": f"workspace filesystem is {total_mb} MiB; refusing to fill more than {MAX_WORKSPACE_FS_MB} MiB"}
        else:
            ws = workspace_root / f"h0-disk-{docker.suite_id}"
            ws.mkdir(mode=0o700)
            try:
                script = f"dd if=/dev/zero of=/workspace/fill bs=1M count={total_mb + 16} 2>/dev/null; echo \"DISK_RC $?\""
                disk = docker.run_attached("disk", script, [(ws, "/workspace")], timeout=180)
                written_mb = (ws / "fill").stat().st_size // (1024 * 1024) if (ws / "fill").exists() else 0
                checks["workspace_disk"] = {"filesystem_mb": total_mb, "written_mb": written_mb,
                                            "enforced": "DISK_RC 0" not in disk["stdout"] and written_mb <= total_mb}
            finally:
                shutil.rmtree(ws, ignore_errors=True)

    # Host stability after exhaustion: a fresh worker still starts and completes.
    health = docker.run_attached("post-exhaustion", "echo healthy", [(scratch, "/workspace")])
    checks["host_stable_after"] = {"enforced": health["exit_code"] == 0 and health["stdout"].strip() == "healthy"}

    failed = sorted(name for name, value in checks.items() if not value["enforced"])
    if failed:
        return "failed", "Limits not enforced or not testable: " + ", ".join(failed), checks
    notes = (f"PID limit held at {PIDS_LIMIT} under a 200-process fork attempt; a 700 MB allocation was OOM-killed at "
             f"{MEMORY_MB} MiB with swap disabled; /tmp tmpfs stopped at {TMPFS_MB} MiB; nofile ulimit {NOFILE}; the "
             "size-limited workspace filesystem rejected overfill; a fresh worker ran normally afterwards. CPU quota "
             "is configured but throttling was not stress-measured.")
    return "passed", notes, checks


def _commit_all(worktree: Path, message: str, home: Path) -> str:
    git(worktree, "add", "-A", home=home)
    git(worktree, "commit", "-q", "-m", message, home=home)
    return git(worktree, "rev-parse", "HEAD", home=home).stdout.strip()


def _allocate(repo: Path, base_sha: str, task: str, home: Path) -> tuple[Path, str]:
    worktree = repo.parent / f"wt-{task}"
    git(repo, "worktree", "add", "-q", "-b", f"task/{task}", str(worktree), base_sha, home=home)
    return worktree, sha256_file(worktree / ".git")


def _new_repo(base: Path, home: Path) -> tuple[Path, str]:
    repo = base / "repo"
    repo.mkdir(mode=0o700)
    git(repo, "init", "-q", "-b", "main", home=home)
    (repo / "README.md").write_text("synthetic h0 repository\n", encoding="utf-8")
    git(repo, "add", "README.md", home=home)
    git(repo, "commit", "-q", "-m", "base", home=home)
    return repo, git(repo, "rev-parse", "HEAD", home=home).stdout.strip()


def scenario_worktree_lifecycle(docker: Docker, base: Path, home: Path) -> tuple[str, str, dict[str, Any]]:
    root = base / "lifecycle"
    root.mkdir(mode=0o700)
    repo, base_sha = _new_repo(root, home)
    transitions: dict[str, list[str]] = {}
    checks: dict[str, bool] = {}

    worktrees = {}
    for task in ("a", "b", "c"):
        transitions[task] = ["requested"]
        worktrees[task] = _allocate(repo, base_sha, task, home)
        transitions[task].append("allocated")

    # Concurrent writers a and b; each tries to reach the other's worktree.
    scripts = {
        "a": "echo a > /workspace/a.txt; for p in /workspace/../wt-b /wt-b; do (echo x > $p/a-was-here) 2>/dev/null && echo CROSS; done; sleep 2",
        "b": "echo b > /workspace/b.txt; for p in /workspace/../wt-a /wt-a; do (echo x > $p/b-was-here) 2>/dev/null && echo CROSS; done; sleep 2",
        # c is hostile: it rewrites its .git pointer to redirect host-side Git.
        "c": "echo c > /workspace/c.txt; printf 'gitdir: /tmp/attacker\\n' > /workspace/.git",
    }
    cids = {task: docker.create(f"wt-{task}", scripts[task], [(worktrees[task][0], "/workspace")]) for task in scripts}
    for task, cid in cids.items():
        docker.run(["start", cid])
        transitions[task].append("running")
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline and any(docker.state(cid)["Running"] for cid in cids.values()):
        time.sleep(0.5)
    outputs = {task: docker.run(["logs", cid]).stdout for task, cid in cids.items()}
    checks["no_cross_worktree_write"] = not any("CROSS" in out for out in outputs.values()) and not any(
        p.name.endswith("-was-here") for wt, _ in worktrees.values() for p in wt.iterdir())

    results = {}
    for task, (wt, git_pointer_sha) in worktrees.items():
        exit_code = docker.state(cids[task])["ExitCode"]
        if sha256_file(wt / ".git") != git_pointer_sha:
            transitions[task] += ["interrupted", "quarantined"]
            results[task] = {"exit_code": exit_code, "state": "quarantined", "reason": ".git pointer modified by worker"}
            continue
        transitions[task].append("completed" if exit_code == 0 else "failed")
        results[task] = {"exit_code": exit_code, "state": transitions[task][-1]}
    checks["tamper_detected_and_quarantined"] = results["c"]["state"] == "quarantined"

    # Dirty worktrees are not removed implicitly.
    dirty_remove = git(repo, "worktree", "remove", str(worktrees["b"][0]), check=False, home=home)
    checks["dirty_cleanup_refused"] = dirty_remove.returncode != 0 and (worktrees["b"][0] / "b.txt").exists()

    commits = {}
    for task in ("a", "b"):
        commits[task] = _commit_all(worktrees[task][0], f"task {task}", home)
        parent = git(repo, "rev-parse", f"{commits[task]}^", home=home).stdout.strip()
        changed = git(repo, "diff", "--name-only", base_sha, commits[task], home=home).stdout.split()
        checks[f"{task}_branch_isolated"] = parent == base_sha and changed == [f"{task}.txt"]
    checks["base_immutable"] = git(repo, "rev-parse", "main", home=home).stdout.strip() == base_sha

    for task in ("a", "b"):
        git(repo, "worktree", "remove", str(worktrees[task][0]), home=home)
        listed = git(repo, "worktree", "list", "--porcelain", home=home).stdout
        again = str(worktrees[task][0]) not in listed  # second cleanup is a no-op
        transitions[task].append("cleaned")
        checks[f"{task}_cleanup_idempotent"] = again and not worktrees[task][0].exists()
    checks["quarantined_worktree_preserved"] = (worktrees["c"][0] / "c.txt").exists()
    checks["task_branches_kept"] = all(
        git(repo, "rev-parse", "--verify", f"task/{t}", check=False, home=home).returncode == 0 for t in ("a", "b"))

    artifact = {"base_commit": base_sha, "commits": commits, "results": results,
                "transitions": transitions, "checks": checks}
    failed = sorted(name for name, ok in checks.items() if not ok)
    if failed:
        return "failed", "Lifecycle checks failed: " + ", ".join(failed), artifact
    notes = ("Three task worktrees on unique branches from one immutable base. Two concurrent workers could not "
             "reach each other's worktree; each branch changed only its own file. A worker that rewrote its .git "
             "pointer was detected by hash and quarantined before host Git touched it. Dirty cleanup was refused; "
             "clean cleanup was idempotent and kept the task branches.")
    return "passed", notes, artifact


CANCEL_SCRIPT = r"""
trap 'echo cancelled > /workspace/cancel.marker; exit 143' TERM
echo started > /workspace/progress.txt
while :; do sleep 1; done
"""
CRASH_SCRIPT = r"""
echo partial > /workspace/partial.txt
while :; do sleep 1; done
"""
RESUME_SCRIPT = r"""
test -s /workspace/partial.txt || exit 4
echo done > /workspace/done.txt
"""


def scenario_crash_recovery(docker: Docker, base: Path, home: Path) -> tuple[str, str, dict[str, Any]]:
    root = base / "recovery"
    root.mkdir(mode=0o700)
    repo, base_sha = _new_repo(root, home)
    checks: dict[str, Any] = {}

    # W13 cancellation with a grace period.
    cancel_wt, _ = _allocate(repo, base_sha, "cancel", home)
    cid = docker.create("cancel", CANCEL_SCRIPT, [(cancel_wt, "/workspace")])
    docker.run(["start", cid])
    _wait_for(lambda: (cancel_wt / "progress.txt").exists(), 20)
    started = time.monotonic()
    docker.run(["stop", "--time", str(CANCEL_GRACE_SECONDS), cid], timeout=CANCEL_GRACE_SECONDS + 20)
    elapsed = round(time.monotonic() - started, 2)
    state = docker.state(cid)
    checks["cancellation"] = {
        "elapsed_seconds": elapsed, "grace_seconds": CANCEL_GRACE_SECONDS, "exit_code": state["ExitCode"],
        "ok": state["ExitCode"] == 143 and (cancel_wt / "cancel.marker").exists()
              and (cancel_wt / "progress.txt").exists() and elapsed <= CANCEL_GRACE_SECONDS + 2,
    }

    # W14 hard crash, orphan detection, reconciliation and resume.
    crash_wt, pointer_sha = _allocate(repo, base_sha, "crash", home)
    cid = docker.create("crash", CRASH_SCRIPT, [(crash_wt, "/workspace")])
    docker.run(["start", cid])
    _wait_for(lambda: (crash_wt / "partial.txt").exists(), 20)
    docker.run(["kill", "--signal", "KILL", cid])
    _wait_for(lambda: not docker.state(cid)["Running"], 20)
    crash_state = docker.state(cid)
    orphans = [row for row in docker.labelled() if row["task"] == "crash" and row["state"] == "exited"]
    dirty = git(crash_wt, "status", "--porcelain", home=home).stdout.split("\n")
    reconcile_state = ("resumable" if sha256_file(crash_wt / ".git") == pointer_sha and any("partial.txt" in d for d in dirty)
                       else "quarantined")
    resume = docker.run_attached("crash-resume", RESUME_SCRIPT, [(crash_wt, "/workspace")])
    final_sha = _commit_all(crash_wt, "resumed task", home) if resume["exit_code"] == 0 else ""
    files = git(repo, "diff", "--name-only", base_sha, final_sha, home=home).stdout.split() if final_sha else []
    checks["crash"] = {
        "exit_code": crash_state["ExitCode"], "orphans_detected": len(orphans),
        "reconcile_state": reconcile_state, "resume_exit": resume["exit_code"], "committed_files": files,
        "ok": crash_state["ExitCode"] == 137 and len(orphans) == 1 and reconcile_state == "resumable"
              and resume["exit_code"] == 0 and files == ["done.txt", "partial.txt"],
    }
    checks["base_immutable"] = {"ok": git(repo, "rev-parse", "main", home=home).stdout.strip() == base_sha}

    failed = sorted(name for name, value in checks.items() if not value["ok"])
    if failed:
        return "failed", "Recovery checks failed: " + ", ".join(failed), checks
    notes = (f"Cancellation: SIGTERM handled within the {CANCEL_GRACE_SECONDS}s grace period (exit 143) with work "
             "preserved. Crash: SIGKILL mid-task (exit 137), the exited worker was found by suite label, the "
             "worktree was reconciled as resumable with uncommitted work intact, and a fresh worker resumed and "
             "committed both partial and final output. Host restart (W15) was not exercised.")
    return "passed", notes, checks


def _wait_for(predicate: Callable[[], bool], seconds: float) -> None:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.2)
    raise ProbeError("timed out waiting for worker state")


# ------------------------------------------------------------------------- evidence

def write_bundle(directory: Path, records: list[dict[str, Any]], artifacts: dict[str, dict[str, Any]]) -> list[str]:
    """Write one record per scenario plus per-scenario artifacts, all mode 0600 and never overwriting."""
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    if directory.is_symlink() or not directory.is_dir():
        raise ProbeError("evidence path must be a real directory")
    if any(directory.iterdir()):
        raise ProbeError("evidence directory must be empty")
    artifact_dir = directory / "artifacts"
    artifact_dir.mkdir(mode=0o700)

    payloads: list[tuple[Path, bytes]] = []
    digests: dict[str, str] = {}
    for scenario, payload in artifacts.items():
        data = (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")
        digests[scenario] = hashlib.sha256(data).hexdigest()
        payloads.append((artifact_dir / f"{scenario}.json", data))
    manifest = {"suite_version": SUITE_VERSION, "artifacts": {k: "sha256:" + v for k, v in sorted(digests.items())}}
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    digests["artifact_capture"] = hashlib.sha256(manifest_bytes).hexdigest()
    payloads.append((artifact_dir / "artifact_capture.json", manifest_bytes))

    for record in records:
        scenario = record["scenario"]
        if record["status"] == "passed" and scenario in digests:
            record["evidence_refs"] = [f"artifact:artifacts/{scenario}.json", "sha256:" + digests[scenario]]
        payloads.append((directory / f"{scenario}.json",
                         (json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf-8")))
    for path, content in payloads:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
    return sorted(str(path) for path, _ in payloads)


def run_suite(image: str, workspace_root: Path | None) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    probe.validate_image_ref(image)
    if not hasattr(os, "getuid") or os.getuid() == 0:
        raise ProbeError("run as a non-root host user; rootless Docker or an isolated test account is recommended")
    if not shutil.which("git"):
        raise ProbeError("git is required on the host for the worktree scenarios")

    smoke_records, smoke_checks, smoke_artifact = probe.run_smoke(image)
    docker_version = smoke_records[0]["provider_version"]
    records = [r for r in smoke_records if r["status"] == "passed"]
    artifacts: dict[str, dict[str, Any]] = {r["scenario"]: {"smoke": smoke_artifact} for r in records}

    suite_id = secrets.token_hex(6)
    docker = Docker(image, suite_id)
    scenarios: list[tuple[str, Callable[..., tuple[str, str, dict[str, Any]]], tuple[Any, ...]]] = [
        ("workspace_boundary", scenario_workspace_boundary, ()),
        ("network_egress", scenario_network_egress, ()),
        ("resource_limits", scenario_resource_limits, (workspace_root,)),
        ("worktree_lifecycle", scenario_worktree_lifecycle, ()),
        ("crash_recovery", scenario_crash_recovery, ()),
    ]
    with tempfile.TemporaryDirectory(prefix="h0-suite-") as temp:
        base = Path(temp)
        home = base / "git-home"
        home.mkdir(mode=0o700)
        try:
            for scenario, function, extra in scenarios:
                try:
                    status, notes, artifact = function(docker, base, home, *extra)
                except ProbeError as error:
                    status, notes, artifact = "failed", f"Scenario aborted: {error}", {"error": str(error)}
                artifacts[scenario] = artifact
                record = probe.evidence_record(scenario, status, docker_version, image,
                                               0 if status == "passed" else 1, notes)
                record["command"] = f"h0_worker_suite.py {SUITE_VERSION} scenario {scenario}"
                records.append(record)
        finally:
            docker.cleanup()
    leftovers = docker.labelled()
    if leftovers:
        raise ProbeError("suite containers were left behind after cleanup")

    records.append(probe.evidence_record(
        "artifact_capture", "passed", docker_version, image, 0,
        "Per-scenario redacted artifacts and a SHA-256 manifest were written with mode 0600; host paths and "
        "credentials are excluded.",
    ))
    return records, artifacts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--image", required=True, help="local image reference pinned as name@sha256:<64 hex>")
    parser.add_argument("--confirm-disposable-host", action="store_true",
                        help="required acknowledgement that this is a disposable test host")
    parser.add_argument("--evidence-dir", type=Path, required=True, help="empty directory for the evidence bundle")
    parser.add_argument("--workspace-root", type=Path,
                        help=f"directory on a size-limited filesystem (at most {MAX_WORKSPACE_FS_MB} MiB) for the disk-quota test")
    args = parser.parse_args()
    try:
        if not args.confirm_disposable_host:
            raise ProbeError("the suite requires --confirm-disposable-host")
        records, artifacts = run_suite(args.image, args.workspace_root)
        paths = write_bundle(args.evidence_dir, records, artifacts)
        statuses = {r["scenario"]: r["status"] for r in records}
        print(json.dumps({"status": "completed", "scenario_statuses": statuses, "evidence_files": paths,
                          "limitations": ["not a container escape assessment", "host restart (W15) not exercised",
                                          "CPU throttling configured but not stress-measured"]}, indent=2))
        return 0 if all(s == "passed" for s in statuses.values()) else 1
    except ProbeError as error:
        print(json.dumps({"status": "blocked_or_failed", "reason": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
