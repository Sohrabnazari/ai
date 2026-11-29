#!/usr/bin/env python3
"""Offline outbox reference tests; no network or real account credentials are used."""

from __future__ import annotations

import ast
import importlib.util
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "examples" / "second-brain-offline-outbox.py"
SPEC = importlib.util.spec_from_file_location("offline_outbox", MODULE_PATH)
assert SPEC and SPEC.loader
offline = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(offline)


class OfflineOutboxTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.database = self.root / "private" / "outbox.sqlite3"
        self.payload = self.root / "event.age"
        self.payload.write_bytes(b"age-encryption.org/v1\n-> X25519 synthetic\nciphertext-only")
        offline.initialize(self.database)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def enqueue(self, *, key: str = "idem-key-0001", payload: Path | None = None) -> dict:
        return offline.enqueue(
            self.database,
            event_type="source.captured",
            source_id="src_synthetic-01",
            source_type="markdown_note",
            scope="private",
            classification="private",
            canonical_ref="vault://private/notes/example.md",
            payload_path=payload or self.payload,
            idempotency_key=key,
            key_ref="local:age/second-brain",
            now=datetime(2026, 11, 29, tzinfo=timezone.utc),
        )

    def test_enqueue_is_local_and_pending(self) -> None:
        result = self.enqueue()
        self.assertEqual(result["state"], "pending")
        self.assertFalse(result["duplicate"])
        self.assertEqual(offline.list_events(self.database)[0]["state"], "pending")

    def test_plaintext_payload_is_rejected(self) -> None:
        plain = self.root / "plain.txt"
        plain.write_text("never store plaintext", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "age-v1"):
            self.enqueue(payload=plain)

    def test_idempotent_replay_returns_existing_event(self) -> None:
        first = self.enqueue()
        second = self.enqueue()
        self.assertEqual(first["event_id"], second["event_id"])
        self.assertTrue(second["duplicate"])

    def test_idempotency_key_cannot_be_reused_for_different_payload(self) -> None:
        self.enqueue()
        other = self.root / "other.age"
        other.write_bytes(b"age-encryption.org/v1\nother-ciphertext")
        with self.assertRaisesRegex(ValueError, "different ciphertext digest"):
            self.enqueue(payload=other)

    def test_claim_acknowledges_and_ack_is_idempotent(self) -> None:
        event = self.enqueue()
        now = datetime(2026, 11, 29, tzinfo=timezone.utc)
        claimed = offline.claim(self.database, worker="sync-worker", now=now)
        self.assertEqual(len(claimed), 1)
        self.assertEqual(claimed[0]["event_id"], event["event_id"])
        ack = offline.acknowledge(self.database,event["event_id"],claimed[0]["lease_token"],"rcp_synthetic-01")
        self.assertEqual(ack["state"], "acknowledged")
        again = offline.acknowledge(self.database,event["event_id"],claimed[0]["lease_token"],"rcp_synthetic-01")
        self.assertTrue(again["duplicate"])

    def test_expired_lease_can_be_reclaimed(self) -> None:
        self.enqueue()
        start = datetime(2026,11,29,tzinfo=timezone.utc)
        first = offline.claim(self.database,worker="worker-a",lease_seconds=10,now=start)
        second = offline.claim(self.database,worker="worker-b",lease_seconds=10,now=start+timedelta(seconds=11))
        self.assertEqual(len(second),1)
        self.assertNotEqual(first[0]["lease_token"],second[0]["lease_token"])

    def test_retry_wait_respects_next_attempt_time(self) -> None:
        event=self.enqueue()
        now=datetime(2026,11,29,tzinfo=timezone.utc)
        claimed=offline.claim(self.database,worker="worker",now=now)
        result=offline.retry(self.database,event["event_id"],claimed[0]["lease_token"],error_code="NETWORK_UNAVAILABLE",retry_after_seconds=60,now=now)
        self.assertEqual(result["state"],"retry_wait")
        self.assertEqual(offline.claim(self.database,worker="worker-2",now=now),[])
        self.assertEqual(len(offline.claim(self.database,worker="worker-2",now=now+timedelta(seconds=61))),1)

    def test_max_attempts_moves_to_dead_letter(self) -> None:
        event=self.enqueue()
        now=datetime(2026,11,29,tzinfo=timezone.utc)
        claimed=offline.claim(self.database,worker="worker",max_attempts=1,now=now)
        result=offline.retry(self.database,event["event_id"],claimed[0]["lease_token"],error_code="RETRYABLE",max_attempts=1,now=now)
        self.assertEqual(result["state"],"dead_letter")

    def test_project_scope_requires_project_id(self) -> None:
        with self.assertRaisesRegex(ValueError,"project_id"):
            offline.enqueue(
                self.database,event_type="source.captured",source_id="src_test",source_type="markdown_note",
                scope="project",classification="private",canonical_ref="vault://project/notes/a.md",
                payload_path=self.payload,idempotency_key="project-key-01",key_ref="local:age/test",
            )

    def test_reference_tool_has_no_network_imports(self) -> None:
        tree=ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        imports=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                imports.extend(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node,ast.ImportFrom) and node.module:
                imports.append(node.module.split(".")[0])
        self.assertFalse(set(imports) & {"socket","requests","httpx","urllib","aiohttp"})

    def test_duplicate_after_ack_keeps_acknowledged_state(self) -> None:
        event=self.enqueue()
        claimed=offline.claim(self.database,worker="sync-worker")
        offline.acknowledge(self.database,event["event_id"],claimed[0]["lease_token"],"rcp_synthetic-02")
        replay=self.enqueue()
        self.assertEqual(replay["state"],"acknowledged")
        self.assertTrue(replay["duplicate"])

    def test_canonical_ref_rejects_absolute_and_traversal_paths(self) -> None:
        with self.assertRaisesRegex(ValueError,"stable non-absolute"):
            offline.enqueue(
                self.database,event_type="source.captured",source_id="src_test",source_type="markdown_note",
                scope="private",classification="private",canonical_ref="/home/user/private.md",
                payload_path=self.payload,idempotency_key="absolute-key-01",key_ref="local:age/test",
            )
        with self.assertRaisesRegex(ValueError,"stable non-absolute"):
            offline.enqueue(
                self.database,event_type="source.captured",source_id="src_test",source_type="markdown_note",
                scope="private",classification="private",canonical_ref="vault://private/../secret.md",
                payload_path=self.payload,idempotency_key="traversal-key-01",key_ref="local:age/test",
            )

    def test_schema_and_example_are_versioned_and_synthetic(self) -> None:
        schema=json.loads((ROOT / "schemas" / "offline-outbox-record.schema.json").read_text(encoding="utf-8"))
        fixture=json.loads((ROOT / "registry" / "offline-outbox-record.example.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"],"https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(fixture["schema_version"],"1.0.0")
        self.assertEqual(fixture["payload"]["encryption_profile"],"age-v1")
        self.assertEqual(fixture["delivery"]["state"],"pending")
        self.assertTrue(fixture["source"]["canonical_ref"].startswith("vault://"))
        self.assertEqual(len(fixture["payload"]["ciphertext_sha256"]),64)

    def test_database_file_is_private(self) -> None:
        if os.name != "posix":
            self.skipTest("POSIX permission bits are not available")
        self.assertEqual(self.database.stat().st_mode & 0o777,0o600)

    def test_plaintext_is_not_persisted(self) -> None:
        self.enqueue()
        with offline.connect(self.database) as db:
            row=db.execute("SELECT ciphertext FROM outbox_events").fetchone()
        self.assertNotIn(b"private note plaintext",row["ciphertext"])
        self.assertTrue(row["ciphertext"].startswith(offline.AGE_HEADER))


if __name__ == "__main__":
    unittest.main()
