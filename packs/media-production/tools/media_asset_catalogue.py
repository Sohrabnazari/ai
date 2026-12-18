#!/usr/bin/env python3
"""Offline rights-aware asset catalogue validation for AI Video Studio.

Reads a project-local manifest and verifies path confinement, file hashes, license/usage
gates, consent records, and generated-asset provenance. Never searches, downloads, copies,
executes, or uploads media.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path, PurePosixPath

SCHEMA_VERSION = "1.0.0"
MAX_ASSET_BYTES = 250 * 1024 * 1024
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
SHA_RE = re.compile(r"^[a-f0-9]{64}$")
MEDIA_TYPES = {"image", "video", "audio", "font", "model", "other"}
SOURCE_KINDS = {"user-owned", "project-library", "licensed-catalogue", "generated", "procedural"}
RIGHTS_STATUSES = {"verified", "user-owned", "unknown", "restricted"}
CONSENT_STATUSES = {"not_applicable", "granted", "pending", "denied"}

class CatalogueError(ValueError):
    pass

def _object(value, label, required, optional=()):
    if not isinstance(value, dict):
        raise CatalogueError(f"{label} must be an object")
    missing, extra = set(required) - set(value), set(value) - set(required) - set(optional)
    if missing:
        raise CatalogueError(f"{label} is missing {sorted(missing)}")
    if extra:
        raise CatalogueError(f"{label} has unknown fields {sorted(extra)}")

def _text(value, label):
    if not isinstance(value, str) or not value.strip() or any(ord(ch) < 32 for ch in value):
        raise CatalogueError(f"{label} must be a non-empty string without control characters")
    return value

def _sha256(path):
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_ASSET_BYTES:
                raise CatalogueError(f"asset exceeds {MAX_ASSET_BYTES} byte limit")
            digest.update(chunk)
    return digest.hexdigest(), size

def validate_catalogue(manifest, workspace):
    _object(manifest, "catalogue", {"schema_version", "production_id", "intended_use", "assets"})
    if manifest["schema_version"] != SCHEMA_VERSION:
        raise CatalogueError("unsupported schema_version")
    production_id = _text(manifest["production_id"], "production_id")
    if not ID_RE.fullmatch(production_id):
        raise CatalogueError("production_id is malformed")
    intended_use = manifest["intended_use"]
    if not isinstance(intended_use, str) or intended_use not in {"commercial", "non-commercial", "internal"}:
        raise CatalogueError("intended_use is invalid")
    if not isinstance(manifest["assets"], list) or not manifest["assets"]:
        raise CatalogueError("assets must be a non-empty array")

    root = Path(workspace).resolve(strict=True)
    blockers, verified, seen_ids, seen_paths = [], [], set(), set()
    for index, asset in enumerate(manifest["assets"]):
        label = f"assets[{index}]"
        _object(asset, label, {"asset_id", "path", "sha256", "media_type", "source", "rights", "consent"}, {"provenance"})
        asset_id = _text(asset["asset_id"], f"{label}.asset_id")
        if not ID_RE.fullmatch(asset_id) or asset_id in seen_ids:
            raise CatalogueError(f"{label}.asset_id is malformed or duplicated")
        seen_ids.add(asset_id)

        relative = _text(asset["path"], f"{label}.path")
        pure = PurePosixPath(relative)
        if pure.is_absolute() or "\\" in relative or any(part in {"", ".", ".."} for part in relative.split("/")):
            raise CatalogueError(f"{label}.path must be a confined relative POSIX path")
        if relative in seen_paths:
            raise CatalogueError(f"{label}.path is duplicated")
        seen_paths.add(relative)
        candidate, current = root.joinpath(*pure.parts), root
        for part in pure.parts:
            current = current / part
            if current.is_symlink():
                raise CatalogueError(f"{label}.path contains a symlink")
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(root)
        except (OSError, ValueError) as error:
            raise CatalogueError(f"{label}.path is missing or escapes the workspace") from error
        if not resolved.is_file():
            raise CatalogueError(f"{label}.path is not a regular file")

        expected = _text(asset["sha256"], f"{label}.sha256")
        if not SHA_RE.fullmatch(expected):
            raise CatalogueError(f"{label}.sha256 is malformed")
        observed, size = _sha256(resolved)
        if observed != expected:
            blockers.append(f"{asset_id}: sha256 mismatch")
        if not isinstance(asset["media_type"], str) or asset["media_type"] not in MEDIA_TYPES:
            raise CatalogueError(f"{label}.media_type is invalid")

        source = asset["source"]
        _object(source, f"{label}.source", {"kind", "reference"})
        if not isinstance(source["kind"], str) or source["kind"] not in SOURCE_KINDS:
            raise CatalogueError(f"{label}.source.kind is invalid")
        _text(source["reference"], f"{label}.source.reference")

        rights = asset["rights"]
        _object(rights, f"{label}.rights", {"status", "commercial_use", "attribution_required"},
                {"license_reference", "owner_attestation", "attribution_text"})
        if not isinstance(rights["status"], str) or rights["status"] not in RIGHTS_STATUSES:
            raise CatalogueError(f"{label}.rights.status is invalid")
        if not isinstance(rights["commercial_use"], bool) or not isinstance(rights["attribution_required"], bool):
            raise CatalogueError(f"{label}.rights flags must be booleans")
        for field in ("license_reference", "owner_attestation", "attribution_text"):
            if field in rights:
                _text(rights[field], f"{label}.rights.{field}")
        if rights["status"] in {"unknown", "restricted"}:
            blockers.append(f"{asset_id}: rights status {rights['status']} blocks use")
        if rights["status"] == "verified" and not rights.get("license_reference"):
            blockers.append(f"{asset_id}: verified rights require license_reference")
        if rights["status"] == "user-owned" and not rights.get("owner_attestation"):
            blockers.append(f"{asset_id}: user-owned rights require owner_attestation")
        if intended_use == "commercial" and rights["commercial_use"] is not True:
            blockers.append(f"{asset_id}: commercial use is not authorized")
        if rights["attribution_required"] and not rights.get("attribution_text"):
            blockers.append(f"{asset_id}: required attribution text is missing")

        consent = asset["consent"]
        _object(consent, f"{label}.consent", {"required", "status"}, {"reference"})
        if not isinstance(consent["required"], bool) or not isinstance(consent["status"], str) or consent["status"] not in CONSENT_STATUSES:
            raise CatalogueError(f"{label}.consent fields are invalid")
        if "reference" in consent:
            _text(consent["reference"], f"{label}.consent.reference")
        if consent["required"] and consent["status"] != "granted":
            blockers.append(f"{asset_id}: required consent is not granted")
        if consent["required"] and not consent.get("reference"):
            blockers.append(f"{asset_id}: consent requires a reference")
        if consent["status"] == "denied":
            blockers.append(f"{asset_id}: consent is denied")

        if source["kind"] == "generated":
            provenance = asset.get("provenance")
            _object(provenance, f"{label}.provenance", {"provider", "model", "job_reference", "terms_reference"})
            for field in ("provider", "model", "job_reference", "terms_reference"):
                _text(provenance[field], f"{label}.provenance.{field}")

        verified.append({"asset_id": asset_id, "path": relative, "sha256": observed, "bytes": size})

    return {"schema_version": SCHEMA_VERSION, "production_id": production_id,
            "status": "passed" if not blockers else "blocked", "verified_assets": verified,
            "blockers": blockers, "network_accessed": False, "files_copied": False, "assets_executed": False}

def main():
    parser = argparse.ArgumentParser(description="Validate a local Video Studio asset catalogue.")
    sub = parser.add_subparsers(dest="command", required=True)
    command = sub.add_parser("validate", help="Validate rights, consent, path confinement, and file hashes.")
    command.add_argument("manifest", type=Path)
    command.add_argument("--workspace", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        workspace = args.workspace.resolve(strict=True)
        manifest_path = args.manifest.resolve(strict=True)
        manifest_path.relative_to(workspace)
        report = validate_catalogue(json.loads(manifest_path.read_text(encoding="utf-8")), workspace)
        print(json.dumps(report, indent=2))
        return 0 if report["status"] == "passed" else 2
    except (OSError, ValueError, json.JSONDecodeError, CatalogueError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}, indent=2), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
