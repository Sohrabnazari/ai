#!/usr/bin/env python3
"""Safely project installed capability packs into a target project's Claude scope.

Pack staging remains owned by installer/manage.py. This tool projects only
selected Claude skills, agents, rules and non-conflicting project settings.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
LOCK_PATH = Path(".ai/project-attachments.json")
PACK_LOCK_PATH = Path(".ai/lock.json")
BACKUP_ROOT = Path(".ai/backups/project-attachments")


class AttachError(Exception):
    """A safe project-attachment failure."""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(value) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8")


def safe_relative(value: str) -> Path:
    path = PurePosixPath(value)
    if not value or "\\\\" in value or path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise AttachError("Unsafe relative path: " + value)
    return Path(*path.parts)


def assert_no_symlink(target: Path, path: Path) -> None:
    try:
        parts = path.relative_to(target).parts
    except ValueError as exc:
        raise AttachError("Managed path escapes project: " + str(path)) from exc
    current = target
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise AttachError("Refusing symlink in managed path: " + str(current))


def read_json(path: Path, label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AttachError(f"Cannot read {label} ({path}): {exc}") from exc


def resolve_packs(requested):
    registry = read_json(ROOT / "registry/packs.json", "pack registry")
    catalog = {}
    for pack_id, relative in registry.items():
        folder = (ROOT / safe_relative(relative)).resolve()
        if folder.parent != (ROOT / "packs").resolve():
            raise AttachError("Pack registry path escapes packs/: " + relative)
        manifest = read_json(folder / "manifest.json", "pack manifest")
        if manifest.get("id") != pack_id:
            raise AttachError("Pack manifest ID mismatch: " + pack_id)
        catalog[pack_id] = (folder, manifest)

    ordered, visiting, done = [], set(), set()

    def visit(pack_id):
        if pack_id not in catalog:
            raise AttachError("Unknown pack: " + pack_id)
        if pack_id in visiting:
            raise AttachError("Pack dependency cycle: " + pack_id)
        if pack_id in done:
            return
        visiting.add(pack_id)
        dependencies = catalog[pack_id][1].get("dependencies", {})
        for dependency in dependencies.get("packs", []):
            visit(dependency)
        visiting.remove(pack_id)
        done.add(pack_id)
        ordered.append(pack_id)

    for pack_id in requested:
        visit(pack_id)
    return ordered, catalog


def _read_source(folder: Path, relative: str) -> tuple[Path, bytes]:
    source_rel = safe_relative(relative)
    source = (folder / source_rel).resolve()
    if folder.resolve() not in source.parents or not source.is_file():
        raise AttachError("Invalid pack source: " + relative)
    return source, source.read_bytes()


def _collect_projection(pack_id, folder, manifest, skills_registry):
    files = []
    for skill_id in manifest.get("dependencies", {}).get("skills", []):
        if skill_id not in skills_registry:
            raise AttachError(f"Pack {pack_id} references unregistered skill {skill_id}")
        skill_folder = (ROOT / safe_relative(skills_registry[skill_id])).resolve()
        if skill_folder.parent != (ROOT / "skills").resolve():
            raise AttachError("Skill registry path escapes skills/: " + skills_registry[skill_id])
        source, content = _read_source(skill_folder, "SKILL.md")
        files.append((f".claude/skills/{skill_id}/SKILL.md", source, content, pack_id, "skill"))

    agents = sorted((folder / "agents").glob("*.md")) if (folder / "agents").is_dir() else []
    for candidate in agents:
        source, content = _read_source(folder, candidate.relative_to(folder).as_posix())
        files.append((f".claude/agents/{source.name}", source, content, pack_id, "agent"))

    rule_sources = []
    for relative in ("CLAUDE.frontend.md", "CLAUDE.workflow.md", "providers/claude.md"):
        candidate = folder / relative
        if candidate.is_file():
            safe_source, _ = _read_source(folder, relative)
            rule_sources.append(safe_source)
    if rule_sources:
        chunks = [f"<!-- ai-dev-kit-managed:{pack_id} -->\n"]
        for source in rule_sources:
            chunks.append(f"\n<!-- source: {source.relative_to(folder).as_posix()} -->\n")
            chunks.append(source.read_text(encoding="utf-8").rstrip() + "\n")
        destination = f".claude/rules/ai-dev-kit-{pack_id}.md"
        files.append((destination, rule_sources[0], "".join(chunks).encode("utf-8"), pack_id, "rule"))

    settings = {}
    for relative in ("claude.settings.json", "settings.claude.json"):
        candidate = folder / relative
        if candidate.is_file():
            value = read_json(candidate, f"{pack_id} Claude settings")
            if not isinstance(value, dict):
                raise AttachError(f"Claude settings must be a JSON object: {candidate}")
            settings = merge_objects(settings, value, f"{pack_id}:{relative}")
    return files, settings


def merge_objects(target, incoming, source_label):
    result = copy.deepcopy(target)
    for key, value in incoming.items():
        if key not in result:
            result[key] = copy.deepcopy(value)
        elif isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_objects(result[key], value, source_label)
        elif isinstance(result[key], list) and isinstance(value, list):
            merged = copy.deepcopy(result[key])
            for item in value:
                if item not in merged:
                    merged.append(copy.deepcopy(item))
            result[key] = merged
        elif result[key] != value:
            raise AttachError(
                f"Settings conflict at {source_label}: key '{key}' already has a different value; "
                "the existing project setting was not overwritten."
            )
    return result


def load_attachment_lock(target):
    path = target / LOCK_PATH
    assert_no_symlink(target, path)
    if not path.exists():
        return {"schemaVersion": 1, "provider": "claude-code", "packs": {}, "files": {}, "settings": None}
    lock = read_json(path, "project attachment lock")
    if lock.get("schemaVersion") != 1 or lock.get("provider") != "claude-code":
        raise AttachError("Unsupported project attachment lock schema")
    if not isinstance(lock.get("packs"), dict) or not isinstance(lock.get("files"), dict):
        raise AttachError("Malformed project attachment lock")
    return lock


def build_plan(target: Path, requested, include_settings=True):
    target = target.resolve()
    if not target.is_dir() or target == ROOT:
        raise AttachError("Target must be an existing project directory, not this template repository")
    packs, catalog = resolve_packs(requested)
    install_lock_path = target / PACK_LOCK_PATH
    assert_no_symlink(target, install_lock_path)
    if not install_lock_path.is_file():
        raise AttachError("No .ai/lock.json found. Stage packs first with installer/manage.py.")
    install_lock = read_json(install_lock_path, "safe-installer lock")
    installed = install_lock.get("packs", {})
    for pack_id in packs:
        if pack_id not in installed:
            raise AttachError(f"Pack '{pack_id}' is not staged. Run installer/manage.py install for the selected packs first.")
        staged_pack = target / ".ai/vendor/packs" / pack_id
        assert_no_symlink(target, staged_pack)
        if not staged_pack.is_dir():
            raise AttachError(f"Staged pack directory is missing: .ai/vendor/packs/{pack_id}")

    skills_registry = read_json(ROOT / "registry/skills.json", "skill registry")
    lock = load_attachment_lock(target)
    operations, conflicts, desired_settings = [], [], {}
    desired_packs = {}
    projected_paths = set()

    for pack_id in packs:
        folder, manifest = catalog[pack_id]
        desired_packs[pack_id] = manifest["version"]
        files, settings = _collect_projection(pack_id, folder, manifest, skills_registry)
        for relative, source, content, owner, kind in files:
            if relative in projected_paths:
                raise AttachError("Multiple selected packs project to the same destination: " + relative)
            projected_paths.add(relative)
            destination = target / safe_relative(relative)
            assert_no_symlink(target, destination)
            source_hash = digest(content)
            previous = lock["files"].get(relative)
            current_hash = digest(destination.read_bytes()) if destination.is_file() else None
            if destination.exists() and not destination.is_file():
                action = "conflict"
                conflicts.append(relative)
            elif current_hash is None:
                action = "create"
            elif previous:
                if current_hash != previous.get("installedHash"):
                    action = "conflict"
                    conflicts.append(relative)
                else:
                    action = "unchanged" if current_hash == source_hash else "update"
            elif current_hash == source_hash:
                action = "skip-identical-unowned"
            else:
                action = "conflict"
                conflicts.append(relative)
            operations.append({
                "path": relative, "source": str(source), "owner": owner,
                "kind": kind, "sourceHash": source_hash, "action": action,
                "content": content,
            })

        if include_settings and settings:
            desired_settings = merge_objects(desired_settings, settings, pack_id)

    settings_operation = None
    if include_settings and desired_settings:
        settings_path = target / ".claude/settings.json"
        assert_no_symlink(target, settings_path)
        previous = lock.get("settings")
        current = read_json(settings_path, "project Claude settings") if settings_path.exists() else {}
        if not isinstance(current, dict):
            raise AttachError("Project .claude/settings.json must contain a JSON object")
        current_hash = digest(settings_path.read_bytes()) if settings_path.is_file() else None
        if previous and current_hash != previous.get("installedHash"):
            conflicts.append(".claude/settings.json")
        merged = merge_objects(current, desired_settings, "selected packs")
        output = canonical_json(merged)
        if merged != current:
            settings_operation = {
                "path": ".claude/settings.json",
                "action": "create" if current_hash is None else "merge",
                "content": output,
                "sourceHash": digest(output),
            }

    return {
        "target": str(target),
        "packs": desired_packs,
        "operations": operations,
        "settings": settings_operation,
        "conflicts": sorted(set(conflicts)),
        "lock": lock,
    }


def _atomic_write(path: Path, content: bytes):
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


def apply_plan(plan):
    if plan["conflicts"]:
        raise AttachError("Attachment aborted; resolve conflicts before applying: " + ", ".join(plan["conflicts"]))
    target = Path(plan["target"])
    lock_path = target / LOCK_PATH
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup_dir = target / BACKUP_ROOT / timestamp
    assert_no_symlink(target, backup_dir)
    writes = [op for op in plan["operations"] if op["action"] in {"create", "update"}]
    settings_op = plan["settings"]
    if not writes and settings_op is None:
        return {"status": "unchanged", "files": [], "backup": None}

    backup_records = []
    destinations = [target / safe_relative(op["path"]) for op in writes]
    if settings_op:
        destinations.append(target / safe_relative(settings_op["path"]))
    for path in destinations:
        assert_no_symlink(target, path)

    old_lock_bytes = lock_path.read_bytes() if lock_path.is_file() else None
    try:
        for path in destinations:
            if path.is_file():
                relative = path.relative_to(target).as_posix()
                backup = backup_dir / safe_relative(relative)
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, backup)
                backup_records.append({"path": relative, "existed": True, "backup": str(backup.relative_to(target))})
            else:
                backup_records.append({"path": path.relative_to(target).as_posix(), "existed": False})

        for operation in writes:
            _atomic_write(target / safe_relative(operation["path"]), operation["content"])
        if settings_op:
            _atomic_write(target / safe_relative(settings_op["path"]), settings_op["content"])

        lock = copy.deepcopy(plan["lock"])
        lock["packs"].update(plan["packs"])
        for operation in writes:
            if operation["action"] != "skip-identical-unowned":
                lock["files"][operation["path"]] = {
                    "owner": operation["owner"], "kind": operation["kind"],
                    "installedHash": operation["sourceHash"],
                }
        if settings_op:
            lock["settings"] = {"installedHash": settings_op["sourceHash"], "path": settings_op["path"]}
        lock["updatedAt"] = timestamp
        lock["lastBackup"] = str(backup_dir.relative_to(target))
        _atomic_write(lock_path, canonical_json(lock))
        _atomic_write(backup_dir / "backup.json", canonical_json({
            "createdAt": timestamp, "files": backup_records,
            "previousLock": old_lock_bytes.decode("utf-8") if old_lock_bytes else None,
        }))
    except Exception:
        for record in reversed(backup_records):
            destination = target / safe_relative(record["path"])
            backup_relative = record.get("backup")
            if record["existed"] and backup_relative:
                backup = target / safe_relative(backup_relative)
                if backup.is_file():
                    _atomic_write(destination, backup.read_bytes())
            elif not record["existed"]:
                destination.unlink(missing_ok=True)
        if old_lock_bytes is None:
            lock_path.unlink(missing_ok=True)
        else:
            _atomic_write(lock_path, old_lock_bytes)
        raise

    return {
        "status": "applied",
        "files": [operation["path"] for operation in writes] + ([settings_op["path"]] if settings_op else []),
        "backup": str(backup_dir.relative_to(target)),
    }


def status(target: Path):
    target = target.resolve()
    lock = load_attachment_lock(target)
    results = []
    for relative, record in lock["files"].items():
        path = target / safe_relative(relative)
        assert_no_symlink(target, path)
        actual = digest(path.read_bytes()) if path.is_file() else None
        results.append({"path": relative, "status": "clean" if actual == record.get("installedHash") else "drift"})
    settings = lock.get("settings")
    if settings:
        path = target / safe_relative(settings["path"])
        assert_no_symlink(target, path)
        actual = digest(path.read_bytes()) if path.is_file() else None
        results.append({"path": settings["path"], "status": "clean" if actual == settings.get("installedHash") else "drift"})
    return {"provider": "claude-code", "packs": lock["packs"], "files": results,
            "driftCount": sum(item["status"] == "drift" for item in results)}


def _print_plan(plan):
    print("Target: " + plan["target"])
    print("Packs: " + ", ".join(f"{key}@{value}" for key, value in plan["packs"].items()))
    for operation in plan["operations"]:
        print(f"{operation['action']:24} {operation['path']}")
    if plan["settings"]:
        print(f"{plan['settings']['action']:24} {plan['settings']['path']}")
    if plan["conflicts"]:
        print("Conflicts (no files will be written):")
        for conflict in plan["conflicts"]:
            print("  " + conflict)
    else:
        print("No ownership or settings conflicts detected.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "apply"):
        command = sub.add_parser(name)
        command.add_argument("target", type=Path)
        command.add_argument("packs", nargs="+")
        command.add_argument("--no-settings", action="store_true",
                             help="Project skills/agents/rules without merging .claude/settings.json.")
    sub.choices["apply"].add_argument("--yes", action="store_true",
                                      help="Confirm the project-local attachment writes.")
    status_parser = sub.add_parser("status")
    status_parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            print(json.dumps(status(args.target), indent=2))
            return 0
        plan = build_plan(args.target, args.packs, include_settings=not args.no_settings)
        _print_plan(plan)
        if args.command == "plan":
            return 2 if plan["conflicts"] else 0
        if not args.yes:
            raise AttachError("Apply requires --yes. Review the plan first.")
        result = apply_plan(plan)
        print(json.dumps(result, indent=2))
        return 0
    except (AttachError, OSError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
