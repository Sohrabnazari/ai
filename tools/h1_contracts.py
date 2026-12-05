#!/usr/bin/env python3
"""Validate the H1 control-plane, identity and audit contracts (contracts only; no runtime)."""
from __future__ import annotations
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_FIELDS = {"command", "shell", "cmd", "script", "exec"}
WRITE_METHODS = {"POST", "PATCH", "DELETE"}


class ContractError(ValueError):
    pass


def payload_hash(payload: dict) -> str:
    """sha256 of the payload as sorted-key compact JSON, prefixed `sha256:`."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def check_audit_event(event: dict) -> None:
    for key in ("payload", "payload_hash"):
        if key not in event:
            raise ContractError(f"audit event is missing {key}")
    if event["payload_hash"] != payload_hash(event["payload"]):
        raise ContractError("audit payload_hash does not match the payload")
    if re.search(r"(?i)(password|secret|token|api[_-]?key)\s*[:=]\s*\S{6,}", json.dumps(event["payload"])):
        raise ContractError("audit payload looks like it contains a secret")


def doc_endpoints(doc_text: str) -> set[tuple[str, str]]:
    found = set()
    for block in re.findall(r"```http\n(.*?)```", doc_text, re.S):
        for line in block.strip().splitlines():
            m = re.match(r"(GET|POST|PATCH|DELETE)\s+(\S+)", line)
            if m and not m.group(2).startswith("/api/"):
                found.add((m.group(1), m.group(2)))
    return found


def check_catalog(catalog: dict, doc_text: str | None = None) -> list[str]:
    errors: list[str] = []
    ops = catalog.get("operations", [])
    ids = [o["operation_id"] for o in ops]
    if len(ids) != len(set(ids)):
        errors.append("operation ids are not unique")
    pairs = [(o["method"], o["path"]) for o in ops]
    if len(pairs) != len(set(pairs)):
        errors.append("a method and path appears twice")
    for o in ops:
        name = f"{o['method']} {o['path']}"
        declared = set(re.findall(r"\{(\w+)\}", o["path"]))
        if declared != set(o["path_params"]):
            errors.append(f"{name}: path_params do not match the path")
        is_write = o["method"] in WRITE_METHODS
        if o["write"] != is_write:
            errors.append(f"{name}: write flag disagrees with the method")
        if is_write and not o["audited"]:
            errors.append(f"{name}: a write must be audited")
        if not is_write and o["idempotency"] != "none":
            errors.append(f"{name}: a read must not declare idempotency")
        if is_write and o["idempotency"] == "none":
            errors.append(f"{name}: a write must declare natural or key_required idempotency")
        if o["method"] == "POST" and o["idempotency"] == "natural" and o["path"] != "/policies/resolve":
            errors.append(f"{name}: only /policies/resolve is a pure POST; other POSTs need an idempotency key")
        bad = FORBIDDEN_FIELDS & {f.lower() for f in o["request_fields"]}
        if bad:
            errors.append(f"{name}: request accepts a shell-like field {sorted(bad)}")
        if re.search(r"/(cancel|resume)$", o["path"]) and not o.get("managed_only"):
            errors.append(f"{name}: cancel and resume must be managed_only")
        if o["permission"] in {"policy.modify", "approval.decide"} and not o["human_only"]:
            errors.append(f"{name}: {o['permission']} must be human_only")
        if o["auth"] == "integration_signature" and o["path"] != "/integrations/events":
            errors.append(f"{name}: only the event ingest endpoint may use signature auth")
    if doc_text is not None:
        documented, listed = doc_endpoints(doc_text), set(pairs)
        for m, p in sorted(documented - listed):
            errors.append(f"documented but missing from the catalog: {m} {p}")
        for m, p in sorted(listed - documented):
            errors.append(f"in the catalog but not documented: {m} {p}")
    return errors


def main() -> int:
    catalog = json.loads((ROOT / "registry/h1-control-plane-api.json").read_text())
    doc = (ROOT / catalog["source_doc"]).read_text()
    errors = check_catalog(catalog, doc)
    for e in errors:
        print("error:", e, file=sys.stderr)
    print(f"{len(catalog['operations'])} operations checked, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
