#!/usr/bin/env python3
"""Subscription-only multi-model helpers for Claude Code-led workflows."""
from __future__ import annotations

import argparse
import atexit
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


def worktree_lock_path(root: Path, worktree: Path) -> Path:
    key = hashlib.sha256(str(worktree.resolve()).encode("utf-8")).hexdigest()[:20]
    return ledger_path(root).parent / "worktree-locks" / f"{key}.lock"


def acquire_worktree_lock(root: Path, worktree: Path) -> None:
    """Prevent two provider processes from writing to the same worktree at once."""
    lock_path = worktree_lock_path(root, worktree)
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(lock_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise SystemExit(f"Worktree already has an active worker lock: {worktree}. Verify the owning process before removing {lock_path}.") from exc
    os.write(fd, f"pid={os.getpid()}\n".encode("utf-8"))

    def release() -> None:
        try:
            os.close(fd)
        finally:
            try:
                lock_path.unlink()
            except FileNotFoundError:
                pass

    atexit.register(release)


def append_event(root: Path, event: dict[str, Any]) -> None:
    path = ledger_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, payload)
    finally:
        os.close(fd)


def latest_quota_snapshot(root: Path, provider: str) -> dict[str, Any] | None:
    path = ledger_path(root)
    if not path.is_file():
        return None
    latest = None
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("event") == "quota_snapshot" and event.get("provider") == provider:
            if latest is None or event.get("timestamp", "") > latest.get("timestamp", ""):
                latest = event
    return latest


def latest_provider_invocation(root: Path, provider: str) -> dict[str, Any] | None:
    path = ledger_path(root)
    if not path.is_file():
        return None
    latest = None
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("event") == "invocation" and event.get("provider") == provider:
            if latest is None or event.get("timestamp", "") > latest.get("timestamp", ""):
                latest = event
    return latest


CODEX_PLAN_TIERS = {
    "free": {"codex_cli": True, "codex_cloud": False},
    "go": {"codex_cli": True, "codex_cloud": False},
    "plus": {"codex_cli": True, "codex_cloud": True},
    "pro": {"codex_cli": True, "codex_cloud": True},
    "business": {"codex_cli": True, "codex_cloud": True},
    "enterprise": {"codex_cli": True, "codex_cloud": True},
    "healthcare": {"codex_cli": True, "codex_cloud": True},
    "education": {"codex_cli": True, "codex_cloud": True},
}
CODEX_ATTESTATION_SOURCES = {"chatgpt-settings-plan"}


def latest_account_attestation(root: Path, provider: str) -> dict[str, Any] | None:
    path = ledger_path(root)
    if not path.is_file():
        return None
    latest = None
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("event") == "account_attestation" and event.get("provider") == provider:
            if latest is None or event.get("timestamp", "") > latest.get("timestamp", ""):
                latest = event
    return latest


def account_attestation_is_fresh(attestation: dict[str, Any] | None, max_age_days: int) -> bool:
    if not attestation or attestation.get("provider") != "codex":
        return False
    if attestation.get("plan_tier") not in CODEX_PLAN_TIERS:
        return False
    if attestation.get("source") not in CODEX_ATTESTATION_SOURCES:
        return False
    try:
        observed = datetime.fromisoformat(attestation["timestamp"])
        if observed.tzinfo is None:
            observed = observed.replace(tzinfo=timezone.utc)
    except (KeyError, TypeError, ValueError):
        return False
    age = (datetime.now(timezone.utc) - observed.astimezone(timezone.utc)).total_seconds()
    return 0 <= age <= max_age_days * 24 * 60 * 60


def codex_plan_entitlements(plan_tier: str | None) -> dict[str, bool] | None:
    if not plan_tier:
        return None
    return CODEX_PLAN_TIERS.get(plan_tier.lower())


def snapshot_is_fresh(snapshot: dict[str, Any] | None, max_age_minutes: int) -> bool:
    if not snapshot or snapshot.get("status") != "available":
        return False
    try:
        observed = datetime.fromisoformat(snapshot["timestamp"])
        if observed.tzinfo is None:
            observed = observed.replace(tzinfo=timezone.utc)
    except (KeyError, TypeError, ValueError):
        return False
    age = (datetime.now(timezone.utc) - observed.astimezone(timezone.utc)).total_seconds()
    return 0 <= age <= max_age_minutes * 60


