# ADR 0003: Brain, Engineering OS and AI Coding Hub Boundaries

- Status: Proposed
- Date: 2026-11-29
- Scope: AI-native engineering system

## Context

The system needs reusable global knowledge, project-specific context, durable task orchestration, specialized agents, a dashboard, centralized provider access and remote execution. These capabilities overlap conceptually but must not become duplicated sources of truth.

The existing repository is a generic AI engineering kit. Its shared instruction source is core/instructions/AGENTS.md; it is not the running Hub or a personal Brain repository.

## Decision

Adopt these ownership boundaries:

- Global Brain owns reusable knowledge and standards.
- BrainSystem owns retrieval, indexing and context assembly.
- Project Brain owns project-specific knowledge in the target project.
- Engineering OS owns task lifecycle, dependencies, approvals, evidence and progress.
- AI Coding Hub owns runtime orchestration, sessions, provider adapters and workspaces.
- Remote infrastructure owns hosts, network, storage, isolation and operations.
- This repository owns reusable instructions, schemas, provider adapters, capability packs and generic contracts.

At target-project level, .ai/ is the canonical project AI configuration boundary. Provider-native files such as AGENTS.md, CLAUDE.md, GEMINI.md, Cursor rules and Claude agents are generated or maintained as adapters/projections according to each provider's actual loading behavior.

The repository's core/instructions/AGENTS.md remains the canonical shared instruction template. It is not replaced by the target project's .ai/ manifest.

## Consequences

- Do not put personal Global Brain content or application source repositories in this public repository.
- Do not put the running Hub, credentials, server configuration or live task records in capability packs.
- Do not create a second agent registry, knowledge database or task ledger.
- Dashboard metrics derive from Engineering OS state and evidence.
- Provider adapters preserve native capabilities and explicitly report gaps.
- Installer changes that touch root instruction files or native settings require ownership manifests, managed merge strategies, backups, rollback and compatibility tests.
- Local execution remains available without the remote Hub.

## Rejected alternatives

### Put everything in this repository

Rejected because template releases would become coupled to private knowledge, server secrets, database migrations and worker runtime deployments.

### Let each agent maintain its own task board

Rejected because status, dependencies, approvals and completion evidence would diverge.

### Use one universal provider config

Rejected because provider instruction loading, authentication, permissions, hooks and execution interfaces differ.

### Build the dashboard before the task contract

Rejected because the UI would encode unstable state and duplicate business rules.
