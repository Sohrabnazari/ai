#!/usr/bin/env python3
"""Validate the external AI coding toolchain catalog using the Python standard library."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {"ecc", "rtk", "caveman", "claude-mem", "ponytail"}
REPOSITORY = re.compile(r"^https://github\.com/[^/]+/[^/]+/?$")


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    raise SystemExit(1)


def main():
    schema_path = ROOT / "schemas/toolchain-integrations.schema.json"
    catalog_path = ROOT / "registry/toolchain-integrations.json"
    try:
        schema = json.loads(schema_path.read_text())
        catalog = json.loads(catalog_path.read_text())
    except Exception as error:
        fail(str(error))

    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema 2020-12")
    if catalog.get("schema_version") != "1.0.0":
        fail("unsupported catalog schema version")

    entries = catalog.get("integrations")
    if not isinstance(entries, list):
        fail("integrations must be an array")

    ids = set()
    for item in entries:
        required = {
            "id", "name", "repository", "version_observed", "license", "category",
            "owns", "integrates_with", "overlap_risks", "adoption", "install_scope",
            "install_command", "runtime_verified"
        }
        if set(item) != required:
            fail("integration entry has missing or unexpected fields")
        if item["id"] in ids:
            fail("duplicate integration id: " + item["id"])
        ids.add(item["id"])
        if not REPOSITORY.fullmatch(item["repository"]):
            fail(item["id"] + ": repository must be a canonical GitHub URL")
        if not item["owns"] or not item["integrates_with"]:
            fail(item["id"] + ": owns and integrates_with must not be empty")
        if item["runtime_verified"] is not False:
            fail(item["id"] + ": runtime verification cannot be claimed by a docs-only catalog")

    if ids != EXPECTED:
        fail("expected exactly the five reviewed integrations; got " + ", ".join(sorted(ids)))
    print("Validated toolchain integrations: " + ", ".join(sorted(ids)))


if __name__ == "__main__":
    main()
