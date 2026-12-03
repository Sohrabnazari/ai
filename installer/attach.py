#!/usr/bin/env python3
"""Safely attach selected kit skills and a Claude instruction bridge to a project.

Capability packs remain owned by installer/manage.py. This command plans their
installation, but applies only skill files and the project-local profile bridge.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))
import machine
import manage

LOCK = Path(".ai/attachment-lock.json")
BACKUPS = Path(".ai/attachment-backups")
MAX_FILES = 200
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 10 * 1024 * 1024


class AttachmentError(Exception):
    pass


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AttachmentError(f"Cannot read {path}: {exc}") from exc


def safe_rel(value: str) -> Path:
    pure = PurePosixPath(value)
    if not value or pure.is_absolute() or any(part in {"", ".", ".."} for part in pure.parts):
        raise AttachmentError(f"Unsafe project-relative path: {value}")
    return Path(*pure.parts)


def assert_no_symlink(target: Path, path: Path) -> None:
    try:
        parts = path.relative_to(target).parts
    except ValueError as exc:
        raise AttachmentError(f"Managed path escapes target: {path}") from exc
    current = target
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise AttachmentError(f"Refusing symlink in managed path: {current}")


def validate_target(value: Path) -> Path:
    raw = Path(value).expanduser()
    if raw.is_symlink():
        raise AttachmentError("Target directory cannot be a symlink")
    target = raw.resolve()
    if not target.is_dir() or target == ROOT:
        raise AttachmentError("Target must be an existing project directory, not this kit repository")
    return target


def load_profile(path: Path) -> dict:
    profile = read_json(path)
    try:
        machine.validate_profile(profile)
    except machine.MachineError as exc:
        raise AttachmentError(f"Invalid machine profile: {exc}") from exc
    return profile


def load_skill_registry() -> dict:
    registry = read_json(ROOT / "registry" / "skills.json")
    if not isinstance(registry, dict):
        raise AttachmentError("Skill registry must be a JSON object")
    return registry


def skill_files(skill_id: str, registry: dict) -> dict[str, bytes]:
    if skill_id not in registry:
        raise AttachmentError(f"Unknown skill: {skill_id}")
    relative = safe_rel(registry[skill_id])
    source_path = ROOT / relative
    if source_path.is_symlink():
        raise AttachmentError(f"Refusing symlinked skill source: {skill_id}")
    source_dir = source_path.resolve()
    skills_root = (ROOT / "skills").resolve()
    if skills_root not in source_dir.parents or not source_dir.is_dir():
        raise AttachmentError(f"Skill source escapes skills/: {skill_id}")
    collected = {}
    total = 0
    for source in sorted(source_dir.rglob("*")):
        if source.is_symlink():
            raise AttachmentError(f"Refusing symlink in skill source: {source}")
        if not source.is_file():
            continue
        rel = source.relative_to(source_dir)
        if any(part in {"__pycache__", ".git"} for part in rel.parts) or source.name == ".DS_Store":
            continue
        size = source.stat().st_size
        if size > MAX_FILE_BYTES:
            raise AttachmentError(f"Skill file exceeds {MAX_FILE_BYTES} bytes: {source}")
        total += size
        if total > MAX_TOTAL_BYTES:
            raise AttachmentError(f"Skill exceeds {MAX_TOTAL_BYTES} total bytes: {skill_id}")
        if len(collected) >= MAX_FILES:
            raise AttachmentError(f"Skill exceeds {MAX_FILES} files: {skill_id}")
        destination = (Path(".claude") / "skills" / skill_id / rel).as_posix()
        safe_rel(destination)
        collected[destination] = source.read_bytes()
    if "SKILL.md" not in {Path(p).name for p in collected}:
        raise AttachmentError(f"Skill has no SKILL.md: {skill_id}")
    return collected


def load_lock(target: Path) -> dict:
    path = target / LOCK
    assert_no_symlink(target, path)
    if not path.exists():
        return {"schemaVersion": 1, "profileId": None, "files": {}}
    lock = read_json(path)
    if lock.get("schemaVersion") != 1 or not isinstance(lock.get("files"), dict):
        raise AttachmentError("Unsupported attachment lockfile")
    return lock


def profile_projection(profile: dict, packs: list[str], skills: list[str]) -> bytes:
    # Authentication is intentionally excluded from the project projection.
    projection = {
        "schemaVersion": 1,
        "profileId": profile["id"],
        "provider": profile["provider"],
        "execution": profile["execution"],
        "roles": profile["roles"],
        "integrations": profile["integrations"],
        "selectedPacks": packs,
        "selectedSkills": skills,
        "authentication": "local-interactive-not-projected",
    }
    return (json.dumps(projection, indent=2, sort_keys=True) + "\n").encode("utf-8")


def build_plan(target: Path, packs: list[str], skills: list[str], profile_path: Path) -> dict:
    target = validate_target(target)
    profile = load_profile(profile_path)
    pack_catalog = manage.catalog()
    resolved_packs = manage.resolve(list(dict.fromkeys(packs)), pack_catalog) if packs else []
    required_skills = []
    for pack_id in resolved_packs:
        required_skills.extend(pack_catalog[pack_id][1].get("dependencies", {}).get("skills", []))
    selected_skills = list(dict.fromkeys(required_skills + skills))
    registry = load_skill_registry()

    desired: dict[str, tuple[bytes, str]] = {}
    agents_path = ROOT / "core" / "instructions" / "AGENTS.md"
    desired["AGENTS.md"] = (agents_path.read_bytes(), "create-if-missing")
    desired["CLAUDE.md"] = (b"@AGENTS.md\n", "create-if-missing")
    desired[".ai/project-profile.json"] = (
        profile_projection(profile, resolved_packs, selected_skills),
        "replace-if-unmodified",
    )
    for skill_id in selected_skills:
        desired.update({path: (content, "replace-if-unmodified") for path, content in skill_files(skill_id, registry).items()})

    lock = load_lock(target)
    lock_path = target / LOCK
    lock_file_hash = digest(lock_path.read_bytes()) if lock_path.is_file() else None
    operations = []
    conflicts = []
    for key, (content, strategy) in sorted(desired.items()):
        relative = safe_rel(key)
        destination = target / relative
        assert_no_symlink(target, destination)
        if destination.exists() and not destination.is_file():
            raise AttachmentError(f"Managed destination is not a regular file: {key}")
        current_hash = digest(destination.read_bytes()) if destination.is_file() else None
        source_hash = digest(content)
        previous = lock["files"].get(key)
        if current_hash is None:
            action = "create"
        elif strategy == "create-if-missing":
            action = "skip-existing"
        elif previous and previous.get("installedHash") == current_hash:
            action = "unchanged" if current_hash == source_hash else "update"
        else:
            action = "conflict"
            conflicts.append(key)
        operations.append({
            "path": key, "strategy": strategy, "action": action,
            "sourceHash": source_hash, "currentHash": current_hash, "content": content,
        })

    pack_summary = {"resolved": resolved_packs, "operations": [], "conflicts": []}
    pack_command = None
    if resolved_packs:
        _, pack_ops, pack_conflicts, *_ = manage.plan(target, resolved_packs)
        pack_summary["operations"] = [{"path": op["path"], "action": op["action"], "pack": op["pack"]} for op in pack_ops]
        pack_summary["conflicts"] = pack_conflicts
        pack_command = ["python3", "installer/manage.py", "install", str(target), *resolved_packs, "--apply"]

    preserved = []
    for key in (".claude/settings.json", ".claude/settings.local.json", ".mcp.json"):
        if (target / key).exists():
            preserved.append(key)
    manual = []
    if (target / "CLAUDE.md").exists():
        manual.append("Existing CLAUDE.md was preserved. Add @AGENTS.md manually if you want the shared instruction bridge.")
    if pack_command:
        manual.append("Review and run the separate safe pack-installer command after this attachment plan: " + " ".join(pack_command))
    return {
        "schemaVersion": 1,
        "target": str(target),
        "profileId": profile["id"],
        "packs": pack_summary,
        "skills": selected_skills,
        "projectFiles": [{k: v for k, v in op.items() if k != "content"} for op in operations],
        "conflicts": conflicts + pack_summary["conflicts"],
        "preservedNativeConfig": preserved,
        "manualSteps": manual,
        "safety": {
            "dryRunByDefault": True,
            "existingAgentsAndClaudeFilesNeverOverwritten": True,
            "nativeSettingsAndMcpNeverModified": True,
            "credentialsProjected": False,
            "shellExecution": False,
            "symlinksRejected": True,
        },
        "_operations": operations,
        "_profile": profile,
        "_lock": lock,
        "_lock_file_hash": lock_file_hash,
    }


def write_atomic(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".ai-attach-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def apply_plan(plan: dict, target: Path) -> dict:
    if plan["conflicts"]:
        raise AttachmentError("Attachment aborted due to conflicts: " + ", ".join(plan["conflicts"]))
    operations = [op for op in plan["_operations"] if op["action"] in {"create", "update"}]
    if not operations:
        return {"applied": False, "reason": "No project files need changes.", "changed": []}

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = target / BACKUPS / stamp
    assert_no_symlink(target, backup)
    backup.mkdir(parents=True, exist_ok=False)
    old_lock = plan["_lock"]
    lock_path = target / LOCK
    current_lock_hash = digest(lock_path.read_bytes()) if lock_path.is_file() else None
    if current_lock_hash != plan["_lock_file_hash"]:
        raise AttachmentError("Attachment lock changed after planning; rerun plan before applying")
    old_lock_hash = digest(lock_path.read_bytes()) if lock_path.is_file() else None
    records = []
    new_lock = json.loads(json.dumps(old_lock))
    new_lock["profileId"] = plan["profileId"]
    staged = []
    try:
        for op in operations:
            destination = target / safe_rel(op["path"])
            assert_no_symlink(target, destination)
            current_hash = digest(destination.read_bytes()) if destination.is_file() else None
            if current_hash != op["currentHash"]:
                raise AttachmentError("Project file changed after planning; rerun plan before applying: " + op["path"])
            existed = destination.is_file()
            record = {"path": op["path"], "existed": existed, "installedHash": op["sourceHash"]}
            if existed:
                backup_file = backup / safe_rel(op["path"])
                backup_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, backup_file)
                record["backupHash"] = digest(backup_file.read_bytes())
            records.append(record)
            new_lock["files"][op["path"]] = {"installedHash": op["sourceHash"], "strategy": op["strategy"]}
            fd, temporary = tempfile.mkstemp(prefix=".ai-attach-", dir=destination.parent if destination.parent.exists() else target)
            with os.fdopen(fd, "wb") as stream:
                stream.write(op["content"])
                stream.flush()
                os.fsync(stream.fileno())
            staged.append((Path(temporary), destination))
        lock_bytes = (json.dumps(new_lock, indent=2, sort_keys=True) + "\n").encode("utf-8")
        for temporary, destination in staged:
            destination.parent.mkdir(parents=True, exist_ok=True)
            os.replace(temporary, destination)
        write_atomic(lock_path, lock_bytes)
        metadata = {
            "schemaVersion": 1, "createdAt": stamp, "files": records,
            "previousLock": old_lock, "previousLockHash": old_lock_hash,
            "installedLockHash": digest(lock_bytes),
        }
        write_atomic(backup / "backup.json", (json.dumps(metadata, indent=2) + "\n").encode("utf-8"))
    except Exception:
        for temporary, _ in staged:
            temporary.unlink(missing_ok=True)
        for record in reversed(records):
            destination = target / safe_rel(record["path"])
            backup_file = backup / safe_rel(record["path"])
            if record["existed"] and backup_file.is_file():
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backup_file, destination)
            elif not record["existed"]:
                destination.unlink(missing_ok=True)
        if old_lock_hash is None:
            lock_path.unlink(missing_ok=True)
        else:
            write_atomic(lock_path, (json.dumps(old_lock, indent=2, sort_keys=True) + "\n").encode("utf-8"))
        raise
    return {"applied": True, "changed": [op["path"] for op in operations], "backup": str(backup)}


def rollback(target: Path) -> dict:
    target = validate_target(target)
    backup_root = target / BACKUPS
    assert_no_symlink(target, backup_root)
    backups = sorted(p for p in backup_root.iterdir() if p.is_dir() and (p / "backup.json").is_file()) if backup_root.exists() else []
    if not backups:
        raise AttachmentError("No attachment backup is available")
    folder = backups[-1]
    assert_no_symlink(target, folder / "backup.json")
    metadata = read_json(folder / "backup.json")
    lock_path = target / LOCK
    assert_no_symlink(target, lock_path)
    current_lock_hash = digest(lock_path.read_bytes()) if lock_path.is_file() else None
    if current_lock_hash != metadata.get("installedLockHash"):
        raise AttachmentError("Rollback conflict: attachment lock changed after installation")
    for record in metadata["files"]:
        destination = target / safe_rel(record["path"])
        backup_file = folder / safe_rel(record["path"])
        assert_no_symlink(target, destination)
        assert_no_symlink(target, backup_file)
        current_hash = digest(destination.read_bytes()) if destination.is_file() else None
        if current_hash != record["installedHash"]:
            raise AttachmentError("Rollback conflict: project file changed after attachment: " + record["path"])
        if record["existed"] and (not backup_file.is_file() or digest(backup_file.read_bytes()) != record.get("backupHash")):
            raise AttachmentError("Rollback backup is missing or modified: " + record["path"])
    for record in reversed(metadata["files"]):
        destination = target / safe_rel(record["path"])
        backup_file = folder / safe_rel(record["path"])
        if record["existed"]:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup_file, destination)
        else:
            destination.unlink(missing_ok=True)
    previous_lock = metadata.get("previousLock")
    if metadata.get("previousLockHash") is None:
        lock_path.unlink(missing_ok=True)
    else:
        write_atomic(lock_path, (json.dumps(previous_lock, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return {"rolledBack": True, "backup": str(folder), "files": [x["path"] for x in metadata["files"]]}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("plan", "apply"):
        item = sub.add_parser(command)
        item.add_argument("target", type=Path)
        item.add_argument("--profile", type=Path, default=ROOT / "profiles" / "claude-max.json")
        item.add_argument("--packs", nargs="*", default=[])
        item.add_argument("--skills", nargs="*", default=[])
    status = sub.add_parser("status")
    status.add_argument("target", type=Path)
    undo = sub.add_parser("rollback")
    undo.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            target = validate_target(args.target)
            print(json.dumps(load_lock(target), indent=2))
            return 0
        if args.command == "rollback":
            print(json.dumps(rollback(args.target), indent=2))
            return 0
        plan = build_plan(args.target, args.packs, args.skills, args.profile)
        public = {k: v for k, v in plan.items() if not k.startswith("_")}
        print(json.dumps(public, indent=2))
        if args.command == "plan":
            return 1 if plan["conflicts"] else 0
        result = apply_plan(plan, Path(plan["target"]))
        print(json.dumps(result, indent=2))
        return 0
    except (AttachmentError, manage.Error) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