def provider_eligibility(root: Path, provider: str, item: dict[str, Any], config: dict[str, Any], project_dir: Path | None = None, task_type: str | None = None) -> tuple[bool, str, str]:
    if not item.get("enabled"):
        return False, "disabled", "Provider is disabled in local configuration."
    if item.get("subscriptionVerified") is not True:
        return False, "unverified-subscription", "Owner has not verified an active subscription in the provider UI."
    if item.get("billingMode") not in item.get("allowedBillingModes", []):
        return False, "billing-mode-not-allowed", "Configured billing mode is not on the subscription-only allowlist."
    capabilities = item.get("capabilities", [])
    if task_type and capabilities and task_type not in capabilities:
        return False, "capability-not-supported", f"Provider does not declare support for task type: {task_type}"
    max_age = int(config.get("routing", {}).get("quotaSnapshotMaxAgeMinutes", 360))
    snapshot = latest_quota_snapshot(root, provider)
    if not snapshot_is_fresh(snapshot, max_age):
        return False, "quota-unknown-or-stale", f"No available quota snapshot within the last {max_age} minutes."
    latest_run = latest_provider_invocation(root, provider)
    if latest_run and latest_run.get("exit_code", 0) != 0 and latest_run.get("timestamp", "") > snapshot.get("timestamp", ""):
        return False, "last-invocation-failed", "The latest worker invocation failed after the last quota snapshot. Verify the provider and record a new available snapshot before retrying."
    adapter = item.get("adapter")
    if adapter == "gemini-cli":
        command = item.get("command", "gemini")
        if not shutil.which(command):
            return False, "cli-missing", f"Executable not found: {command}"
        workdir = project_dir or root
        blocked = [name for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_GENAI_USE_VERTEXAI") if os.environ.get(name)]
        env_files = [parent / ".gemini/.env" for parent in (workdir, *workdir.parents)]
        env_files.extend([Path.home() / ".gemini/.env", Path.home() / ".env"])
        if blocked or any(path.is_file() for path in env_files):
            return False, "non-subscription-auth-source", "API/Vertex environment credentials or Gemini .env files are present."
        return True, "automated", "Subscription attested, quota snapshot fresh, CLI installed, and API billing sources absent."
    if adapter == "grok-cli":
        command = item.get("command", "grok")
        if not shutil.which(command):
            return False, "cli-missing", f"Executable not found: {command}"
        if os.environ.get("XAI_API_KEY"):
            return False, "non-subscription-auth-source", "XAI_API_KEY is set; Grok Build must use browser OAuth, not API-key billing."
        models = subprocess.run([command, "models"], cwd=project_dir or root, text=True, capture_output=True)
        if models.returncode != 0:
            return False, "not-authenticated-or-model-list-failed", "Run grok login with browser OAuth and verify the account's model list."
        model_ids = [entry.get("modelId") for entry in item.get("modelAliases", {}).values() if entry.get("modelId")]
        if not any(model_id in models.stdout for model_id in model_ids):
            return False, "model-unavailable", "The signed-in Grok Build account does not list Gemini 4 Neon or Gemini 4 Carbon."
        return True, "automated", "Legacy Other Models pool is owner-attested, quota snapshot is fresh, browser OAuth is usable, and at least one configured Gemini model is listed."
    if adapter == "codex-cli":
        max_age_days = int(config.get("routing", {}).get("accountAttestationMaxAgeDays", 30))
        attestation = latest_account_attestation(root, provider)
        if not account_attestation_is_fresh(attestation, max_age_days):
            return False, "plan-tier-unknown-or-stale", f"No current ChatGPT plan attestation within the last {max_age_days} days. Run account attest from the ChatGPT Settings > Plan page."
        entitlements = codex_plan_entitlements(attestation.get("plan_tier"))
        if not entitlements or not entitlements.get("codex_cli"):
            return False, "codex-cli-not-included", "The attested ChatGPT plan does not include Codex CLI access."
        command = item.get("command", "codex")
        if not shutil.which(command):
            return False, "cli-missing", f"Executable not found: {command}"
        if os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_BASE_URL"):
            return False, "non-subscription-auth-source", "OpenAI API-key or custom API-base environment variables are present."
        login = subprocess.run([command, "login", "status"], cwd=project_dir or root, text=True, capture_output=True)
        if login.returncode != 0:
            return False, "not-authenticated", "Codex CLI has no usable login session. Sign in with the ChatGPT account, not an API key."
        return True, "automated", f"ChatGPT {attestation['plan_tier'].title()} plan attested for local Codex CLI; OAuth login is present, quota snapshot is fresh, and API override variables are absent. Codex Cloud entitlement is {str(entitlements['codex_cloud']).lower()}."
    if adapter == "claude-code-zai":
        command = item.get("command", "claude")
        if not shutil.which(command):
            return False, "cli-missing", f"Executable not found: {command}"
        key_name = item.get("keyEnv", "ZAI_CODING_PLAN_API_KEY")
        if not os.environ.get(key_name):
            return False, "subscription-key-missing", f"Set {key_name} from the Z.ai Coding Plan. Do not use a general pay-as-you-go API key."
        return True, "automated", "Coding Plan attested, fresh quota snapshot present, Claude Code installed, and plan-specific key environment variable present."
    if adapter == "cursor-cli":
        command = item.get("command", "cursor-agent")
        if not shutil.which(command):
            return False, "cli-missing", f"Executable not found: {command}"
        blocked = [name for name in ("CURSOR_API_KEY", "CURSOR_AUTH_TOKEN", "CURSOR_API_BASE_URL", "CURSOR_BACKEND_URL") if os.environ.get(name)]
        if blocked:
            return False, "non-subscription-auth-source", "Cursor API-key, auth-token, or custom-endpoint environment variables are present."
        login = subprocess.run([command, "status"], cwd=project_dir or root, text=True, capture_output=True)
        if login.returncode != 0:
            return False, "not-authenticated", "Cursor CLI has no usable browser-login session. Run cursor-agent login and use the Cursor account, not an API key."
        return True, "automated", "Cursor subscription is owner-attested, quota snapshot is fresh, browser-login session is present, and API override variables are absent."
    if adapter == "manual-zcode-handoff":
        return True, "manual-confirmation", "Subscription and quota are attested; user must confirm the ZCode handoff."
    return False, "unsupported-adapter", "No supported subscription adapter is implemented for this provider."


def provider_environment(provider: str, item: dict[str, Any]) -> dict[str, str]:
    env = os.environ.copy()
    if provider == "zai":
        key_name = item.get("keyEnv", "ZAI_CODING_PLAN_API_KEY")
        key = env.get(key_name)
        if not key:
            raise SystemExit(f"Missing subscription credential environment variable: {key_name}")
        env.pop("ANTHROPIC_API_KEY", None)
        env.pop(key_name, None)
        env["ANTHROPIC_AUTH_TOKEN"] = key
        env["ANTHROPIC_BASE_URL"] = item.get("baseUrl", "https://api.z.ai/api/anthropic")
        env["API_TIMEOUT_MS"] = "3000000"
        for name in ("CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY"):
            env.pop(name, None)
    return env


def cmd_doctor(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    providers = config.get("providers", {})
    results = []
    for provider, item in providers.items():
        command = item.get("command")
        installed = bool(command and shutil.which(command))
        snapshot = latest_quota_snapshot(root, provider)
        max_age = int(config.get("routing", {}).get("quotaSnapshotMaxAgeMinutes", 360))
        account = None
        if item.get("adapter") == "codex-cli":
            attestation = latest_account_attestation(root, provider)
            account_max_age = int(config.get("routing", {}).get("accountAttestationMaxAgeDays", 30))
            account_fresh = account_attestation_is_fresh(attestation, account_max_age)
            entitlements = codex_plan_entitlements(attestation.get("plan_tier")) if account_fresh and attestation else None
            account = {
                "plan_tier": attestation.get("plan_tier") if attestation else "unknown",
                "attestation_source": attestation.get("source") if attestation else None,
                "attested_at": attestation.get("timestamp") if attestation else None,
                "attestation_fresh": account_fresh,
                "entitlements": entitlements,
            }
        results.append({
            "provider": provider,
            "account": account,
            "enabled": bool(item.get("enabled")),
            "adapter": item.get("adapter"),
            "command": command,
            "installed": installed if command else None,
            "authentication": "unknown-not-inspected",
            "subscription_entitlement": "verified-by-user" if item.get("subscriptionVerified") is True and item.get("billingMode") in item.get("allowedBillingModes", []) else "unverified",
            "billing_mode": item.get("billingMode", "unknown"),
            "model_availability": "unverified",
            "quota": {
                "status": snapshot.get("status", "unknown") if snapshot else "unknown",
                "observed_at": snapshot.get("timestamp") if snapshot else None,
                "fresh": snapshot_is_fresh(snapshot, max_age),
            },
        })
    print(json.dumps({
        "repository": str(root),
        "routing_mode": config["routing"]["mode"],
        "api_billing_fallback": False,
        "providers": results,
        "note": "The probe never reads credentials or provider account data. Account plan attestations are manual owner observations stored outside the repository; login and quota remain separate gates."
    }, indent=2))
    return 0


def worktree_root(root: Path, config: dict[str, Any]) -> Path:
    base = (root / config.get("worktrees", {}).get("directory", ".claude/worktrees")).resolve()
    if root not in base.parents:
        raise SystemExit("Configured worktree directory resolves outside the repository.")
    return base


def cmd_route(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    candidates = []
    for provider in config.get("routing", {}).get("fallbackOrder", []):
        item = config.get("providers", {}).get(provider, {})
        eligible, mode, reason = provider_eligibility(root, provider, item, config, task_type=args.task_type)
        candidates.append({"provider": provider, "eligible": eligible, "mode": mode, "reason": mode if not eligible else reason, "detail": reason})
        if eligible:
            print(json.dumps({
                "status": "selected",
                "task_type": args.task_type,
                "orchestrator": config.get("orchestrator", {}).get("provider", "claude"),
                "provider": provider,
                "mode": mode,
                "fallback_order_checked": candidates,
                "api_billing_fallback": False,
            }, indent=2))
            return 0
    print(json.dumps({
        "status": "blocked",
        "task_type": args.task_type,
        "orchestrator": config.get("orchestrator", {}).get("provider", "claude"),
        "provider": None,
        "fallback_order_checked": candidates,
        "api_billing_fallback": False,
    }, indent=2))
    return 2


def cmd_worktree_create(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    slug = args.task
    if not SLUG_RE.fullmatch(slug):
        raise SystemExit("Task slug must be 1-41 lowercase letters, digits, dots, underscores, or hyphens.")
    dirty = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=root,
        check=True,
        text=True,
        capture_output=True,
    ).stdout.strip()
    if dirty:
        raise SystemExit("Refusing to create a worker worktree from a dirty checkout. Commit or stash tracked changes and commit/stage required untracked project files first.")
    base = worktree_root(root, config)
    if root not in base.parents:
        raise SystemExit("Configured worktree directory resolves outside the repository.")
    path = (base / slug).resolve()
    if base not in path.parents:
        raise SystemExit("Refusing a worktree path outside the configured worktree directory.")
    branch = config.get("worktrees", {}).get("branchPrefix", "ai/") + slug
    subprocess.run(["git", "check-ref-format", "--branch", branch], cwd=root, check=True, stdout=subprocess.DEVNULL)
    if path.exists():
        raise SystemExit(f"Worktree path already exists: {path}")
    exists = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
        cwd=root,
    ).returncode == 0
    if exists:
        raise SystemExit(f"Branch already exists; choose a new task slug: {branch}")
    max_parallel = int(config.get("routing", {}).get("maxParallelWriters", 2))
    worktrees = subprocess.run(
        ["git", "worktree", "list", "--porcelain"],
        cwd=root,
        check=True,
        text=True,
        capture_output=True,
    ).stdout
    managed_paths = []
    for line in worktrees.splitlines():
        if line.startswith("worktree "):
            registered = Path(line.removeprefix("worktree ")).resolve()
            if base in registered.parents:
                managed_paths.append(registered)
    if len(managed_paths) >= max_parallel:
        raise SystemExit(f"Parallel writer limit reached ({max_parallel}). Finish and remove a managed worktree before creating another.")
    base.mkdir(parents=True, exist_ok=True)
    added = subprocess.run(["git", "worktree", "add", "-b", branch, str(path), "HEAD"], cwd=root, text=True, capture_output=True)
    if added.returncode:
        raise SystemExit(f"git worktree add failed: {added.stderr.strip() or added.stdout.strip()}")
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
    if worktree_lock_path(root, path).exists():
        raise SystemExit("Refusing removal: this worktree has an active worker lock. Verify the owning process before removing the lock.")
    status = subprocess.run(
        ["git", "status", "--porcelain", "--ignored", "--untracked-files=all"],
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
    task_type = "review" if args.mode == "review" else "implementation"
    item = config.get("providers", {}).get(provider)
    if not item or not item.get("enabled"):
        raise SystemExit(f"Provider is disabled or unknown: {provider}")
    if provider not in config.get("routing", {}).get("fallbackOrder", []):
        raise SystemExit(f"Provider is not in the configured fallback order: {provider}")
    if provider not in ("grok-build", "gemini", "codex", "cursor", "zai") or item.get("adapter") not in ("grok-cli", "gemini-cli", "codex-cli", "cursor-cli", "claude-code-zai"):
        raise SystemExit(f"No automated adapter for {provider}. Use the documented manual handoff or keep it disabled.")
    if not args.worktree:
        raise SystemExit("A worktree path is required for every external worker.")
    project_dir = Path(args.worktree).resolve()
    selected = None
    for candidate in config.get("routing", {}).get("fallbackOrder", []):
        candidate_item = config.get("providers", {}).get(candidate, {})
        candidate_ok, _, _ = provider_eligibility(root, candidate, candidate_item, config, project_dir, task_type)
        if candidate_ok:
            selected = candidate
            break
    if selected != provider:
        raise SystemExit(f"Fallback order selects {selected or 'no eligible provider'}, not {provider}. Run the route command and follow its result.")
    eligible, mode, reason = provider_eligibility(root, provider, item, config, project_dir, task_type)
    if not eligible or mode != "automated":
        raise SystemExit(f"{provider} route blocked ({mode}): {reason} Record a fresh quota snapshot and verify subscription settings before retrying.")
    worktree = project_dir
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
    model = args.model or item.get("model", "auto")
    effort = None
    if provider == "grok-build" and not args.model and not args.model_alias:
        model = item.get("modelAliases", {}).get("Neon High", {}).get("modelId", "gemini-4-neon")
    if args.model_alias:
        if provider not in ("cursor", "grok-build"):
            raise SystemExit("--model-alias is only supported by the Cursor and Grok Build adapters.")
        alias = item.get("modelAliases", {}).get(args.model_alias)
        if not alias or alias.get("verified") is not True or not alias.get("modelId"):
            raise SystemExit(f"Model alias is not verified: {args.model_alias}")
        if alias.get("requiresUiSelection") and provider == "cursor":
            raise SystemExit(f"Cursor model alias {args.model_alias} requires a UI-only effort setting that this CLI adapter cannot apply. Use the manual Cursor UI handoff and select the requested effort explicitly.")
        model = alias["modelId"]
        effort = alias.get("effort")
    worker_env = provider_environment(provider, item)
    if not args.prompt_file:
        raise SystemExit("--prompt-file is required for both review and implementation modes.")
    prompt_path = Path(args.prompt_file).resolve()
    if not prompt_path.is_file():
        raise SystemExit(f"Prompt file not found: {prompt_path}")
    prompt = prompt_path.read_text(encoding="utf-8")
    if not prompt.strip():
        raise SystemExit("Prompt file is empty.")
    acquire_worktree_lock(root, worktree)
    if provider == "grok-build":
        models = subprocess.run([executable, "models"], cwd=worktree, text=True, capture_output=True)
        if models.returncode != 0:
            raise SystemExit("Grok Build could not list models. Run grok login and verify the account.")
        if not args.model and not args.model_alias and model not in models.stdout:
            carbon = item.get("modelAliases", {}).get("Carbon High", {})
            if carbon.get("modelId") in models.stdout:
                model = carbon["modelId"]
                effort = carbon.get("effort")
        if model not in models.stdout:
            raise SystemExit(f"Grok Build model is not available in the signed-in account: {model}")
        if args.mode == "implement":
            if not sys.stdin.isatty():
                wrapper = ["python3", "tools/ai/multi_model.py", "run", "grok-build", "--mode", "implement", "--worktree", str(worktree.relative_to(root)), "--prompt-file", str(prompt_path)]
                if args.model_alias:
                    wrapper.extend(["--model-alias", args.model_alias])
                elif args.model:
                    wrapper.extend(["--model", args.model])
                print("Grok Build implementation requires an interactive terminal. Run this guarded wrapper, then paste the approved prompt file into the TUI:")
                print("  " + shlex.join(wrapper))
                return 3
            print(f"Grok Build will open in {worktree} with model {model}" + (f" at {effort} effort" if effort else "") + f". Paste the task from {prompt_path}.")
            command = [executable, "--cwd", str(worktree), "--model", model, "--sandbox", "workspace"]
            if effort:
                command.extend(["--effort", effort])
            started = time.time()
            completed = subprocess.run(command, env=worker_env)
            append_event(root, {
                "event": "invocation",
                "timestamp": utc_now(),
                "provider": provider,
                "model": model,
                "task": args.task or worktree.name,
                "mode": "interactive-implementation",
                "exit_code": completed.returncode,
                "duration_ms": int((time.time() - started) * 1000),
                "usage_stats": {},
                "prompt_recorded": False,
            })
            return completed.returncode
        command = [executable, "--no-auto-update", "-p", prompt, "--cwd", str(worktree), "--model", model, "--output-format", "json", "--sandbox", "read-only", "--tools", "Read,Grep"]
        if effort:
            command.extend(["--effort", effort])
        started = time.time()
        completed = subprocess.run(command, cwd=worktree, text=True, capture_output=True, env=worker_env)
        elapsed_ms = int((time.time() - started) * 1000)
        stats: dict[str, Any] = {}
        try:
            parsed = json.loads(completed.stdout)
            stats = parsed.get("usage", parsed.get("stats", {})) if isinstance(parsed, dict) else {}
            response = parsed.get("result", parsed.get("response", completed.stdout)) if isinstance(parsed, dict) else completed.stdout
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
    if provider == "cursor":
        if args.mode == "implement":
            if not sys.stdin.isatty():
                wrapper = ["python3", "tools/ai/multi_model.py", "run", "cursor", "--mode", "implement", "--worktree", str(worktree.relative_to(root)), "--prompt-file", str(prompt_path)]
                if args.model_alias:
                    wrapper.extend(["--model-alias", args.model_alias])
                elif args.model:
                    wrapper.extend(["--model", args.model])
                print("Interactive Cursor implementation requires a terminal. Run this guarded wrapper from the project root:")
                print("  " + shlex.join(wrapper))
                return 3
            command = [executable, prompt]
            if model and model != "auto":
                command.extend(["--model", model])
        else:
            command = [executable, "-p", prompt, "--mode", "ask", "--output-format", "text"]
            if model and model != "auto":
                command.extend(["--model", model])
        started = time.time()
        completed = subprocess.run(command, cwd=worktree, text=True, capture_output=args.mode == "review", env=os.environ.copy())
        elapsed_ms = int((time.time() - started) * 1000)
        if completed.stdout:
            print(completed.stdout, end="" if completed.stdout.endswith("\n") else "\n")
        if completed.stderr:
            print(completed.stderr, file=sys.stderr, end="" if completed.stderr.endswith("\n") else "\n")
        append_event(root, {
            "event": "invocation",
            "timestamp": utc_now(),
            "provider": provider,
            "model": model,
            "task": args.task or worktree.name,
            "mode": "read-only-review" if args.mode == "review" else "interactive-implementation",
            "exit_code": completed.returncode,
            "duration_ms": elapsed_ms,
            "usage_stats": {},
            "prompt_recorded": False,
        })
        print("Do not push, merge, or deploy. Claude remains the orchestrator.")
        return completed.returncode
    if provider == "codex":
        sandbox = "read-only" if args.mode == "review" else "workspace-write"
        approval = "never" if args.mode == "review" else "on-request"
        command = [executable, "exec", "--json", "--sandbox", sandbox, "--ask-for-approval", approval]
        if model and model != "auto":
            command.extend(["--model", model])
        command.append("-")
        started = time.time()
        completed = subprocess.run(command, cwd=worktree, input=prompt, text=True, capture_output=True, env=os.environ.copy())
        elapsed_ms = int((time.time() - started) * 1000)
        if completed.stdout:
            print(completed.stdout, end="" if completed.stdout.endswith("\n") else "\n")
        if completed.stderr:
            print(completed.stderr, file=sys.stderr, end="" if completed.stderr.endswith("\n") else "\n")
        append_event(root, {
            "event": "invocation",
            "timestamp": utc_now(),
            "provider": provider,
            "model": model,
            "task": args.task or worktree.name,
            "mode": "read-only-review" if args.mode == "review" else "workspace-write-implementation",
            "exit_code": completed.returncode,
            "duration_ms": elapsed_ms,
            "usage_stats": {},
            "prompt_recorded": False,
        })
        return completed.returncode
    if args.mode == "implement":
        if provider == "zai":
            interactive = [executable]
            if model and model != "auto":
                interactive.extend(["--model", model])
            interactive.append(prompt)
        else:
            interactive = [executable]
            if model and model != "auto":
                interactive.extend(["--model", model])
            interactive.extend(["-i", prompt])
        if not sys.stdin.isatty():
            print(f"Interactive {provider} implementation requires a terminal. Run this guarded wrapper from the project root:")
            wrapper = ["python3", "tools/ai/multi_model.py", "run", provider, "--mode", "implement", "--worktree", str(worktree.relative_to(root)), "--prompt-file", str(prompt_path)]
            if args.model:
                wrapper.extend(["--model", args.model])
            print("  " + shlex.join(wrapper))
            print("The wrapper re-checks subscription attestation, fresh quota, and provider-specific billing configuration before dispatch.")
            return 3
        started = time.time()
        completed = subprocess.run(interactive, cwd=worktree, env=worker_env)
        append_event(root, {
            "event": "invocation",
            "timestamp": utc_now(),
            "provider": provider,
            "model": model,
            "task": args.task or worktree.name,
            "mode": "interactive-implementation",
            "exit_code": completed.returncode,
            "duration_ms": int((time.time() - started) * 1000),
            "usage_stats": {},
            "prompt_recorded": False,
        })
        print("Do not push, merge, or deploy. Claude remains the orchestrator.")
        return completed.returncode
    if provider == "zai":
        command = [executable, "-p", prompt, "--model", model, "--permission-mode", "dontAsk", "--tools", "Read,Grep,Glob", "--output-format", "json"]
    else:
        command = [executable, "-p", prompt, "--output-format", "json", "--approval-mode", "default"]
        if model and model != "auto":
            command.extend(["--model", model])
    started = time.time()
    completed = subprocess.run(command, cwd=worktree, text=True, capture_output=True, env=worker_env)
    elapsed_ms = int((time.time() - started) * 1000)
    stats: dict[str, Any] = {}
    try:
        parsed = json.loads(completed.stdout)
        stats = parsed.get("stats", parsed.get("usage", {})) if isinstance(parsed, dict) else {}
        response = parsed.get("response", parsed.get("result", completed.stdout)) if isinstance(parsed, dict) else completed.stdout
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


def cmd_account_attest(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    item = config.get("providers", {}).get(args.provider, {})
    if item.get("adapter") != "codex-cli":
        raise SystemExit("Only the Codex ChatGPT-plan attestation is currently supported.")
    if args.source not in CODEX_ATTESTATION_SOURCES:
        raise SystemExit("Unsupported attestation source. Use the official ChatGPT Settings > Plan surface.")
    append_event(root, {
        "event": "account_attestation",
        "timestamp": utc_now(),
        "provider": args.provider,
        "plan_tier": args.plan_tier,
        "source": args.source,
        "attestation_type": "manual-owner-observation",
        "account_identifiers_recorded": False,
        "credentials_recorded": False,
    })
    entitlements = codex_plan_entitlements(args.plan_tier)
    print(json.dumps({
        "status": "recorded",
        "provider": args.provider,
        "plan_tier": args.plan_tier,
        "source": args.source,
        "attestation_type": "manual-owner-observation",
        "entitlements": entitlements,
        "stored_outside_repository": str(ledger_path(root)),
        "note": "This records the plan tier you observed; it does not verify Codex CLI login or remaining quota."
    }, indent=2))
    return 0


def cmd_account_report(args: argparse.Namespace) -> int:
    root = repo_root()
    config = load_config(args.config)
    attestation = latest_account_attestation(root, args.provider)
    max_age = int(config.get("routing", {}).get("accountAttestationMaxAgeDays", 30))
    fresh = account_attestation_is_fresh(attestation, max_age)
    entitlements = codex_plan_entitlements(attestation.get("plan_tier")) if fresh and attestation else None
    print(json.dumps({
        "provider": args.provider,
        "plan_tier": attestation.get("plan_tier") if attestation else "unknown",
        "source": attestation.get("source") if attestation else None,
        "attested_at": attestation.get("timestamp") if attestation else None,
        "fresh": fresh,
        "entitlements": entitlements,
        "codex_cli_dispatch_requires": ["subscriptionVerified", "ChatGPT OAuth login", "fresh available quota snapshot"],
        "stored_outside_repository": str(ledger_path(root)),
    }, indent=2))
    return 0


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
        summary = providers.setdefault(name, {"invocations": 0, "quota_snapshots": 0, "account_attestations": 0, "last_snapshot": None, "last_account_attestation": None, "reported_tokens": 0})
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
        elif event.get("event") == "account_attestation":
            summary["account_attestations"] += 1
            summary["last_account_attestation"] = {
                "timestamp": event.get("timestamp"),
                "plan_tier": event.get("plan_tier"),
                "source": event.get("source"),
            }
    print(json.dumps({"events": total, "ledger": str(path), "providers": providers}, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Probe executable availability without reading credentials").set_defaults(func=cmd_doctor)

    account = sub.add_parser("account", help="Record or inspect local, privacy-safe account plan attestations")
    account_sub = account.add_subparsers(dest="account_action", required=True)
    attest = account_sub.add_parser("attest", help="Record a plan tier manually observed in the provider official account UI")
    attest.add_argument("--provider", choices=["codex"], required=True)
    attest.add_argument("--plan-tier", choices=sorted(CODEX_PLAN_TIERS), required=True)
    attest.add_argument("--source", choices=sorted(CODEX_ATTESTATION_SOURCES), required=True)
    attest.set_defaults(func=cmd_account_attest)
    account_report = account_sub.add_parser("report", help="Show the latest local account plan attestation and derived entitlements")
    account_report.add_argument("--provider", choices=["codex"], default="codex")
    account_report.set_defaults(func=cmd_account_report)

    route = sub.add_parser("route", help="Select the first eligible subscription worker from the configured fallback order")
    route.add_argument("--task-type", choices=["implementation", "review", "debugging"], required=True)
    route.set_defaults(func=cmd_route)

    worktree = sub.add_parser("worktree", help="Create or remove an isolated worker worktree")
    worktree_sub = worktree.add_subparsers(dest="worktree_action", required=True)
    create = worktree_sub.add_parser("create")
    create.add_argument("--task", required=True)
    create.set_defaults(func=cmd_worktree_create)
    remove = worktree_sub.add_parser("remove")
    remove.add_argument("--task", required=True)
    remove.set_defaults(func=cmd_worktree_remove)

    run = sub.add_parser("run", help="Dispatch a supported external worker")
    run.add_argument("provider", choices=["grok-build", "codex", "cursor", "gemini", "zai", "zai-manual", "deepseek"])
    run.add_argument("--mode", choices=["review", "implement"], default="review")
    run.add_argument("--worktree", required=True)
    run.add_argument("--prompt-file")
    run.add_argument("--task")
    run.add_argument("--model")
    run.add_argument("--model-alias")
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
