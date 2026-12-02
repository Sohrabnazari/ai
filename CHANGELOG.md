# Changelog

## 0.4.0

`./copy-into.sh /path agentic-dev` installs the T3 Code swarm pack. The probe records which agent CLIs are installed and does not print tokens. A missing provider is skipped. Draft pull requests stay open.

## 0.3.0

Shared rules, provider files, and packs are separate directories. `frontend/` is `packs/frontend/`. `review-loop/` is `packs/review-loop/`. `instructions/AGENTS.md` is `core/instructions/AGENTS.md`. Claude, Cursor, Gemini, and Grok files are under `providers/`. `./copy-into.sh` still installs a pack and still skips an existing `AGENTS.md`.
