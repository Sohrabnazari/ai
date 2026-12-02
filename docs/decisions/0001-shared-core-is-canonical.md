# ADR 0001: Shared core is canonical

- Status: accepted
- Date: 2026-11-29

## Context

The kit supports multiple AI coding providers and independently installable packs. Duplicating common rules in each provider file causes drift and makes updates risky.

## Decision

Keep provider-neutral instructions, engineering standards, workflows, and role/task/evidence contracts under `core/`. Provider files point to the shared entrypoint using each tool's supported mechanism. Packs may specialize workflows but do not silently redefine shared security or completion requirements.

## Consequences

- Shared policy has one canonical source.
- Provider-specific mechanics remain isolated.
- Changes to core can be reviewed independently of provider settings and pack content.
- Provider compatibility still needs validation because not every tool loads instruction files in the same way.
