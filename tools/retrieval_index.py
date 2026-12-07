#!/usr/bin/env python3
"""B4 offline retrieval and indexing abstraction: contracts, a reference backend and a manifest validator.

Offline and stdlib only. No network, no process spawning, no embedding service, no real index.
The only file access is reading the explicit manifest path in ``main``.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Iterable, Mapping, NamedTuple

SCHEMA_VERSION = "1.0"
ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$")
HASH_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")
TIMESTAMP_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,9})?(Z|[+-]\d{2}:\d{2})$"
)
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
SCORE_DECIMALS = 6
MANIFEST_KEYS = frozenset({
    "schema_version", "synthetic", "live_evidence", "backend_id", "backend_version",
    "embedding_model_id", "dimension", "document_count", "content_hashes", "build_timestamp",
})


class RetrievalError(ValueError):
    """Raised for any malformed input, unknown or duplicate backend, or invalid index operation."""


@dataclass(frozen=True)
class Document:
    id: str
    text: str


class Hit(NamedTuple):
    id: str
    score: float
    content_hash: str


def content_hash(text: str) -> str:
    """sha256 of the UTF-8 bytes of the text exactly as given (no Unicode normalization)."""
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def tokenize(text: str) -> list[str]:
    """Lowercase ASCII alphanumeric tokens. Non-ASCII letters are not tokens."""
    return TOKEN_PATTERN.findall(text.lower())


def check_id(value: object, label: str = "id") -> str:
    if not isinstance(value, str) or not ID_PATTERN.match(value):
        raise RetrievalError(f"{label} {value!r} must match {ID_PATTERN.pattern}")
    return value


def check_top_k(top_k: object) -> int:
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
        raise RetrievalError("top_k must be a positive integer")
    return top_k


def _check_documents(documents: Iterable[Document]) -> list[Document]:
    docs = list(documents)
    seen: set[str] = set()
    for doc in docs:
        if not isinstance(doc, Document):
            raise RetrievalError("documents must be Document instances")
        check_id(doc.id, "document id")
        if not isinstance(doc.text, str):
            raise RetrievalError(f"document {doc.id!r} text must be a string")
        if doc.id in seen:
            raise RetrievalError(f"document id {doc.id!r} appears twice in one batch")
        seen.add(doc.id)
    return docs


class IndexAdapter(ABC):
    """Replaceable index contract. Each mutating call validates its whole batch before changing state."""

    backend_id: str = ""
    backend_version: str = ""

    @abstractmethod
    def build(self, documents: Iterable[Document]) -> None:
        """Replace the whole index with exactly these documents."""

    @abstractmethod
    def upsert(self, documents: Iterable[Document]) -> None:
        """Add documents, replacing any existing document with the same id."""

    @abstractmethod
    def delete(self, ids: Iterable[str]) -> None:
        """Remove documents by id. Unknown ids are refused."""

    @abstractmethod
    def query(self, text: str, top_k: int) -> list[Hit]:
        """Return at most top_k hits ordered by (-score, id)."""

    @abstractmethod
    def content_hashes(self) -> dict[str, str]:
        """Map each indexed document id to its content hash."""


class Retriever:
    """Stable entry point over any IndexAdapter."""

    def __init__(self, adapter: IndexAdapter):
        if not isinstance(adapter, IndexAdapter):
            raise RetrievalError("adapter must implement IndexAdapter")
        self.adapter = adapter

    def retrieve(self, query: str, top_k: int = 10) -> list[Hit]:
        if not isinstance(query, str):
            raise RetrievalError("query must be a string")
        return self.adapter.query(query, check_top_k(top_k))


class InMemoryLexicalIndex(IndexAdapter):
    """Pure in-memory reference backend.

    Score is the fraction of distinct query tokens that occur in the document (0 to 1, rounded to 6
    decimals). Documents with score 0 are not returned. Ties are broken by document id, ascending.
    """

    backend_id = "in-memory-lexical"
    backend_version = "1.0.0"

    def __init__(self) -> None:
        self._docs: dict[str, Document] = {}

    def build(self, documents: Iterable[Document]) -> None:
        docs = _check_documents(documents)
        self._docs = {doc.id: doc for doc in docs}

    def upsert(self, documents: Iterable[Document]) -> None:
        docs = _check_documents(documents)
        for doc in docs:
            self._docs[doc.id] = doc

    def delete(self, ids: Iterable[str]) -> None:
        id_list = [check_id(i) for i in ids]
        if len(id_list) != len(set(id_list)):
            raise RetrievalError("delete ids must be unique")
        missing = sorted(i for i in id_list if i not in self._docs)
        if missing:
            raise RetrievalError(f"cannot delete unknown document ids: {missing}")
        for i in id_list:
            del self._docs[i]

    def query(self, text: str, top_k: int) -> list[Hit]:
        top_k = check_top_k(top_k)
        terms = set(tokenize(text))
        if not terms:
            return []
        hits = []
        for doc_id in sorted(self._docs):
            doc = self._docs[doc_id]
            overlap = len(terms & set(tokenize(doc.text)))
            if overlap:
                score = round(overlap / len(terms), SCORE_DECIMALS)
                hits.append(Hit(doc_id, score, content_hash(doc.text)))
        hits.sort(key=lambda h: (-h.score, h.id))
        return hits[:top_k]

    def content_hashes(self) -> dict[str, str]:
        return {doc_id: content_hash(self._docs[doc_id].text) for doc_id in sorted(self._docs)}


class BackendRegistry:
    """Maps backend ids to factories. Refuses invalid, duplicate and unknown ids."""

    def __init__(self) -> None:
        self._factories: dict[str, Callable[[], IndexAdapter]] = {}

    def register(self, backend_id: str, factory: Callable[[], IndexAdapter]) -> None:
        check_id(backend_id, "backend id")
        if backend_id in self._factories:
            raise RetrievalError(f"backend {backend_id!r} is already registered")
        if not callable(factory):
            raise RetrievalError("backend factory must be callable")
        self._factories[backend_id] = factory

    def create(self, backend_id: str) -> IndexAdapter:
        if backend_id not in self._factories:
            raise RetrievalError(f"unknown backend {backend_id!r}")
        adapter = self._factories[backend_id]()
        if not isinstance(adapter, IndexAdapter):
            raise RetrievalError(f"factory for {backend_id!r} did not return an IndexAdapter")
        return adapter

    def ids(self) -> list[str]:
        return sorted(self._factories)


DEFAULT_REGISTRY = BackendRegistry()
DEFAULT_REGISTRY.register(InMemoryLexicalIndex.backend_id, InMemoryLexicalIndex)


def build_manifest(
    adapter: IndexAdapter,
    built_at: datetime,
    embedding_model_id: str | None = None,
    dimension: int | None = None,
) -> dict:
    """Describe the adapter's current contents. The timestamp is supplied by the caller, never read here."""
    if not isinstance(built_at, datetime) or built_at.tzinfo is None or built_at.utcoffset() is None:
        raise RetrievalError("built_at must be a timezone-aware datetime")
    hashes = adapter.content_hashes()
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "synthetic": True,
        "live_evidence": False,
        "backend_id": adapter.backend_id,
        "backend_version": adapter.backend_version,
        "embedding_model_id": embedding_model_id,
        "dimension": dimension,
        "document_count": len(hashes),
        "content_hashes": hashes,
        "build_timestamp": built_at.isoformat(),
    }
    errors = validate_manifest(manifest)
    if errors:
        raise RetrievalError("; ".join(errors))
    return manifest


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_manifest(manifest: Mapping) -> list[str]:
    """Return a list of error strings. An empty list means the manifest is valid."""
    if not isinstance(manifest, Mapping):
        return ["manifest must be an object"]
    errors: list[str] = []
    keys = set(manifest)
    for key in sorted(MANIFEST_KEYS - keys):
        errors.append(f"missing field {key}")
    for key in sorted(keys - MANIFEST_KEYS):
        errors.append(f"unknown field {key}")
    if manifest.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}")
    if manifest.get("synthetic") is not True:
        errors.append("synthetic must be true")
    if manifest.get("live_evidence") is not False:
        errors.append("live_evidence must be false")
    for key in ("backend_id",):
        value = manifest.get(key)
        if not isinstance(value, str) or not ID_PATTERN.match(value):
            errors.append(f"{key} must match {ID_PATTERN.pattern}")
    version = manifest.get("backend_version")
    if not isinstance(version, str) or not re.match(r"^\d+\.\d+\.\d+$", version):
        errors.append("backend_version must be semver MAJOR.MINOR.PATCH")
    model = manifest.get("embedding_model_id")
    dimension = manifest.get("dimension")
    if model is not None and (not isinstance(model, str) or not ID_PATTERN.match(model)):
        errors.append("embedding_model_id must be null or match the id pattern")
    if model is None and dimension is not None:
        errors.append("dimension must be null when there is no embedding model")
    if model is not None and (not _is_int(dimension) or dimension < 1):
        errors.append("dimension must be a positive integer when an embedding model is named")
    count = manifest.get("document_count")
    hashes = manifest.get("content_hashes")
    if not _is_int(count) or count < 0:
        errors.append("document_count must be a non-negative integer")
    if not isinstance(hashes, Mapping):
        errors.append("content_hashes must be an object")
    else:
        for doc_id, digest in hashes.items():
            if not isinstance(doc_id, str) or not ID_PATTERN.match(doc_id):
                errors.append(f"content_hashes id {doc_id!r} is invalid")
            if not isinstance(digest, str) or not HASH_PATTERN.match(digest):
                errors.append(f"content_hashes entry for {doc_id!r} is not a sha256 hash")
        if _is_int(count) and count != len(hashes):
            errors.append("document_count does not equal the number of content_hashes")
    stamp = manifest.get("build_timestamp")
    if not isinstance(stamp, str) or not TIMESTAMP_PATTERN.match(stamp):
        errors.append("build_timestamp must be RFC 3339 with a UTC offset or Z")
    else:
        try:
            parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except ValueError:
            errors.append("build_timestamp is not a valid date and time")
        else:
            if parsed.tzinfo is None:
                errors.append("build_timestamp must be timezone-aware")
    return errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: retrieval_index.py MANIFEST.json", file=sys.stderr)
        return 2
    try:
        manifest = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read manifest: {exc}", file=sys.stderr)
        return 1
    errors = validate_manifest(manifest)
    for error in errors:
        print("error:", error, file=sys.stderr)
    if errors:
        return 1
    print(f"manifest valid: {manifest['backend_id']} with {manifest['document_count']} documents")
    return 0


if __name__ == "__main__":
    sys.exit(main())
