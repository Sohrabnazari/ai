#!/usr/bin/env python3
"""X3 renderer adapter and X4 voice adapter interfaces with deterministic fakes.

Offline only. No HyperFrames, FFmpeg, VoiceStudio or model is run. Fake outputs are synthetic bytes that carry no
media quality claim. Everything the repository docs do not state is marked ASSUMPTION or 'not collected'.
Source of requirements: packs/media-production/integration-contract.md and roadmap.md (X3, X4).
"""
from __future__ import annotations

import hashlib
import json

LIVE_EVIDENCE_MARKER = "live evidence not collected"
FRAME_RECORD_BYTES = 32  # fake output: one sha256 digest per frame (ASSUMPTION: synthetic container, not a real codec)
MIN_SECONDS, MAX_SECONDS = 10, 15  # roadmap X3: 10-15s local render


class MediaAdapterError(ValueError):
    pass


class ConsentError(MediaAdapterError):
    pass


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- X3 renderer

class RendererAdapter:
    adapter_id = "abstract"

    def preflight(self) -> dict:
        raise NotImplementedError

    def render(self, composition: dict) -> tuple[bytes, dict]:
        raise NotImplementedError


def validate_composition(c: dict) -> None:
    for key in ("composition_id", "width", "height", "fps", "duration_seconds", "pinned_versions"):
        if key not in c:
            raise MediaAdapterError(f"composition missing {key}")
    if not (MIN_SECONDS <= c["duration_seconds"] <= MAX_SECONDS):
        raise MediaAdapterError("smoke composition must be 10 to 15 seconds")
    if c["fps"] not in (24, 25, 30, 60) or c["width"] <= 0 or c["height"] <= 0:
        raise MediaAdapterError("unsupported dimensions or fps")
    pv = c["pinned_versions"]
    for tool in ("hyperframes", "ffmpeg"):
        if not pv.get(tool):
            raise MediaAdapterError(f"pin a {tool} version (the integration contract requires pinning)")


class FakeRenderer(RendererAdapter):
    """Deterministic stand-in: output depends only on the composition."""
    adapter_id = "fake-hyperframes"

    def preflight(self) -> dict:
        return {"adapter_id": self.adapter_id, "kind": "fake", "hyperframes_present": None, "ffmpeg_present": None,
                "live_evidence": LIVE_EVIDENCE_MARKER}

    def render(self, composition: dict) -> tuple[bytes, dict]:
        validate_composition(composition)
        comp_hash = sha256_bytes(canonical(composition))
        frames = composition["fps"] * composition["duration_seconds"]
        out = b"".join(hashlib.sha256(f"{comp_hash}:{i}".encode()).digest() for i in range(frames))
        evidence = {
            "schema_version": "1.0.0",
            "adapter_id": self.adapter_id,
            "adapter_kind": "fake",
            "composition_id": composition["composition_id"],
            "composition_sha256": comp_hash,
            "pinned_versions": composition["pinned_versions"],
            "claims": {"width": composition["width"], "height": composition["height"], "fps": composition["fps"],
                       "duration_seconds": composition["duration_seconds"], "frame_count": frames},
            "output_sha256": sha256_bytes(out),
            "output_bytes": len(out),
            "persian_rtl_captions": "unverified",
            "live_evidence": LIVE_EVIDENCE_MARKER,
            "runtime_quality_claimed": False,
        }
        return out, evidence


def smoke_check(output: bytes, evidence: dict) -> list[str]:
    """Check the properties the evidence claims. Returns a list of failures (empty means pass)."""
    problems = []
    claims = evidence["claims"]
    if sha256_bytes(output) != evidence["output_sha256"]:
        problems.append("output hash mismatch")
    if len(output) != evidence["output_bytes"]:
        problems.append("output size mismatch")
    if len(output) % FRAME_RECORD_BYTES or len(output) // FRAME_RECORD_BYTES != claims["frame_count"]:
        problems.append("frame count mismatch")
    if claims["frame_count"] != claims["fps"] * claims["duration_seconds"]:
        problems.append("duration inconsistent with fps and frame count")
    if not (MIN_SECONDS <= claims["duration_seconds"] <= MAX_SECONDS):
        problems.append("duration outside 10-15s")
    if evidence.get("runtime_quality_claimed") is not False:
        problems.append("runtime quality must not be claimed")
    if evidence.get("adapter_kind") == "fake" and evidence.get("live_evidence") != LIVE_EVIDENCE_MARKER:
        problems.append("fake evidence must carry the live-evidence marker")
    return problems


