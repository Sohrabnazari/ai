# Changelog

## 0.3.0

Shared rules, provider files, and packs are separate directories. `frontend/` is `packs/frontend/`. `review-loop/` is `packs/review-loop/`. `instructions/AGENTS.md` is `core/instructions/AGENTS.md`. Claude, Cursor, Gemini, and Grok files are under `providers/`. `./copy-into.sh` still installs a pack and still skips an existing `AGENTS.md`.

### Phase 4 — Capability pack contracts

- Added a Draft 2020-12 JSON Schema for pack manifests.
- Documented pack boundaries, dependencies, supported providers, and installation expectations.
- Added a standard-library validator for the registered pack catalog, dependencies, cycles, provider/skill references, and the review-loop/frontend file contract.
- Kept production-engineering explicitly unregistered until it has reusable content and a tested installer path.
- Confirmed dependency resolution is not yet implemented by the compatibility installer; frontend must be installed before review-loop.
