# ADR 0002: Agent role is separate from provider

- Status: accepted
- Date: 2026-11-29

## Context

The kit uses role aliases such as Terra, Sol, and Luna in one provider workflow, while other providers use model identifiers. Treating these names as provider identities creates invalid configuration assumptions.

## Decision

Define Builder, Advisor, Explorer, Reviewer, Verifier, and Orchestrator as role concepts in the shared core. Keep model IDs, provider names, and provider-specific invocation settings in provider adapters and packs.

## Consequences

- Role contracts stay portable.
- Codex, Cursor, Claude, Gemini, and Grok configurations can express only capabilities they actually support.
- Provider mapping differences are explicit rather than embedded in shared rules.
