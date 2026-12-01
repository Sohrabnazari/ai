# Changelog

## 0.3.0

Shared rules, provider files, and packs are separate directories. `frontend/` is `packs/frontend/`. `review-loop/` is `packs/review-loop/`. `instructions/AGENTS.md` is `core/instructions/AGENTS.md`. Claude, Cursor, Gemini, and Grok files are under `providers/`. `./copy-into.sh` still installs a pack and still skips an existing `AGENTS.md`.

## Unreleased — Claude subscription multi-model pack

- Add a Claude-led, subscription-only workflow pack with Gemini CLI headless review and interactive implementation handoff.
- Add a manual ZCode / GLM Coding Plan lane and explicitly disable API-billed DeepSeek fallback.
- Add quota-aware provider routing with same-subscription fallback, safe Git worktree lifecycle helpers, and a local usage/quota evidence ledger.
- Add read-only subscription auditing and independent review agents.
- Extend the existing copy-into installer with an idempotent claude-multi-model mode.
- Subscription balances remain provider-owned; local usage events are not authoritative quota data.
