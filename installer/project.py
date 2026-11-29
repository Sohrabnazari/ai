#!/usr/bin/env python3
"""Plan and bootstrap a project AI environment from the versioned template catalog."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "registry" / "project-templates.json"
PACK_INSTALLER = ROOT / "installer" / "manage.py"
PROVIDERS = {"claude", "codex", "cursor", "gemini", "grok"}


class TemplateError(Exception):
    pass


def load_catalog() -> dict:
    try:
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TemplateError(f"Cannot read template catalog: {exc}") from exc
    if catalog.get("schema_version") != "1.0.0":
        raise TemplateError("Unsupported project template catalog version")
    ids = [item.get("id") for item in catalog.get("templates", [])]
    if len(ids) != len(set(ids)):
        raise TemplateError("Duplicate template IDs")
    return {item["id"]: item for item in catalog["templates"]}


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


def render_project_record(target: Path, template: dict, providers: list[str]) -> dict:
    detected = detect_project(target)
    return {
        "schemaVersion": 1,
        "template": {"id": template["id"], "version": template["version"]},
        "project": {"name": target.name, "root": "."},
        "detected": detected,
        "selectedPacks": template["packs"],
        "providers": providers or template["providers"],
        "roles": template["roles"],
        "workflows": template["workflows"],
        "ownership": {
            "sourceOfTruth": ".ai/project.json",
            "generatedBy": "Sohrabnazari/ai",
            "providerProjection": "not-generated-by-this-command"
        },
        "generatedAt": datetime.now(timezone.utc).isoformat()
    }


def pack_plan(target: Path, packs: list[str]) -> str:
    if not packs:
        return "No capability packs selected; only the project manifest will be created."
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

    record = render_project_record(target, template, args.provider)
    preview = pack_plan(target, template["packs"])
    print(f"Template: {template['id']}@{template['version']}")
    print(f"Target: {target}")
    print("Detected: " + (", ".join(record["detected"]["markers"]) or "no known stack markers"))
    print("Providers: " + ", ".join(record["providers"]))
    print(preview)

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
    record_path.parent.mkdir(parents=True, exist_ok=True)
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
