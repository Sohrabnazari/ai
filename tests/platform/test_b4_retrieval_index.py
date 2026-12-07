from __future__ import annotations

import ast
import hashlib
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools import retrieval_index as ri  # noqa: E402

try:
    import jsonschema
except ImportError:
    jsonschema = None

BUILT_AT = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
DOCS = [
    ri.Document("doc-b", "alpha beta"),
    ri.Document("doc-a", "alpha gamma"),
    ri.Document("doc-c", "delta epsilon"),
]


def make_index(docs=DOCS) -> ri.InMemoryLexicalIndex:
    index = ri.InMemoryLexicalIndex()
    index.build(docs)
    return index


def valid_manifest() -> dict:
    return ri.build_manifest(make_index(), BUILT_AT)


class DeterminismTests(unittest.TestCase):
    def test_same_inputs_give_identical_results(self):
        first = ri.Retriever(make_index()).retrieve("alpha beta", top_k=5)
        second = ri.Retriever(make_index(list(reversed(DOCS)))).retrieve("alpha beta", top_k=5)
        self.assertEqual(first, second)

    def test_scores_are_fractions_of_distinct_query_terms(self):
        hits = ri.Retriever(make_index()).retrieve("alpha beta", top_k=5)
        self.assertEqual([(h.id, h.score) for h in hits], [("doc-b", 1.0), ("doc-a", 0.5)])

    def test_hash_is_sha256_of_utf8_text_without_normalization(self):
        self.assertEqual(ri.content_hash("abc"), "sha256:" + hashlib.sha256(b"abc").hexdigest())
        self.assertNotEqual(ri.content_hash("é"), ri.content_hash("é"))

    def test_tokenizer_is_ascii_lowercase(self):
        self.assertEqual(ri.tokenize("Alpha-BETA 42"), ["alpha", "beta", "42"])
        self.assertEqual(ri.tokenize("café"), ["caf"])

    def test_empty_query_returns_nothing(self):
        self.assertEqual(ri.Retriever(make_index()).retrieve("...", top_k=3), [])


class TieBreakTests(unittest.TestCase):
    def test_equal_scores_are_ordered_by_id(self):
        index = make_index([ri.Document("z-doc", "shared"), ri.Document("a-doc", "shared"),
                            ri.Document("m-doc", "shared")])
        ids = [h.id for h in ri.Retriever(index).retrieve("shared", top_k=10)]
        self.assertEqual(ids, ["a-doc", "m-doc", "z-doc"])

    def test_top_k_truncates_after_ordering(self):
        index = make_index([ri.Document("b", "x"), ri.Document("a", "x"), ri.Document("c", "x y")])
        ids = [h.id for h in ri.Retriever(index).retrieve("x y", top_k=2)]
        self.assertEqual(ids, ["c", "a"])

    def test_zero_score_documents_are_excluded(self):
        self.assertEqual([h.id for h in ri.Retriever(make_index()).retrieve("omega", top_k=5)], [])


class RetrieverInputTests(unittest.TestCase):
    def test_top_k_must_be_positive_int(self):
        retriever = ri.Retriever(make_index())
        for bad in (0, -1, True, 2.0, "3"):
            with self.subTest(top_k=bad), self.assertRaises(ri.RetrievalError):
                retriever.retrieve("alpha", top_k=bad)

    def test_query_must_be_string(self):
        with self.assertRaises(ri.RetrievalError):
            ri.Retriever(make_index()).retrieve(None)  # type: ignore[arg-type]

    def test_retriever_requires_adapter(self):
        with self.assertRaises(ri.RetrievalError):
            ri.Retriever(object())  # type: ignore[arg-type]