# ---------------------------------------------------------------- X4 voice

SCOPES = ("tts_synthesis", "transcription", "dubbing", "voice_cloning")

# Cited from packs/media-production/provider-assessment.md. Anything else is an assumption.
LICENSE_INVENTORY = {
    "application": {"name": "VoiceStudio", "license": "AGPL-3.0", "source": "provider-assessment.md"},
    "models": [{"name": "default OmniVoice weights", "license": "CC-BY-NC (per upstream README as cited in provider-assessment.md)",
                "status": "recheck per model before use"}],
    "note": "Model and weight licenses are recorded separately from the application license.",
}


def validate_consent(consent: dict | None, voice: str, scope: str, now: str) -> None:
    if not consent:
        raise ConsentError("no consent record; refusing to run")
    for key in ("consent_id", "voice_name", "scopes", "granted_by", "granted_at", "owner_confirmed"):
        if key not in consent:
            raise ConsentError(f"consent record missing {key}")
    if consent["owner_confirmed"] is not True:
        raise ConsentError("voice owner has not confirmed consent")
    if consent["voice_name"] != voice:
        raise ConsentError("consent names a different voice")
    if scope not in consent["scopes"]:
        raise ConsentError(f"consent scope does not include {scope}")
    if consent.get("revoked_at"):
        raise ConsentError("consent revoked")
    if consent.get("expires_at") and consent["expires_at"] <= now:
        raise ConsentError("consent expired")


class VoiceAdapter:
    adapter_id = "abstract"

    def run(self, request: dict, consent: dict | None, now: str) -> tuple[bytes, dict]:
        raise NotImplementedError


class FakeVoice(VoiceAdapter):
    adapter_id = "fake-voicestudio"

    def run(self, request: dict, consent: dict | None, now: str) -> tuple[bytes, dict]:
        scope, voice, lang = request["scope"], request["voice_name"], request["language"]
        if scope not in SCOPES:
            raise MediaAdapterError(f"unknown scope {scope}")
        validate_consent(consent, voice, scope, now)
        out = hashlib.sha256(canonical(request)).digest() * 4
        return out, {
            "schema_version": "1.0.0", "adapter_id": self.adapter_id, "adapter_kind": "fake",
            "request_sha256": sha256_bytes(canonical(request)), "output_sha256": sha256_bytes(out),
            "voice_name": voice, "scope": scope, "language": lang, "consent_id": consent["consent_id"],
            "license_inventory": LICENSE_INVENTORY, "live_evidence": LIVE_EVIDENCE_MARKER,
            "runtime_quality_claimed": False,
        }


def record_language_evaluation(language: str, rubric: dict, scores: dict | None, evaluator: dict | None) -> dict:
    """Record rubric and result. Fixture evaluators can never produce a verified status."""
    for key in ("rubric_id", "criteria", "scale_min", "scale_max", "pass_mean"):
        if key not in rubric:
            raise MediaAdapterError(f"rubric missing {key}")
    record = {"schema_version": "1.0.0", "language": language, "rubric": rubric, "scores": None, "mean": None,
              "evaluator": evaluator, "runtime_quality_claimed": False}
    if scores is None or evaluator is None:
        record.update(status="not_collected", live_evidence=LIVE_EVIDENCE_MARKER)
        return record
    if sorted(scores) != sorted(rubric["criteria"]):
        raise MediaAdapterError("scores must cover exactly the rubric criteria")
    if any(not (rubric["scale_min"] <= v <= rubric["scale_max"]) for v in scores.values()):
        raise MediaAdapterError("score outside rubric scale")
    mean = round(sum(scores.values()) / len(scores), 3)
    record.update(scores=dict(sorted(scores.items())), mean=mean)
    if evaluator.get("kind") == "fixture":
        record.update(status="fixture_only", live_evidence=LIVE_EVIDENCE_MARKER)
    elif evaluator.get("kind") == "human_listener" and evaluator.get("native_speaker") is True:
        record.update(status="pass" if mean >= rubric["pass_mean"] else "fail", live_evidence="human listening recorded")
    else:
        raise MediaAdapterError("evaluator must be a native-speaker human listener or a labelled fixture")
    return record
