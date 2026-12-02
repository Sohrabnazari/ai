# Changelog

## 0.3.0

Shared rules, provider files, and packs are separate directories. `frontend/` is `packs/frontend/`. `review-loop/` is `packs/review-loop/`. `instructions/AGENTS.md` is `core/instructions/AGENTS.md`. Claude, Cursor, Gemini, and Grok files are under `providers/`. `./copy-into.sh` still installs a pack and still skips an existing `AGENTS.md`.

## Unreleased — Claude subscription multi-model pack

- Add a Claude-led, subscription-only workflow pack with Codex CLI, Cursor CLI, Gemini CLI, and Z.ai Coding Plan adapters; retain Opus as the only orchestrator.
- Add provider-specific worker profiles, including automated GLM Coding Plan and manual ZCode handoffs; keep OpenCode and DeepSeek out of automatic dispatch.
- Map Gemini 4 Neon / Carbon to their documented Cursor model IDs. Dispatch Neon High by ID; block Carbon High in the CLI until its high-effort UI setting can be applied, and document the manual UI route.
- Add entitlement-aware routing, same-subscription fallback, exclusive per-worktree worker locks, safe Git worktree lifecycle helpers, and a local usage/quota evidence ledger.
- Add read-only subscription auditing and independent review agents.
- Extend the existing copy-into installer with an idempotent claude-multi-model mode.
- Subscription balances remain provider-owned; local usage events are not authoritative quota data.