class RegistryTests(unittest.TestCase):
    def test_unknown_backend_is_refused(self):
        registry = ri.BackendRegistry()
        with self.assertRaisesRegex(ri.RetrievalError, "unknown backend"):
            registry.create("no-such-backend")

    def test_duplicate_registration_is_refused(self):
        registry = ri.BackendRegistry()
        registry.register("lexical-a", ri.InMemoryLexicalIndex)
        with self.assertRaisesRegex(ri.RetrievalError, "already registered"):
            registry.register("lexical-a", ri.InMemoryLexicalIndex)

    def test_default_registry_has_reference_backend_and_refuses_duplicate(self):
        self.assertIn("in-memory-lexical", ri.DEFAULT_REGISTRY.ids())
        with self.assertRaises(ri.RetrievalError):
            ri.DEFAULT_REGISTRY.register("in-memory-lexical", ri.InMemoryLexicalIndex)

    def test_invalid_backend_id_and_non_callable_factory_are_refused(self):
        registry = ri.BackendRegistry()
        with self.assertRaises(ri.RetrievalError):
            registry.register("Bad Id!", ri.InMemoryLexicalIndex)
        with self.assertRaises(ri.RetrievalError):
            registry.register("ok-id", "not callable")  # type: ignore[arg-type]

    def test_factory_must_return_an_adapter(self):
        registry = ri.BackendRegistry()
        registry.register("broken", lambda: object())  # type: ignore[arg-type, return-value]
        with self.assertRaises(ri.RetrievalError):
            registry.create("broken")

    def test_registry_creates_working_backend(self):
        adapter = ri.DEFAULT_REGISTRY.create("in-memory-lexical")
        adapter.build(DOCS)
        self.assertEqual(ri.Retriever(adapter).retrieve("delta", top_k=1)[0].id, "doc-c")


class MutationTests(unittest.TestCase):
    def test_build_replaces_all_documents(self):
        index = make_index()
        index.build([ri.Document("only", "alpha")])
        self.assertEqual(list(index.content_hashes()), ["only"])

    def test_upsert_adds_and_replaces_by_id(self):
        index = make_index()
        index.upsert([ri.Document("doc-a", "omega"), ri.Document("doc-new", "alpha")])
        hashes = index.content_hashes()
        self.assertEqual(hashes["doc-a"], ri.content_hash("omega"))
        self.assertIn("doc-new", hashes)
        self.assertEqual(len(hashes), 4)
        self.assertEqual([h.id for h in ri.Retriever(index).retrieve("omega", top_k=5)], ["doc-a"])

    def test_delete_removes_documents(self):
        index = make_index()
        index.delete(["doc-b"])
        self.assertNotIn("doc-b", index.content_hashes())
        self.assertEqual([h.id for h in ri.Retriever(index).retrieve("beta", top_k=5)], [])

    def test_delete_unknown_id_is_refused_and_leaves_index_unchanged(self):
        index = make_index()
        before = index.content_hashes()
        with self.assertRaises(ri.RetrievalError):
            index.delete(["doc-a", "missing"])
        self.assertEqual(index.content_hashes(), before)

    def test_duplicate_ids_in_a_batch_are_refused_without_partial_change(self):
        index = make_index()
        before = index.content_hashes()
        with self.assertRaises(ri.RetrievalError):
            index.upsert([ri.Document("doc-x", "one"), ri.Document("doc-x", "two")])
        with self.assertRaises(ri.RetrievalError):
            index.build([ri.Document("dup", "a"), ri.Document("dup", "b")])
        self.assertEqual(index.content_hashes(), before)

    def test_delete_duplicate_ids_refused(self):
        with self.assertRaises(ri.RetrievalError):
            make_index().delete(["doc-a", "doc-a"])

    def test_invalid_document_id_refused(self):
        with self.assertRaises(ri.RetrievalError):
            make_index().upsert([ri.Document("../escape", "text")])


