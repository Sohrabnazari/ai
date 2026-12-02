#!/usr/bin/env python3
"""Plan and bootstrap a project AI environment from the versioned template catalog."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "registry" / "project-templates.json"
PROJECTION_CATALOG = ROOT / "registry" / "provider-projections.json"
PACK_INSTALLER = ROOT / "installer" / "manage.py"
PROVIDERS = {"claude", "codex", "cursor", "gemini", "grok"}


class TemplateError(Exception):
    pass


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def load_json(path: Path, label: str) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TemplateError(f"Cannot read {label}: {exc}") from exc


def load_catalog() -> dict:
    catalog = load_json(CATALOG, "template catalog")
    if catalog.get("schema_version") != "1.0.0":
        raise TemplateError("Unsupported project template catalog version")
    ids = [item.get("id") for item in catalog.get("templates", [])]
    if len(ids) != len(set(ids)):
        raise TemplateError("Duplicate template IDs")
    return {item["id"]: item for item in catalog["templates"]}


def load_projection_catalog() -> dict:
    catalog = load_json(PROJECTION_CATALOG, "provider projection catalog")
    if catalog.get("schema_version") != "1.0.0":
        raise TemplateError("Unsupported provider projection catalog version")
    if set(catalog.get("providers", {})) != PROVIDERS:
        raise TemplateError("Provider projection catalog must define all supported providers")
    return catalog


def detect_project(target: Path) -> dict:
    detected = []
    if (target / "nx.json").is_file():
        detected.append("nx")
    if (target / "pnpm-workspace.yaml").is_file():
        detected.append("pnpm-workspace")
    if (target / "package.json").is_file():
        detected.append("node")
        try:
            package = json.loads((target / "package.json").read_text(encoding="utf-8"))
            dependencies = {**package.get("dependencies", {}), **package.get("devDependencies", {})}
            for name, marker in (("nextjs", "next"), ("react", "react"), ("vue", "vue"), ("angular", "@angular/core"), ("nestjs", "@nestjs/core")):
                if marker in dependencies:
                    detected.append(name)
            if package.get("packageManager", "").startswith("pnpm"):
                detected.append("pnpm")
        except (OSError, json.JSONDecodeError):
            detected.append("package-json-unreadable")
    if (target / "composer.json").is_file():
        detected.extend(["php", "composer"])
    if (target / "artisan").is_file():
        detected.append("laravel")
    if (target / "pyproject.toml").is_file():
        detected.append("python")
    if (target / "go.mod").is_file():
        detected.append("go")
    if (target / "Cargo.toml").is_file():
        detected.append("rust")
    return {"markers": sorted(set(detected)), "repository_files": sorted(p.name for p in target.iterdir() if p.is_file())[:100]}


def safe_target(value: str) -> Path:
    target = Path(value).expanduser().resolve()
    if not target.is_dir():
        raise TemplateError("Target must be an existing project directory")
    if target == ROOT or ROOT in target.parents:
        raise TemplateError("Refusing to install into this template repository")
    return target


def safe_relative(value: str) -> Path:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise TemplateError(f"Unsafe projection path: {value}")
    return Path(*path.parts)


def assert_no_symlink(target: Path, path: Path) -> None:
    try:
        parts = path.relative_to(target).parts
    except ValueError as exc:
        raise TemplateError(f"Managed path is outside target: {path}") from exc
    current = target
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise TemplateError(f"Refusing symlink in provider projection path: {current}")


def merge_json(existing: dict, incoming: dict) -> dict:
    """Add missing provider defaults while preserving project-owned JSON values."""
    result = dict(existing)
    for key, value in incoming.items():
        if key not in result:
            result[key] = value
        elif isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_json(result[key], value)
        elif isinstance(result[key], list) and isinstance(value, list):
            result[key] = result[key] + [item for item in value if item not in result[key]]
    return result


def provider_projection_plan(target: Path, providers: list[str]) -> list[dict]:
    catalog = load_projection_catalog()
    entries = list(catalog["shared_files"])
    for provider in providers:
        if provider not in PROVIDERS:
            raise TemplateError(f"Unsupported provider: {provider}")
        entries.extend(catalog["providers"][provider]["files"])

    operations = []
    destinations = set()
    for entry in entries:
        source_rel = safe_relative(entry["source"])
        destination_rel = safe_relative(entry["destination"])
        key = destination_rel.as_posix()
        if key in destinations:
            raise TemplateError(f"Duplicate provider projection destination: {key}")
        destinations.add(key)
        source = (ROOT / source_rel).resolve()
        if ROOT not in source.parents or not source.is_file():
            raise TemplateError(f"Invalid provider projection source: {source_rel}")
        destination = target / destination_rel
        assert_no_symlink(target, destination)
        if destination.exists() and not destination.is_file():
            raise TemplateError(f"Projection destination is not a regular file: {key}")
        incoming = source.read_bytes()
        before = destination.read_bytes() if destination.is_file() else None
        strategy = entry["strategy"]

        if before is None:
            action, desired = "create", incoming
        elif strategy == "create-if-missing":
            action, desired = "skip-existing", before
        elif strategy == "merge-json":
            try:
                current_json = json.loads(before.decode("utf-8"))
                incoming_json = json.loads(incoming.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise TemplateError(f"Cannot safely merge JSON projection {key}: {exc}") from exc
            if not isinstance(current_json, dict) or not isinstance(incoming_json, dict):
                raise TemplateError(f"JSON projection must contain objects: {key}")
            incoming_context = incoming_json.get("context", {})
            current_context = current_json.get("context", {})
            if isinstance(incoming_context, dict) and "fileName" in incoming_context:
                if not isinstance(current_context, dict) or ("fileName" in current_context and not isinstance(current_context["fileName"], list)):
                    raise TemplateError(f"Cannot merge Gemini context.fileName because the existing value is not an array: {key}")
            desired = (json.dumps(merge_json(current_json, incoming_json), indent=2) + "\n").encode("utf-8")
            action = "unchanged" if desired == before else "merge"
        else:
            raise TemplateError(f"Unsupported provider projection strategy: {strategy}")
        operations.append({
            "path": key, "destination": destination, "strategy": strategy,
            "action": action, "before": before, "desired": desired
        })
    return operations


def write_atomic(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".ai-project-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except Exception:
        Path(temporary).unlink(missing_ok=True)
        raise


def apply_provider_projections(target: Path, operations: list[dict]) -> list[dict]:
    changed = []
    try:
        for operation in operations:
            action = operation["action"]
            if action in ("skip-existing", "unchanged"):
                changed.append({
                    "path": operation["path"], "action": action,
                    "beforeSha256": digest(operation["before"]) if operation["before"] is not None else None,
                    "afterSha256": digest(operation["desired"])
                })
                continue
            destination = operation["destination"]
            assert_no_symlink(target, destination)
            current = destination.read_bytes() if destination.is_file() else None
            if current != operation["before"]:
                raise TemplateError(f"Provider file changed during apply; refusing overwrite: {operation['path']}")
            if action == "create":
                destination.parent.mkdir(parents=True, exist_ok=True)
                assert_no_symlink(target, destination)
                with destination.open("xb") as handle:
                    handle.write(operation["desired"])
            else:
                write_atomic(destination, operation["desired"])
            changed.append({
                "path": operation["path"], "action": action,
                "beforeSha256": digest(operation["before"]) if operation["before"] is not None else None,
                "afterSha256": digest(operation["desired"])
            })
    except Exception:
        for item in reversed(changed):
            operation = next((op for op in operations if op["path"] == item["path"]), None)
            if not operation or item["action"] in ("skip-existing", "unchanged"):
                continue
            destination = operation["destination"]
            if operation["before"] is None:
                destination.unlink(missing_ok=True)
            else:
                write_atomic(destination, operation["before"])
        raise
    return changed


def render_project_record(target: Path, template: dict, providers: list[str], projection_files: list[dict]) -> dict:
    return {
        "schemaVersion": 1,
        "template": {"id": template["id"], "version": template["version"]},
        "project": {"name": target.name, "root": "."},
        "detected": detect_project(target),
        "selectedPacks": template["packs"],
        "providers": providers,
        "roles": template["roles"],
        "workflows": template["workflows"],
        "providerProjection": {
            "registryVersion": "1.0.0",
            "strategy": "create-if-missing and additive-merge-json",
            "files": projection_files
        },
        "ownership": {
            "sourceOfTruth": ".ai/project.json",
            "generatedBy": "Sohrabnazari/ai"
        },
        "generatedAt": datetime.now(timezone.utc).isoformat()
    }


def pack_plan(target: Path, packs: list[str]) -> str:
    if not packs:
        return "No capability packs selected; only project metadata and provider instructions will be generated."
    result = subprocess.run(
        [sys.executable, str(PACK_INSTALLER), "plan", str(target), *packs],
        cwd=ROOT, text=True, capture_output=True
    )
    if result.returncode:
        raise TemplateError(result.stderr.strip() or result.stdout.strip() or "Pack planning failed")
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List available and planned templates")
    inspect = commands.add_parser("inspect", help="Show one template")
    inspect.add_argument("template")
    for command in ("plan", "apply"):
        cmd = commands.add_parser(command, help="Preview or apply a project template")
        cmd.add_argument("target")
        cmd.add_argument("template")
        cmd.add_argument("--provider", action="append", choices=sorted(PROVIDERS), default=[])
    args = parser.parse_args()
    catalog = load_catalog()

    if args.command == "list":
        for item in catalog.values():
            print(f"{item['id']:22} {item['status']:10} {item['name']}")
        return 0
    if args.command == "inspect":
        if args.template not in catalog:
            raise TemplateError(f"Unknown template: {args.template}")
        print(json.dumps(catalog[args.template], indent=2))
        return 0

    target = safe_target(args.target)
    if args.template not in catalog:
        raise TemplateError(f"Unknown template: {args.template}")
    template = catalog[args.template]
    if template["status"] != "available":
        raise TemplateError(f"Template '{args.template}' is planned, not installable yet")
    providers = args.provider or template["providers"]
    ai_dir = target / ".ai"
    if ai_dir.is_symlink():
        raise TemplateError("Refusing to write through a symlinked .ai directory")
    if ai_dir.exists() and not ai_dir.is_dir():
        raise TemplateError("Target .ai path exists and is not a directory")
    record_path = ai_dir / "project.json"
    if record_path.is_symlink():
        raise TemplateError("Refusing to overwrite a symlinked project configuration")
    if record_path.exists():
        raise TemplateError(f"{record_path} already exists; refusing to overwrite project-owned configuration")

    record_parent = ai_dir
    assert_no_symlink(target, record_parent)
    projection_operations = provider_projection_plan(target, providers)
    preview = pack_plan(target, template["packs"])
    print(f"Template: {template['id']}@{template['version']}")
    print(f"Target: {target}")
    print("Detected: " + (", ".join(detect_project(target)["markers"]) or "no known stack markers"))
    print("Providers: " + ", ".join(providers))
    print(preview)
    print("Provider projections:")
    for operation in projection_operations:
        print(f"  {operation['action']:14} {operation['path']} [{operation['strategy']}]")

    if args.command == "plan":
        print("Dry run only. Use 'apply' to write the project configuration.")
        return 0

    if template["packs"]:
        result = subprocess.run(
            [sys.executable, str(PACK_INSTALLER), "install", str(target), *template["packs"], "--apply"],
            cwd=ROOT
        )
        if result.returncode:
            raise TemplateError("Capability pack installation failed; project manifest was not written")
    projection_files = apply_provider_projections(target, projection_operations)
    record = render_project_record(target, template, providers, projection_files)
    record_path.parent.mkdir(parents=True, exist_ok=True)
    assert_no_symlink(target, record_path)
    try:
        with record_path.open("x", encoding="utf-8") as handle:
            json.dump(record, handle, indent=2)
            handle.write("\n")
    except FileExistsError as exc:
        raise TemplateError(f"{record_path} appeared during installation; refusing to overwrite it") from exc
    print(f"Created {record_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except TemplateError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
