#!/usr/bin/env python3
"""Offline evidence reports for M4 (quota sources), P6 (Claude Code sessions), D2 (Dify prototypes).

Adapter interfaces and validators only. Nothing here logs in, reads credentials, starts Claude Code,
or contacts a provider or Dify server. Recorded adapters replay fixtures that always carry
"live evidence: not collected". A report that claims live evidence must reference a captured artifact
(reference, sha256, time), must not be synthetic, and may then carry results; otherwise every result
must stay not_run, quota values must be null, and import status must be not_run.
"""
from __future__ import annotations

import argparse
import json
import re
from abc import ABC, abstractmethod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = "live evidence: not collected"
KINDS = ("m4_quota_source", "p6_session_evidence", "d2_dify_prototype")
SHA = re.compile(r"^[a-f0-9]{64}$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
SECRET_KEYS = re.compile(r"(password|passwd|secret|token|apikey|privatekey|bearer|credential|cookie|email|authorization)")
SECRET_VALUES = re.compile(r"^(bearer\s+\S+|sk-[A-Za-z0-9_-]{8,}|[A-Za-z0-9+_=-]{32,}|[A-Fa-f0-9]{32,})$", re.I)
VALUE_EXEMPT_KEYS = ("capture_sha256", "dsl_sha256", "dsl_path")
QUOTA_FIELDS = ("remaining", "used", "limit", "percent_remaining", "reset_at", "reset")
PLACEHOLDER_DIFY_VERSION = "1.0.0"
D2_DSL_PREFIX = "packs/dify-workflows/workflows/"
QUOTA_SOURCES = ("official_api", "official_cli_status", "official_portal_attestation", "plan_label_only", "local_usage_log")
QUOTA_TRUSTED = ("official_api", "official_cli_status")
P6_CAPABILITIES = ("sessions", "subagents", "worktrees", "cancellation", "structured_output", "hooks", "mcp")


class EvidenceError(ValueError):
    pass


class LiveEvidenceUnavailable(RuntimeError):
    """Raised by live adapters in this repository: no real account, session or server is available."""


def _scan_keys(value, path="$"):
    if isinstance(value, dict):
        for k, v in value.items():
            if SECRET_KEYS.search(re.sub(r"[-_\s]", "", str(k)).lower()):
                raise EvidenceError(f"forbidden key {k!r} at {path}")
            if isinstance(v, str) and k not in VALUE_EXEMPT_KEYS and SECRET_VALUES.match(v.strip()):
                raise EvidenceError(f"credential-shaped value at {path}.{k}")
            _scan_keys(v, f"{path}.{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            if isinstance(v, str) and SECRET_VALUES.match(v.strip()):
                raise EvidenceError(f"credential-shaped value at {path}[{i}]")
            _scan_keys(v, f"{path}[{i}]")


def _live(report: dict) -> bool:
    live = report.get("live_evidence")
    if not isinstance(live, dict) or live.get("status") not in ("not_collected", "collected"):
        raise EvidenceError("live_evidence.status must be not_collected or collected")
    if live["status"] == "collected":
        if not (isinstance(live.get("capture_ref"), str) and live["capture_ref"].strip()):
            raise EvidenceError("live evidence claimed without a captured-evidence reference")
        if not SHA.match(str(live.get("capture_sha256", ""))):
            raise EvidenceError("live evidence claimed without a capture sha256")
        if not live.get("captured_at"):
            raise EvidenceError("live evidence claimed without captured_at")
        if report.get("synthetic") is not False:
            raise EvidenceError("a synthetic report cannot claim live evidence")
        return True
    if live.get("capture_ref") or live.get("capture_sha256"):
        raise EvidenceError("not_collected report must not carry a capture reference")
    if report.get("marker") != MARKER:
        raise EvidenceError(f"missing marker {MARKER!r}")
    if report.get("synthetic") is not True:
        raise EvidenceError("report without live evidence must be marked synthetic")
    return False


def validate_report(report: dict, root: Path = ROOT) -> None:
    if not isinstance(report, dict):
        raise EvidenceError("report must be an object")
    try:
        _validate(report, root)
    except EvidenceError:
        raise
    except (KeyError, TypeError, AttributeError, ValueError, OSError) as e:
        raise EvidenceError(f"malformed report: {type(e).__name__}: {e}") from e


def _validate(report: dict, root: Path) -> None:
    if report.get("schema_version") != "1.0.0":
        raise EvidenceError("schema_version must be 1.0.0")
    kind = report.get("kind")
    if kind not in KINDS:
        raise EvidenceError(f"unknown kind: {kind}")
    for f in ("report_id", "generated_at"):
        if not report.get(f):
            raise EvidenceError(f"missing {f}")
    _scan_keys(report)
    live = _live(report)
    {"m4_quota_source": _m4, "p6_session_evidence": _p6, "d2_dify_prototype": _d2}[kind](report, live, root)


def _m4(report, live, root):
    sources = report.get("sources")
    if not isinstance(sources, list) or not sources:
        raise EvidenceError("no sources")
    for s in sources:
        if not isinstance(s, dict):
            raise EvidenceError("source must be an object")
        if s.get("source_kind") not in QUOTA_SOURCES:
            raise EvidenceError(f"unknown source_kind: {s.get('source_kind')}")
        quota = s.get("quota")
        if not isinstance(quota, dict):
            raise EvidenceError("quota must be an object")
        filled = [f for f in QUOTA_FIELDS if quota.get(f) is not None]
        if filled:
            if s["source_kind"] not in QUOTA_TRUSTED:
                raise EvidenceError(f"{s['source_kind']} cannot supply quota fields {filled} (a plan label is not quota)")
            if not live:
                raise EvidenceError(f"quota fields {filled} without live evidence")


def _p6(report, live, root):
    if not SEMVER.match(str(report.get("cli_version", ""))) and report.get("cli_version") != "unknown":
        raise EvidenceError("cli_version must be semver or 'unknown'")
    checks = report.get("session_checks")
    if not isinstance(checks, list) or not checks:
        raise EvidenceError("no session_checks")
    for c in checks:
        if not isinstance(c, dict):
            raise EvidenceError("session check must be an object")
        if c.get("capability") not in P6_CAPABILITIES:
            raise EvidenceError(f"unknown capability: {c.get('capability')}")
        if c.get("status") not in ("not_run", "passed", "failed"):
            raise EvidenceError("bad status")
        if c["status"] != "not_run" and not live:
            raise EvidenceError(f"{c['capability']}: result without live evidence")
        if c.get("session_ref") and not live:
            raise EvidenceError("session_ref without live evidence")


def _d2(report, live, root):
    if not SEMVER.match(str(report.get("dify_version", ""))):
        raise EvidenceError("dify_version must be an exact pinned semver, not a floating tag")
    if live and report["dify_version"] == PLACEHOLDER_DIFY_VERSION:
        raise EvidenceError("placeholder dify_version 1.0.0 is not a real pin; collected evidence needs the real version")
    wfs = report.get("workflows")
    if not isinstance(wfs, list) or not wfs:
        raise EvidenceError("no workflows")
    import hashlib
    for w in wfs:
        if not isinstance(w, dict) or not isinstance(w.get("dsl_path"), str) or not w.get("id"):
            raise EvidenceError("workflow entry needs id and dsl_path")
        if not (w["dsl_path"].startswith(D2_DSL_PREFIX) and w["dsl_path"].endswith(".dsl.json")):
            raise EvidenceError(f"dsl_path must be under {D2_DSL_PREFIX} and end in .dsl.json: {w['dsl_path']}")
        path = (root / w["dsl_path"]).resolve()
        if (root / D2_DSL_PREFIX).resolve() not in path.parents or not path.is_file():
            raise EvidenceError(f"dsl_path not found inside the workflows directory: {w['dsl_path']}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != w.get("dsl_sha256"):
            raise EvidenceError(f"dsl sha256 mismatch for {w['id']}")
        try:
            dsl = json.loads(path.read_text())
        except ValueError as e:
            raise EvidenceError(f"dsl file is not JSON: {w['dsl_path']}") from e
        if not isinstance(dsl, dict) or dsl.get("version") != report.get("dsl_version"):
            raise EvidenceError(f"dsl_version mismatch for {w['id']}")
        if w.get("import_status") != "not_run" and not live:
            raise EvidenceError(f"{w['id']}: import result without live evidence")


class QuotaSourceAdapter(ABC):
    """M4 interface: one adapter per official source. Returns a validated m4 report."""

    @abstractmethod
    def fetch(self) -> dict: ...


class RecordedQuotaAdapter(QuotaSourceAdapter):
    def __init__(self, recorded: dict, root: Path = ROOT):
        self._r, self._root = recorded, root

    def fetch(self) -> dict:
        validate_report(self._r, self._root)
        return self._r


class OfficialQuotaAdapter(QuotaSourceAdapter):
    def fetch(self) -> dict:
        raise LiveEvidenceUnavailable("official provider account/quota source not available offline")


class SessionEvidenceCollector(ABC):
    """P6 interface: collects evidence from a real Claude Code session."""

    @abstractmethod
    def collect(self) -> dict: ...


class LiveSessionCollector(SessionEvidenceCollector):
    def collect(self) -> dict:
        raise LiveEvidenceUnavailable("no real Claude Code session available offline")


class DifyPrototypeRunner(ABC):
    """D2 interface: imports a pinned DSL into a Dify server and runs it."""

    @abstractmethod
    def run(self, workflow_id: str) -> dict: ...


class LiveDifyRunner(DifyPrototypeRunner):
    def run(self, workflow_id: str) -> dict:
        raise LiveEvidenceUnavailable("no Dify server available offline")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Validate an offline evidence report")
    p.add_argument("report")
    a = p.parse_args(argv)
    try:
        validate_report(json.loads(Path(a.report).read_text()))
    except (EvidenceError, ValueError, OSError) as e:
        print(f"invalid: {e}")
        return 1
    print("valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