class ManifestTests(unittest.TestCase):
    def test_built_manifest_is_valid(self):
        self.assertEqual(ri.validate_manifest(valid_manifest()), [])

    def test_missing_field_is_reported(self):
        for key in sorted(ri.MANIFEST_KEYS):
            with self.subTest(key=key):
                manifest = valid_manifest()
                del manifest[key]
                errors = ri.validate_manifest(manifest)
                self.assertTrue(any(key in e for e in errors), errors)

    def test_unknown_field_is_reported(self):
        manifest = valid_manifest()
        manifest["extra"] = 1
        self.assertTrue(any("unknown field extra" in e for e in ri.validate_manifest(manifest)))

    def test_naive_timestamp_is_rejected(self):
        manifest = valid_manifest()
        manifest["build_timestamp"] = "2026-12-07T12:00:00"
        self.assertTrue(ri.validate_manifest(manifest))
        with self.assertRaises(ri.RetrievalError):
            ri.build_manifest(make_index(), datetime(2026, 12, 7, 12, 0))

    def test_offset_timestamp_is_accepted(self):
        manifest = valid_manifest()
        manifest["build_timestamp"] = "2026-12-07T13:00:00+01:00"
        self.assertEqual(ri.validate_manifest(manifest), [])

    def test_impossible_timestamp_is_rejected(self):
        manifest = valid_manifest()
        manifest["build_timestamp"] = "2026-13-45T99:00:00Z"
        self.assertTrue(ri.validate_manifest(manifest))

    def test_bad_hashes_are_rejected(self):
        for bad in ("sha256:ABC", "md5:" + "a" * 32, "sha256:" + "g" * 64, "a" * 71, 12):
            with self.subTest(bad=bad):
                manifest = valid_manifest()
                manifest["content_hashes"]["doc-a"] = bad
                self.assertTrue(ri.validate_manifest(manifest))

    def test_document_count_must_match_hashes(self):
        manifest = valid_manifest()
        manifest["document_count"] += 1
        self.assertTrue(any("document_count" in e for e in ri.validate_manifest(manifest)))

    def test_embedding_fields_must_agree(self):
        manifest = valid_manifest()
        manifest["dimension"] = 384
        self.assertTrue(ri.validate_manifest(manifest))
        manifest = valid_manifest()
        manifest["embedding_model_id"] = "reference-embedder-1"
        manifest["dimension"] = None
        self.assertTrue(ri.validate_manifest(manifest))
        manifest["dimension"] = 384
        self.assertEqual(ri.validate_manifest(manifest), [])

    def test_synthetic_and_live_flags_are_fixed(self):
        manifest = valid_manifest()
        manifest["live_evidence"] = True
        self.assertTrue(ri.validate_manifest(manifest))

    def test_non_object_manifest_is_rejected(self):
        self.assertTrue(ri.validate_manifest(["not", "a", "dict"]))  # type: ignore[arg-type]

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_built_manifest_matches_schema(self):
        schema = json.loads((ROOT / "schemas/retrieval-index.schema.json").read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        validator.validate(valid_manifest())
        bad = valid_manifest()
        bad["build_timestamp"] = "2026-12-07T12:00:00"
        self.assertFalse(validator.is_valid(bad))

    def test_entry_point_validates_explicit_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.json"
            good.write_text(json.dumps(valid_manifest()), encoding="utf-8")
            bad_manifest = valid_manifest()
            del bad_manifest["backend_id"]
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps(bad_manifest), encoding="utf-8")
            self.assertEqual(ri.main([str(good)]), 0)
            self.assertEqual(ri.main([str(bad)]), 1)
            self.assertEqual(ri.main([str(Path(tmp) / "absent.json")]), 1)
            self.assertEqual(ri.main([]), 2)


class ImportHygieneTests(unittest.TestCase):
    FORBIDDEN = {"socket", "subprocess", "urllib", "http", "ssl", "ftplib", "smtplib", "multiprocessing",
                 "asyncio", "requests", "os", "shutil", "importlib", "ctypes", "pty"}

    def test_module_imports_no_network_or_process_library(self):
        tree = ast.parse((ROOT / "tools/retrieval_index.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertEqual(imported & self.FORBIDDEN, set())


if __name__ == "__main__":
    unittest.main()
