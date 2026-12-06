#!/usr/bin/env python3
"""Offline contract for V17: unified opportunity inbox and weekly intelligence report.

Merges items from V8, V14 and N3 style sources into one list. Ids are normalised
(NFKC, case-folded, separator runs collapsed); ids containing non-ascii characters
are refused as possible lookalikes rather than guessed at. Items with the same
normalised id and the same normalised title and url are merged and keep every
provenance entry. Items that collide on id with different content, or on url with
different ids, are NOT merged: they are listed as ambiguities and left out of the
inbox and report until a human resolves them. Every inbox item shows provenance.

The weekly report contains only metrics recomputed from raw records
(tools/visibility_metrics.py), the sources that were read, inbox items and the
ambiguities. It has no free-text narrative. verify_weekly_report rebuilds the report
and refuses any stored copy that differs. Nothing is fetched, sent or published.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.content_proposal import require_now, strict_ts  # noqa: E402
from tools.personal_visibility_v4_v11_v14 import CLOCK_SKEW, SAFETY, _common, _http_url, _keys, _nonempty, _obj  # noqa: E402
from tools.visibility_metrics import MetricsError, compute_metrics  # noqa: E402

SOURCE_KINDS = ("v8", "v14", "n3")
DOC_KEYS = {"freshness_window_days", "sources"}
SOURCE_KEYS = {"source_id", "kind", "retrieved_at", "items"}
ITEM_KEYS = {"item_id", "title", "source_url", "source_retrieved_at"}
RAW_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._ -]{0,62}")
SOURCE_ID_RE = re.compile(r"[a-z0-9][a-z0-9._-]{0,62}")


class InboxError(ValueError):
    pass


def normalise_id(raw: Any) -> str | None:
    """Canonical form of an item id, or None when it is not plain ascii id text."""
    if not isinstance(raw, str):
        return None
    text = unicodedata.normalize("NFKC", raw).strip()
    if not text.isascii() or RAW_ID_RE.fullmatch(text) is None:
        return None
    return re.sub(r"[._\s-]+", "-", text.casefold()).strip("-") or None


def _norm_title(title: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", title)).strip().casefold()


def _norm_url(url: str) -> str:
    parts = urlparse(url.strip())
    return f"{parts.scheme.lower()}://{parts.netloc.lower()}{parts.path.rstrip('/')}" + (f"?{parts.query}" if parts.query else "")


def validate_inbox(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, DOC_KEYS, errors)
    if doc is None:
        return errors
    window = doc.get("freshness_window_days")
    if not isinstance(window, int) or isinstance(window, bool) or window <= 0:
        errors.append("freshness_window_days must be a positive integer")
    sources = doc.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty list")
        return errors
    seen: set[str] = set()
    for i, raw in enumerate(sources):
        path = f"sources[{i}]"
        src = _obj(raw, path, errors)
        if src is None:
            continue
        _keys(src, SOURCE_KEYS, path, errors)
        sid = src.get("source_id")
        if not isinstance(sid, str) or SOURCE_ID_RE.fullmatch(sid) is None:
            errors.append(f"{path}.source_id must be a canonical lowercase ascii id")
        elif sid in seen:
            errors.append(f"{path}.source_id duplicate: {sid}")
        else:
            seen.add(sid)
        if src.get("kind") not in SOURCE_KINDS:
            errors.append(f"{path}.kind must be one of {SOURCE_KINDS}")
        if strict_ts(src.get("retrieved_at")) is None:
            errors.append(f"{path}.retrieved_at must be a strict timezone-aware timestamp")
        items = src.get("items")
        if not isinstance(items, list):
            errors.append(f"{path}.items must be a list")
            continue
        for j, rawi in enumerate(items):
            ipath = f"{path}.items[{j}]"
            item = _obj(rawi, ipath, errors)
            if item is None:
                continue
            _keys(item, ITEM_KEYS, ipath, errors)
            if normalise_id(item.get("item_id")) is None:
                errors.append(f"{ipath}.item_id must be plain ascii id text (lookalike or malformed ids are refused)")
            if not _nonempty(item.get("title")):
                errors.append(f"{ipath}.title required")
            if not _http_url(item.get("source_url")):
                errors.append(f"{ipath}.source_url must be an http(s) URL")
            if strict_ts(item.get("source_retrieved_at")) is None:
                errors.append(f"{ipath}.source_retrieved_at must be a strict timezone-aware timestamp")
    return errors


def build_inbox(doc: Any, now: datetime) -> dict[str, Any]:
    require_now(now, InboxError)
    errors = validate_inbox(doc)
    if errors:
        raise InboxError("; ".join(errors))
    window = timedelta(days=doc["freshness_window_days"])
    entries, excluded = [], []
    for src in doc["sources"]:
        for item in src["items"]:
            nid = normalise_id(item["item_id"])
            age = now - strict_ts(item["source_retrieved_at"])
            prov = {"source_id": src["source_id"], "source_kind": src["kind"], "original_id": item["item_id"],
                    "source_url": item["source_url"], "source_retrieved_at": item["source_retrieved_at"]}
            if age < -CLOCK_SKEW:
                excluded.append({"normalised_id": nid, "provenance": prov, "reason": "source_retrieved_at is in the future"})
            elif age > window:
                excluded.append({"normalised_id": nid, "provenance": prov, "reason": "stale: older than freshness window"})
            else:
                entries.append({"nid": nid, "title": item["title"], "ntitle": _norm_title(item["title"]),
                                "nurl": _norm_url(item["source_url"]), "prov": prov})
    # Cluster entries that share a normalised id or a normalised url.
    parent = list(range(len(entries)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for key in ("nid", "nurl"):
        first: dict[str, int] = {}
        for idx, e in enumerate(entries):
            if e[key] in first:
                parent[find(idx)] = find(first[e[key]])
            else:
                first[e[key]] = idx
    clusters: dict[int, list[dict[str, Any]]] = {}
    for idx, e in enumerate(entries):
        clusters.setdefault(find(idx), []).append(e)
    items, ambiguities = [], []
    for members in clusters.values():
        ids = sorted({m["nid"] for m in members})
        consistent = len(ids) == 1 and len({m["ntitle"] for m in members}) == 1 and len({m["nurl"] for m in members}) == 1
        provenance = sorted((m["prov"] for m in members), key=lambda p: (p["source_id"], p["original_id"]))
        if consistent:
            items.append({"item_id": ids[0], "title": members[0]["title"], "source_url": members[0]["prov"]["source_url"],
                          "duplicate_count": len(members), "provenance": provenance})
        else:
            why = ("same id with different title or url" if len(ids) == 1
                   else "same url under different ids" if len({m["nurl"] for m in members}) == 1
                   else "ids and urls overlap inconsistently")
            ambiguities.append({"normalised_ids": ids, "reason": why, "needs_human_resolution": True,
                                "provenance": provenance})
    items.sort(key=lambda i: i["item_id"])
    ambiguities.sort(key=lambda a: a["normalised_ids"])
    excluded.sort(key=lambda e: (e["normalised_id"], e["provenance"]["source_id"]))
    sources = [{"source_id": s["source_id"], "kind": s["kind"], "retrieved_at": s["retrieved_at"], "item_count": len(s["items"])}
               for s in doc["sources"]]
    return {"evaluated_at": now.isoformat(), "freshness_window_days": doc["freshness_window_days"], "sources": sources,
            "items": items, "ambiguities": ambiguities, "excluded": excluded, "safety": dict(SAFETY)}


def build_weekly_report(inbox_doc: Any, records_doc: Any, week_start: str, now: datetime,
                        scope: dict[str, Any] | None = None) -> dict[str, Any]:
    """Weekly report from the recomputed inbox and recomputed metrics only."""
    require_now(now, InboxError)
    try:
        week = datetime.fromisoformat(week_start).date() if isinstance(week_start, str) and len(week_start) == 10 else None
    except ValueError:
        week = None
    if week is None or week.weekday() != 0:
        raise InboxError("week_start must be an ISO Monday date")
    inbox = build_inbox(inbox_doc, now)
    try:
        metrics = compute_metrics(records_doc, now, scope)
    except MetricsError as exc:
        raise InboxError(f"metrics could not be recomputed: {exc}") from exc
    for item in inbox["items"]:
        if not item["provenance"]:
            raise InboxError(f"item {item['item_id']} has no provenance")
    return {"schema_version": "1.0", "week_start": week_start, "generated_at": now.isoformat(),
            "sources": inbox["sources"], "items": inbox["items"], "ambiguities": inbox["ambiguities"],
            "excluded": inbox["excluded"], "metrics": metrics, "safety": dict(SAFETY)}


def verify_weekly_report(report: Any, inbox_doc: Any, records_doc: Any) -> None:
    if not isinstance(report, dict):
        raise InboxError("report must be an object")
    stamp = strict_ts(report.get("generated_at"))
    if stamp is None:
        raise InboxError("report generated_at must be a strict timestamp")
    stored_scope = (report.get("metrics") or {}).get("scope") if isinstance(report.get("metrics"), dict) else None
    expected = build_weekly_report(inbox_doc, records_doc, report.get("week_start"), stamp, stored_scope)
    if report != expected:
        sections = [k for k in expected if report.get(k) != expected[k]] + [k for k in report if k not in expected]
        raise InboxError(f"stored report disagrees with recomputation: {sorted(set(sections))}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inbox")
    parser.add_argument("records")
    parser.add_argument("--week-start", required=True)
    parser.add_argument("--now", required=True)
    args = parser.parse_args(argv)
    now = strict_ts(args.now)
    if now is None:
        parser.error("--now must be a strict timezone-aware ISO timestamp")
    try:
        inbox = json.loads(Path(args.inbox).read_text(encoding="utf-8"))
        records = json.loads(Path(args.records).read_text(encoding="utf-8"))
        print(json.dumps(build_weekly_report(inbox, records, args.week_start, now), indent=2, sort_keys=True))
    except InboxError as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
