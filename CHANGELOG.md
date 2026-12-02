# Changelog

## Unreleased

- Add the `react-frontend-engineering` skill and supporting documentation for feature-oriented React architecture, component boundaries, state ownership, performance, testing, accessibility, and documentation.
- Register the skill and document its installation in the root README.

## 0.3.0

Shared rules, provider files, and packs are separate directories. `frontend/` is `packs/frontend/`. `review-loop/` is `packs/review-loop/`. `instructions/AGENTS.md` is `core/instructions/AGENTS.md`. Claude, Cursor, Gemini, and Grok files are under `providers/`. `./copy-into.sh` still installs a pack and still skips an existing `AGENTS.md`.
