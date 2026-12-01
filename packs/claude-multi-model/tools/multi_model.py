#!/usr/bin/env python3
"""Subscription-only multi-model helpers for Claude Code-led workflows."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_CONFIG = Path(".ai/multi-model.json")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,40}$")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def repo_root(cwd: Path | None = None) -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=cwd or Path.cwd(),
        check=True,
        text=True,
        capture_output=True,
    )
    return Path(result.stdout.strip()).resolve()


def load_config(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise SystemExit(f"Configuration not found: {path}. Install the pack or pass --config.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read configuration {path}: {exc}") from exc
    if data.get("routing", {}).get("mode") != "subscription-only":
        raise SystemExit("Refusing to run: routing.mode must be subscription-only.")
    if data.get("routing", {}).get("apiBillingFallback") is not False:
        raise SystemExit("Refusing to run: apiBillingFallback must be false.")
    return data


def ledger_path(root: Path) -> Path:
    state_home = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state"))
    repo_key = hashlib.sha256(str(root).encode("utf-8")).hexdigest()[:16]
    return state_home / "ai-multi-model" / repo_key / "usage.jsonl"


def append_event(root: Path, event: dict[str, Any]) -> None:
    path = ledger_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, payload)
    finally:
        os.close(fd)


def cmd_doctor(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    providers = config.get("providers", {})
    results = []
    for provider, item in providers.items():
        command = item.get("command")
        installed = bool(command and shutil.which(command))
        results.append({
            "provider": provider,
            "enabled": bool(item.get("enabled")),
            "adapter": item.get("adapter"),
            "command": command,
            "installed": installed if command else None,
            "authentication": "unknown-not-inspected",
            "subscription_entitlement": "verified-by-user" if item.get("subscriptionVerified") is True and item.get("billingMode") in item.get("allowedBillingModes", []) else "unverified",
            "billing_mode": item.get("billingMode", "unknown"),
            "model_availability": "unverified",
            "quota": "not-read",
        })
    print(json.dumps({
        "repository": str(root),
        "routing_mode": config["routing"]["mode"],
        "api_billing_fallback": False,
        "providers": results,
        "note": "The probe never reads credentials or provider account data. Run a provider smoke test and verify entitlement in its official UI."
    }, indent=2))
    return 0


def worktree_root(root: Path, config: dict[str, Any]) -> Path:
    return (root / config.get("worktrees", {}).get("directory", ".claude/worktrees")).resolve()


def cmd_worktree_create(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    slug = args.task
    if not SLUG_RE.fullmatch(slug):
        raise SystemExit("Task slug must be 1-41 lowercase letters, digits, dots, underscores, or hyphens.")
    base = worktree_root(root, config)
    if root not in base.parents:
        raise SystemExit("Configured worktree directory resolves outside the repository.")
    path = (base / slug).resolve()
    if base not in path.parents:
        raise SystemExit("Refusing a worktree path outside the configured worktree directory.")
    branch = config.get("worktrees", {}).get("branchPrefix", "ai/") + slug
    subprocess.run(["git", "check-ref-format", "--branch", branch], cwd=root, check=True)
    if path.exists():
        raise SystemExit(f"Worktree path already exists: {path}")
    exists = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
        cwd=root,
    ).returncode == 0
    if exists:
        raise SystemExit(f"Branch already exists; choose a new task slug: {branch}")
    base.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "worktree", "add", "-b", branch, str(path), "HEAD"], cwd=root, check=True)
    print(json.dumps({"worktree": str(path), "branch": branch, "status": "created"}, indent=2))
    return 0


def cmd_worktree_remove(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    base = worktree_root(root, config)
    path = (base / args.task).resolve()
    if base not in path.parents or not path.is_dir():
        raise SystemExit("Refusing removal: target is not an existing managed worktree.")
    actual_root = repo_root(path)
    if actual_root != path:
        raise SystemExit("Refusing removal: path is not the root of a Git worktree.")
    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=path,
        check=True,
        text=True,
        capture_output=True,
    ).stdout
    if status.strip():
        raise SystemExit("Refusing to remove a dirty worktree. Commit, stash, or manually preserve its changes first.")
    subprocess.run(["git", "worktree", "remove", str(path)], cwd=root, check=True)
    print(json.dumps({"worktree": str(path), "status": "removed", "branch": "preserved"}, indent=2))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    provider = args.provider
    item = config.get("providers", {}).get(provider)
    if not item or not item.get("enabled"):
        raise SystemExit(f"Provider is disabled or unknown: {provider}")
    if provider != "gemini" or item.get("adapter") != "gemini-cli":
        raise SystemExit(f"No automated adapter for {provider}. Use the documented manual handoff or keep it disabled.")
    if item.get("subscriptionVerified") is not True or item.get("billingMode") not in item.get("allowedBillingModes", []):
        raise SystemExit("Gemini subscription route is not verified. Confirm the Google AI plan in the account UI and set subscriptionVerified=true plus billingMode=google-ai-pro or google-ai-ultra.")
    if not args.worktree:
        raise SystemExit("A worktree path is required for every external worker.")
    worktree = Path(args.worktree).resolve()
    managed_root = worktree_root(root, config)
    if managed_root not in worktree.parents:
        raise SystemExit("Refusing dispatch outside the managed .claude/worktrees directory.")
    if not worktree.is_dir():
        raise SystemExit(f"Worktree does not exist: {worktree}")
    if repo_root(worktree) != worktree:
        raise SystemExit("Dispatch target is not the root of a Git worktree.")
    executable = item.get("command", "gemini")
    if not shutil.which(executable):
        raise SystemExit(f"Provider executable not found: {executable}")
    blocked_auth = [name for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_GENAI_USE_VERTEXAI") if os.environ.get(name)]
    env_files = [worktree / ".gemini/.env", Path.home() / ".gemini/.env", Path.home() / ".env"]
    existing_env_files = [str(path) for path in env_files if path.is_file()]
    if blocked_auth or existing_env_files:
        raise SystemExit("Refusing Gemini dispatch because API/Vertex credentials or Gemini .env files may switch billing away from the verified subscription. Remove those sources or use a clean subscription-only environment.")
    model = item.get("model", "auto")
    if args.mode == "implement":
        interactive = [executable, "-i"]
        if model and model != "auto":
            interactive.extend(["--model", model])
        interactive.append("Implement only the approved task in this worktree. Do not push, merge, or deploy.")
        print("Run this in a separate terminal:")
        print(f"  cd {shlex.quote(str(worktree))}")
        print("  " + shlex.join(interactive))
        print("Do not use --yolo. Claude remains the orchestrator.")
        return 0
    if not args.prompt_file:
        raise SystemExit("--prompt-file is required for review mode.")
    prompt_path = Path(args.prompt_file).resolve()
    if not prompt_path.is_file():
        raise SystemExit(f"Prompt file not found: {prompt_path}")
    prompt = prompt_path.read_text(encoding="utf-8")
    if not prompt.strip():
        raise SystemExit("Prompt file is empty.")
    command = [executable, "-p", prompt, "--output-format", "json", "--approval-mode", "default"]
    if model and model != "auto":
        command.extend(["--model", model])
    started = time.time()
    completed = subprocess.run(command, cwd=worktree, text=True, capture_output=True, env=os.environ.copy())
    elapsed_ms = int((time.time() - started) * 1000)
    stats: dict[str, Any] = {}
    try:
        parsed = json.loads(completed.stdout)
        stats = parsed.get("stats", {}) if isinstance(parsed, dict) else {}
        response = parsed.get("response", completed.stdout) if isinstance(parsed, dict) else completed.stdout
    except json.JSONDecodeError:
        response = completed.stdout
    if response:
        print(response)
    if completed.stderr:
        print(completed.stderr, file=sys.stderr, end="" if completed.stderr.endswith("\n") else "\n")
    append_event(root, {
        "event": "invocation",
        "timestamp": utc_now(),
        "provider": provider,
        "model": model,
        "task": args.task or worktree.name,
        "mode": "read-only-review",
        "exit_code": completed.returncode,
        "duration_ms": elapsed_ms,
        "usage_stats": stats,
        "prompt_recorded": False,
    })
    return completed.returncode

def cmd_quota_record(args: argparse.Namespace) -> int:
    root = repo_root()
    append_event(root, {
        "event": "quota_snapshot",
        "timestamp": utc_now(),
        "provider": args.provider,
        "model": args.model,
        "task": args.task,
        "status": args.status,
        "remaining": args.remaining,
        "reset_at": args.reset_at,
        "source": args.source,
        "prompt_recorded": False,
        "credentials_recorded": False,
    })
    print(f"Recorded provider quota snapshot in {ledger_path(root)}")
    return 0


def cmd_quota_report(args: argparse.Namespace) -> int:
    root = repo_root()
    path = ledger_path(root)
    if not path.exists():
        print(json.dumps({"events": 0, "ledger": str(path), "providers": {}}, indent=2))
        return 0
    providers: dict[str, dict[str, Any]] = {}
    total = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        total += 1
        name = event.get("provider", "unknown")
        summary = providers.setdefault(name, {"invocations": 0, "quota_snapshots": 0, "last_snapshot": None, "reported_tokens": 0})
        if event.get("event") == "invocation":
            summary["invocations"] += 1
            usage = event.get("usage_stats", {})
            summary["reported_tokens"] += int(usage.get("total_tokens", 0) or 0)
        elif event.get("event") == "quota_snapshot":
            summary["quota_snapshots"] += 1
            summary["last_snapshot"] = {
                "timestamp": event.get("timestamp"),
                "status": event.get("status"),
                "remaining": event.get("remaining"),
                "reset_at": event.get("reset_at"),
                "source": event.get("source"),
            }
    print(json.dumps({"events": total, "ledger": str(path), "providers": providers}, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Probe executable availability without reading credentials").set_defaults(func=cmd_doctor)

    worktree = sub.add_parser("worktree", help="Create or remove an isolated worker worktree")
    worktree_sub = worktree.add_subparsers(dest="worktree_action", required=True)
    create = worktree_sub.add_parser("create")
    create.add_argument("--task", required=True)
    create.set_defaults(func=cmd_worktree_create)
    remove = worktree_sub.add_parser("remove")
    remove.add_argument("--task", required=True)
    remove.set_defaults(func=cmd_worktree_remove)

    run = sub.add_parser("run", help="Dispatch a supported external worker")
    run.add_argument("provider", choices=["gemini", "zai-manual", "deepseek"])
    run.add_argument("--mode", choices=["review", "implement"], default="review")
    run.add_argument("--worktree", required=True)
    run.add_argument("--prompt-file")
    run.add_argument("--task")
    run.set_defaults(func=cmd_run)

    quota = sub.add_parser("quota", help="Record or summarize local usage evidence")
    quota_sub = quota.add_subparsers(dest="quota_action", required=True)
    record = quota_sub.add_parser("record")
    record.add_argument("--provider", required=True)
    record.add_argument("--model", default="unknown")
    record.add_argument("--task", default="manual")
    record.add_argument("--status", required=True)
    record.add_argument("--remaining")
    record.add_argument("--reset-at")
    record.add_argument("--source", required=True)
    record.set_defaults(func=cmd_quota_record)
    report = quota_sub.add_parser("report")
    report.set_defaults(func=cmd_quota_report)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        return args.func(args)
    except subprocess.CalledProcessError as exc:
        print(f"Command failed ({exc.returncode}): {exc.cmd}", file=sys.stderr)
        return exc.returncode or 1


if __name__ == "__main__":
    raise SystemExit(main())
