# Phase 10 — Personal Visibility Agency

Status: reusable pack and contracts are under review. No live social account has been connected or audited.

## Objective

Create a reusable, human-governed AI employee team that improves professional visibility and meaningful connections through profile audits, evidence-backed content, community discovery, and measured iteration.

Initial focus: LinkedIn for professional conversations, GitHub for proof of work, and a personal blog for long-form material. Additional platforms are opt-in; API capabilities and permissions differ.

## Repository boundary

This is a capability pack in the generic AI engineering distribution repository. It is not a sixth platform plane or a deployed social-media product.

- Global Brain supplies approved identity, knowledge, writing preferences, and source provenance.
- Project Brain supplies project facts, decisions, shipped work, and technical evidence.
- Engineering OS owns tasks, dependencies, approval decisions, and evidence state.
- AI Coding Hub or another approved host supplies execution sessions and tool routing.
- The pack supplies roles, workflows, policies, templates, and schemas.
- A publishing/analytics provider is an optional replaceable adapter, not a pack dependency.

See [the employee and publisher integration evaluation](personal-visibility-integration-evaluation.md) for the expanded source comparison and adoption decisions.

## Operating model

Six specialist roles: Brand Strategist, Content Researcher, Content Creator, Editor/Fact Checker, Community Researcher, and Distribution/Analytics Analyst. Roles are specifications; the host runtime instantiates them and provides authorized tools.

A workflow activates only the roles needed. Each handoff has explicit inputs, outputs, ownership, and verification criteria.

## Initial content pillars

1. Modern software engineering: React, Next.js, TypeScript, frontend architecture, monorepos, engineering quality.
2. AI-native development: coding agents, agent teams, orchestration, human review, practical experiments.
3. Engineering judgment: trade-offs, debugging, lessons, architecture decisions, and mistakes.
4. Building in public: real progress on tools, experiments, and reusable engineering systems.
5. Professional learning and community: useful questions, thoughtful responses, and selected personal interests.

Pillars are hypotheses to confirm during the real profile audit.

## Task integration

The reusable task board is in the pack. It follows Engineering OS dependencies and approval/evidence semantics; it is not a competing task database. PV-06 (profile audit) remains blocked until account scope and authorized data access are available.

## External actions

Drafting, research, and analysis can be automated. Publishing, scheduling, profile changes, comments, replies, follows, connection requests, and messages require explicit human approval bound to the exact payload and destination. No mass engagement or unsolicited bulk outreach.

The adapter contracts in `schemas/social-publishing-adapter.schema.json` and `schemas/social-action-approval.schema.json` describe this boundary; they do not implement a publisher.

## Measurement

Prioritize relevant connections, meaningful conversations, profile visits, inbound opportunities, and content usefulness. Follower count, impressions, and likes are secondary diagnostics. Every metric requires definition, source, capture time, timezone, and reporting window. Missing data is unknown, not zero.
