# Replaceable retrieval and indexing abstraction (B4): offline contracts

Status: offline contracts, a reference backend, a manifest schema, synthetic tests. Live evidence is **not collected**. Nothing here claims retrieval quality, index performance or production readiness.

| Piece | Location |
|---|---|
| Module | `tools/retrieval_index.py` |
| Manifest schema | `schemas/retrieval-index.schema.json` |
| Tests | `tests/platform/test_b4_retrieval_index.py` |

## Interface

- **Document**: `id` (pattern `^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$`) and `text`. The content hash is `sha256:` plus the hex digest of the UTF-8 bytes of `text`, with no Unicode normalization.
- **IndexAdapter** (abstract). Every backend implements:
  - `build(documents)`: replace the whole index with exactly these documents.
  - `upsert(documents)`: add documents, replacing any existing document with the same id.
  - `delete(ids)`: remove documents by id. An unknown id is refused.
  - `query(text, top_k)`: return at most `top_k` hits ordered by `(-score, id)`.
  - `content_hashes()`: map each indexed id to its content hash.
  - Class attributes `backend_id` and `backend_version` (semver), which the manifest records.
- **Retriever**: the stable entry point over any adapter. `retrieve(query, top_k=10)` validates that `top_k` is a positive integer (`bool` is refused) and that `query` is a string, then delegates to the adapter. Callers never reach into a backend.
- **BackendRegistry**: maps a backend id to a factory. `register` refuses an invalid id, a duplicate id and a non-callable factory. `create` refuses an unknown id and a factory that does not return an `IndexAdapter`. `DEFAULT_REGISTRY` holds the in-memory reference backend, `in-memory-lexical`.
- **Manifest**: `build_manifest(adapter, built_at, embedding_model_id=None, dimension=None)` builds a manifest from the adapter's current contents and refuses a naive `built_at`. `validate_manifest(manifest)` returns a list of error strings, empty when valid.

## Reference backend: in-memory lexical

`InMemoryLexicalIndex` is pure Python with no I/O. Its score is the number of distinct query tokens found in the document, divided by the number of distinct query tokens, rounded to six decimals. Documents scoring zero are not returned. Tokens are lowercase ASCII `[a-z0-9]+`, so non-ASCII letters are not matched. The index is a reference for the contract, not a retrieval-quality claim.

## Determinism rules

1. Results are ordered by `(-score, id)`. Equal scores are broken by document id, ascending, so insertion order never changes the output.
2. Scores are computed from tokens only and rounded to a fixed precision.
3. Every mutating call validates its whole batch first. A duplicate id inside one batch, or an invalid id, refuses the batch with no partial change.
4. `delete` refuses duplicate and unknown ids.
5. Content hashes are computed from the exact text given. No clock is read inside any operation: the build timestamp is supplied by the caller.
6. The manifest's `content_hashes` are sorted by id when built, and the same contents always produce the same manifest apart from the caller-supplied timestamp.

## Manifest

`schemas/retrieval-index.schema.json` (JSON Schema draft 2020-12) fixes the shape: `schema_version` `1.0`, `synthetic: true`, `live_evidence: false`, `backend_id`, `backend_version` (semver), `embedding_model_id` (null for non-embedding backends), `dimension`, `document_count`, `content_hashes` (id to `sha256:` hash) and `build_timestamp` (RFC 3339 with a UTC offset or `Z`).

The validator also enforces what the schema cannot express cleanly:

- `document_count` equals the number of content hashes.
- `dimension` is null when there is no embedding model, and a positive integer when there is one.
- `build_timestamp` is a real date and time with a timezone. A naive timestamp is refused.
- Every hash matches `sha256:` plus 64 lowercase hex characters.
- Unknown and missing fields are refused.

The entry point validates one manifest:

```
python3 tools/retrieval_index.py PATH/TO/manifest.json
```

It reads only the explicit path, prints errors to stderr, and exits 0 when the manifest is valid, 1 when it is invalid or unreadable, and 2 on bad usage.

## Tests

`tests/platform/test_b4_retrieval_index.py` covers determinism, score and tie-breaking, `top_k` handling, unknown and duplicate backend refusal, factory checks, build, upsert and delete semantics (including no partial change on refusal), manifest validation (missing and unknown fields, naive and impossible timestamps, bad hashes, count mismatch, embedding fields), schema agreement when `jsonschema` is installed, the entry point, and an AST check that the module imports no network or process library.

## What is NOT delivered

These are open live evidence. They are not claimed by this milestone.

- **Live backends.** No vector database, search engine, or hosted index is connected. The reference backend is the only one, and it is in memory.
- **Embedding providers.** No embedding model is called, and no model id or dimension is verified against a real provider. The manifest fields exist, but no embedding is produced.
- **Quality evaluation.** No relevance judgments, recall or precision measurements, or latency and cost figures exist. Lexical scores are not a measure of retrieval quality.
- **Persistence and migration.** No index is written to disk or reloaded. Re-indexing after a backend change is a caller concern.
- **Real data.** Nothing here reads a real corpus, index or credential. All tests use synthetic documents.
- **Scale.** Nothing is measured for large corpora. The reference backend scans all documents on each query.
