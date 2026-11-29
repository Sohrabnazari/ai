#!/usr/bin/env python3
"""Local encrypted outbox reference tool. It never performs network I/O."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import secrets
import sqlite3
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

AGE_HEADER = b"age-encryption.org/v1\n"
STATES = ("pending", "leased", "retry_wait", "acknowledged", "blocked", "dead_letter")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def connect(database: str | Path) -> sqlite3.Connection:
    path = Path(database).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    db = sqlite3.connect(path, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA synchronous = FULL")
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA busy_timeout = 10000")
    os.chmod(path, 0o600)
    return db


def initialize(database: str | Path) -> None:
    with connect(database) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS outbox_events (
                event_id TEXT PRIMARY KEY,
                schema_version TEXT NOT NULL DEFAULT '1.0.0',
                idempotency_key TEXT NOT NULL UNIQUE,
                event_type TEXT NOT NULL,
                source_id TEXT NOT NULL,
                source_type TEXT NOT NULL,
                scope TEXT NOT NULL CHECK(scope IN ('private','project','global')),
                classification TEXT NOT NULL CHECK(classification IN ('private','restricted','public')),
                project_id TEXT,
                canonical_ref TEXT NOT NULL,
                ciphertext BLOB NOT NULL,
                ciphertext_sha256 TEXT NOT NULL,
                encryption_profile TEXT NOT NULL CHECK(encryption_profile = 'age-v1'),
                key_ref TEXT NOT NULL,
                captured_at TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending','leased','retry_wait','acknowledged','blocked','dead_letter')),
                attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts >= 0),
                next_attempt_at TEXT,
                lease_owner TEXT,
                lease_token TEXT,
                lease_expires_at TEXT,
                receipt_id TEXT,
                last_error_code TEXT,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_outbox_due ON outbox_events(state,next_attempt_at,created_at)")


def enqueue(database: str | Path, *, event_type: str, source_id: str, source_type: str,
            scope: str, classification: str, canonical_ref: str, payload_path: str | Path,
            idempotency_key: str, key_ref: str, project_id: str | None = None,
            now: datetime | None = None) -> dict[str, Any]:
    if event_type not in ("source.captured", "session.captured", "knowledge.draft.saved", "source.updated"):
        raise ValueError("unsupported event_type")
    if scope not in ("private", "project", "global") or classification not in ("private", "restricted", "public"):
        raise ValueError("invalid scope or classification")
    if scope == "project" and not project_id:
        raise ValueError("project scope requires project_id")
    if not idempotency_key or len(idempotency_key) < 8:
        raise ValueError("idempotency_key must contain at least 8 characters")
    if not key_ref or not canonical_ref or not source_id:
        raise ValueError("key_ref, canonical_ref, and source_id are required")
    if source_type not in ("markdown_note", "json_record", "conversation", "repository", "document", "media", "other"):
        raise ValueError("unsupported source_type")
    if canonical_ref.startswith(("/", chr(92))) or chr(92) in canonical_ref or ".." in canonical_ref.split("/"):
        raise ValueError("canonical_ref must be a stable non-absolute reference without traversal")
    ciphertext = Path(payload_path).read_bytes()
    if not ciphertext.startswith(AGE_HEADER):
        raise ValueError("payload must be an age-v1 encrypted file; plaintext is never accepted")
    digest = hashlib.sha256(ciphertext).hexdigest()
    timestamp = iso(now or utc_now())
    event_id = "obx_" + uuid.uuid4().hex[:24]

    with connect(database) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            existing = db.execute(
                "SELECT event_id,ciphertext_sha256,state FROM outbox_events WHERE idempotency_key=?",
                (idempotency_key,),
            ).fetchone()
            if existing:
                if existing["ciphertext_sha256"] != digest:
                    raise ValueError("idempotency key already exists with a different ciphertext digest")
                db.execute("COMMIT")
                return {"event_id": existing["event_id"], "state": existing["state"], "duplicate": True}
            db.execute("""
                INSERT INTO outbox_events (
                    event_id,idempotency_key,event_type,source_id,source_type,scope,classification,
                    project_id,canonical_ref,ciphertext,ciphertext_sha256,encryption_profile,key_ref,
                    captured_at,state,attempts,created_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,'pending',0,?)
            """, (
                event_id,idempotency_key,event_type,source_id,source_type,scope,classification,
                project_id,canonical_ref,sqlite3.Binary(ciphertext),digest,"age-v1",key_ref,timestamp,timestamp,
            ))
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
    return {"event_id": event_id, "state": "pending", "duplicate": False, "ciphertext_sha256": digest}


def claim(database: str | Path, *, worker: str, limit: int = 10, lease_seconds: int = 120,
          max_attempts: int = 5, now: datetime | None = None) -> list[dict[str, Any]]:
    if limit < 1 or lease_seconds < 1 or max_attempts < 1 or not worker:
        raise ValueError("worker, limit, lease_seconds, and max_attempts must be valid")
    current = now or utc_now()
    current_iso = iso(current)
    lease_until = iso(current + timedelta(seconds=lease_seconds))
    claimed: list[dict[str, Any]] = []
    with connect(database) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            db.execute("""
                UPDATE outbox_events SET state='retry_wait',lease_owner=NULL,lease_token=NULL,
                    lease_expires_at=NULL,next_attempt_at=?
                WHERE state='leased' AND lease_expires_at<=?
            """, (current_iso,current_iso))
            db.execute("""
                UPDATE outbox_events SET state='dead_letter',last_error_code='MAX_ATTEMPTS'
                WHERE state IN ('pending','retry_wait') AND attempts>=?
            """, (max_attempts,))
            rows = db.execute("""
                SELECT * FROM outbox_events
                WHERE state IN ('pending','retry_wait')
                  AND (next_attempt_at IS NULL OR next_attempt_at<=?)
                  AND attempts<?
                ORDER BY created_at,event_id LIMIT ?
            """, (current_iso,max_attempts,limit)).fetchall()
            for row in rows:
                token = secrets.token_urlsafe(32)
                db.execute("""
                    UPDATE outbox_events SET state='leased',attempts=attempts+1,
                        lease_owner=?,lease_token=?,lease_expires_at=?
                    WHERE event_id=? AND state IN ('pending','retry_wait')
                """, (worker,token,lease_until,row["event_id"]))
                claimed.append({
                    "schema_version":"1.0.0","event_id":row["event_id"],"idempotency_key":row["idempotency_key"],
                    "event_type":row["event_type"],"source_id":row["source_id"],
                    "scope":row["scope"],"classification":row["classification"],
                    "canonical_ref":row["canonical_ref"],"ciphertext_sha256":row["ciphertext_sha256"],
                    "ciphertext_base64":base64.b64encode(row["ciphertext"]).decode("ascii"),
                    "key_ref":row["key_ref"],"lease_token":token,
                    "lease_expires_at":lease_until,"attempt":row["attempts"]+1,
                })
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
    return claimed


def acknowledge(database: str | Path, event_id: str, lease_token: str, receipt_id: str) -> dict[str, Any]:
    if not receipt_id:
        raise ValueError("receipt_id is required")
    with connect(database) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            row = db.execute("SELECT state,lease_token,receipt_id FROM outbox_events WHERE event_id=?", (event_id,)).fetchone()
            if not row:
                raise ValueError("event not found")
            if row["state"] == "acknowledged" and row["receipt_id"] == receipt_id:
                db.execute("COMMIT")
                return {"event_id":event_id,"state":"acknowledged","duplicate":True}
            if row["state"] != "leased" or not secrets.compare_digest(row["lease_token"] or "",lease_token):
                raise ValueError("event is not leased by this token")
            db.execute("""
                UPDATE outbox_events SET state='acknowledged',receipt_id=?,lease_owner=NULL,
                    lease_token=NULL,lease_expires_at=NULL,next_attempt_at=NULL WHERE event_id=?
            """, (receipt_id,event_id))
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
    return {"event_id":event_id,"state":"acknowledged","duplicate":False}


def retry(database: str | Path, event_id: str, lease_token: str, *, error_code: str,
          retry_after_seconds: int = 30, max_attempts: int = 5,
          now: datetime | None = None) -> dict[str, Any]:
    if not error_code or retry_after_seconds < 0 or max_attempts < 1:
        raise ValueError("invalid retry parameters")
    current = now or utc_now()
    with connect(database) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            row = db.execute("SELECT state,lease_token,attempts FROM outbox_events WHERE event_id=?", (event_id,)).fetchone()
            if not row:
                raise ValueError("event not found")
            if row["state"] != "leased" or not secrets.compare_digest(row["lease_token"] or "",lease_token):
                raise ValueError("event is not leased by this token")
            terminal = row["attempts"] >= max_attempts
            state = "dead_letter" if terminal else "retry_wait"
            next_at = None if terminal else iso(current + timedelta(seconds=retry_after_seconds))
            db.execute("""
                UPDATE outbox_events SET state=?,last_error_code=?,next_attempt_at=?,
                    lease_owner=NULL,lease_token=NULL,lease_expires_at=NULL WHERE event_id=?
            """, (state,error_code,next_at,event_id))
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
    return {"event_id":event_id,"state":state,"next_attempt_at":next_at}


def list_events(database: str | Path, state: str | None = None) -> list[dict[str, Any]]:
    if state and state not in STATES:
        raise ValueError("invalid state")
    columns = """schema_version,event_id,idempotency_key,event_type,source_id,scope,classification,
                 ciphertext_sha256,state,attempts,next_attempt_at,receipt_id,last_error_code"""
    with connect(database) as db:
        rows = db.execute(
            f"SELECT {columns} FROM outbox_events" + (" WHERE state=?" if state else "") + " ORDER BY created_at,event_id",
            (state,) if state else (),
        ).fetchall()
    return [dict(row) for row in rows]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    init = sub.add_parser("init")
    init.add_argument("--db",required=True)
    add = sub.add_parser("enqueue")
    add.add_argument("--db",required=True)
    add.add_argument("--payload",required=True,help="age-v1 ciphertext file; plaintext is rejected")
    add.add_argument("--event-type",required=True)
    add.add_argument("--source-id",required=True)
    add.add_argument("--source-type",default="markdown_note")
    add.add_argument("--scope",choices=("private","project","global"),default="private")
    add.add_argument("--classification",choices=("private","restricted","public"),default="private")
    add.add_argument("--project-id")
    add.add_argument("--canonical-ref",required=True)
    add.add_argument("--idempotency-key",required=True)
    add.add_argument("--key-ref",required=True,help="non-secret local key identifier, never a key or passphrase")
    take = sub.add_parser("claim")
    take.add_argument("--db",required=True)
    take.add_argument("--worker",required=True)
    take.add_argument("--limit",type=int,default=10)
    take.add_argument("--lease-seconds",type=int,default=120)
    take.add_argument("--max-attempts",type=int,default=5)
    ack = sub.add_parser("ack")
    ack.add_argument("--db",required=True)
    ack.add_argument("--event-id",required=True)
    ack.add_argument("--lease-token",required=True)
    ack.add_argument("--receipt-id",required=True)
    again = sub.add_parser("retry")
    again.add_argument("--db",required=True)
    again.add_argument("--event-id",required=True)
    again.add_argument("--lease-token",required=True)
    again.add_argument("--error-code",required=True)
    again.add_argument("--retry-after-seconds",type=int,default=30)
    again.add_argument("--max-attempts",type=int,default=5)
    ls = sub.add_parser("list")
    ls.add_argument("--db",required=True)
    ls.add_argument("--state",choices=STATES)
    return parser


def main(argv: list[str] | None = None) -> int:
    os.umask(0o077)
    args = build_parser().parse_args(argv)
    try:
        if args.command == "init":
            initialize(args.db)
            result: Any = {"database":str(Path(args.db).expanduser()),"initialized":True}
        elif args.command == "enqueue":
            result = enqueue(
                args.db,event_type=args.event_type,source_id=args.source_id,source_type=args.source_type,
                scope=args.scope,classification=args.classification,project_id=args.project_id,
                canonical_ref=args.canonical_ref,payload_path=args.payload,
                idempotency_key=args.idempotency_key,key_ref=args.key_ref,
            )
        elif args.command == "claim":
            result = claim(args.db,worker=args.worker,limit=args.limit,lease_seconds=args.lease_seconds,max_attempts=args.max_attempts)
        elif args.command == "ack":
            result = acknowledge(args.db,args.event_id,args.lease_token,args.receipt_id)
        elif args.command == "retry":
            result = retry(args.db,args.event_id,args.lease_token,error_code=args.error_code,retry_after_seconds=args.retry_after_seconds,max_attempts=args.max_attempts)
        else:
            result = list_events(args.db,args.state)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (OSError,sqlite3.Error,ValueError) as error:
        print(f"offline-outbox: {error}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
