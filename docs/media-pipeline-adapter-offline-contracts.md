# Media pipeline adapter (X5): offline contracts

Status: offline contract, synthetic fixtures and tests for roadmap X5 (`packs/media-production/roadmap.md`). It builds on the X3 renderer fake and X4 voice consent gate in `tools/media_adapters.py` (reusing `canonical`, `sha256_bytes` and the `live evidence not collected` marker) and on the schema validator in `tests/career/validate.py` (used by the tests to check `$defs` of the schema).

Files: `tools/media_pipeline.py`, `schemas/media-pipeline.schema.json`, `tests/platform/fixtures/x5-tool-manifest.json`, `x5-pipeline.json`, `tests/platform/test_x5_media_pipeline.py`.

## What is delivered

- **Tool discovery** (`discover_tools`). A declared manifest lists tools with `name`, exact `version`, a relative `binary_ref`, `binary_sha256` and `capabilities`. Discovery reads and hashes only those declared paths under a caller-supplied root and reports each tool as `present`, `missing`, `hash_mismatch` or `unsafe_ref` (symlink, traversal, outside root). It never executes a file, never searches PATH, never downloads. The report records `executed: false` and `downloaded: false`.
- **Strict manifest**. Unknown fields are refused; executable-style fields (`command`, `script`, `url`, `post_install`, `env` and similar) get an explicit refusal. Names are lowercase ASCII; names that collapse to the same NFKC/casefold/separator-free skeleton are refused as lookalikes. Floating versions are refused.
- **Pipeline DAG** (`validate_pipeline`). Each step names a declared tool, its exact version and a capability that tool declares. Cycles, self-dependencies, unknown dependencies, duplicate ids, undeclared tools (including case or lookalike variants, which are not matched), unknown fields and delivery-style fields (`delivered`, `published`, `approved`) are refused. Arguments: the only tokens allowed are `{output}` and `{input:<dependency>}`. After token substitution each literal argument must be non-empty, single-line, free of shell metacharacters (`; | & $ ` + "`" + ` < > \\`), quotes, whitespace, `*` and `?`, must not be an absolute or `~` path, contain a `..` segment or a `scheme://` URL, and may start with `-` only as a plain long flag (`--name` or `--name=value`, the value checked the same way). This constrains argv data only; it is not a sandbox and does not make a future executor safe by itself.
- **Dry-run orchestrator** (`plan_pipeline`, `orchestrate`). Produces a plan with the exact argv per step as data, a deterministic topological order and a `plan_sha256`. `execute=True` is refused. A step is refused when its tool is not `present` in a discovery report bound to the same manifest, or when its pinned version or `tool_sha256` differs from the manifest. Forged or mismatched discovery reports are refused (the `present`/`missing` lists, statuses and `live_evidence` marker must agree with the tool entries). `verify_plan` and `verify_step_outputs` re-derive the plan from the pipeline, manifest and discovery report and require equality, so a re-hashed forged plan is rejected. `binary_ref` must be unique per tool and unreadable binaries are reported as `unreadable`.
- **Step output manifests** (`synthetic_outputs`, `verify_step_outputs`). Each output carries `sha256`, size, the plan hash and a hash-linked provenance chain (one entry per ancestor step plus itself, with tool, version, tool hash, argv hash, input hashes and parent entry hashes). Verification catches altered bytes, altered hashes, edited or re-hashed entries, truncated or reordered chains, outputs from another plan and missing or extra outputs.
- **No delivery**. Outputs carry `publication: "not_published"` (schema constant). Any other value, or any delivery-style field, fails verification. The pipeline has no way to mark a render published or delivered; that remains a human decision outside it.

## What is NOT delivered

- No real OpenMontage or HyperFrames run, and no other tool run. No tool execution of any kind: the module imports no process or network library and tests assert it.
- No pilot. X6 (end-to-end pilot and decision) stays open. Everything is `live evidence not collected`.
- Fixture tools are synthetic byte strings (`synthetic-tool:<name>:<version>`) written to a temp directory by the tests; versions and hashes are placeholders, not real tool releases.
- Step outputs are deterministic synthetic bytes with no media quality claim.
- Not covered from the X5 roadmap row: OpenMontage pipeline selection, checkpoints, resume and approval mapping, and real lifecycle execution.
- Provenance hashes give tamper evidence, not authenticity: there are no signatures, so a party who can rewrite a whole chain consistently (every hash recomputed) is detected only if it disagrees with the plan.
- Discovery trusts the filesystem at hash time (no protection against a file swapped after hashing, TOCTOU). Any future real execution must re-verify the hash immediately before running.
- The discovery report is bound to the manifest by hash but is not signed; a caller who fabricates a consistent report is not detected by this offline module.

## Signature change (since the first X5 commit)

`verify_plan(plan, pipeline, manifest, report)`, `synthetic_outputs(plan, pipeline, manifest, report)` and `verify_step_outputs(plan, outputs, pipeline, manifest, report)` now require the pipeline, manifest and discovery report so the plan can be re-derived; the earlier one- and two-argument forms were removed deliberately, because a self-hash check alone accepts a re-hashed forged plan. A repository grep found no caller outside `tests/platform/test_x5_media_pipeline.py` and this doc. Literal arguments must also be printable ASCII, and each output manifest `schema_version` must equal the pinned `1.0.0`.
