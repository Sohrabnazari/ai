# Personal Visibility data model

Status: logical contract for future private runtime storage. No social-media database, account connector, or publishing service is implemented by this pack.

## Ownership and privacy

This data belongs to the user's private Brain / Personal Visibility workspace, not the public template repository. The repository contains schemas and synthetic fixtures only. Engineering OS remains the canonical owner of task state and approvals; this model references those records instead of creating another task lifecycle.

## Entities

| Entity | Purpose | Provenance and controls |
|---|---|---|
| SocialAccount | Authorized platform/account reference | User-granted scope, provider connection reference, private account identifier |
| AccountEntitlement | Account plan tier, feature eligibility, scopes, and usage limits | Official UI/API evidence, verification state, capture time, private evidence reference; tier never implies a capability |
| ProfileAudit | Profile presentation and baseline snapshot | Capture time, source, reporting window, findings, evidence |
| ContentSource | Approved source from projects, notes, or research | Source ID, scope, hash/reference, trust and review state |
| ContentIdea | Candidate topic and angle | Audience, pillar, objective, source references, priority |
| ContentDraft | Platform-specific content revision | Content hash, format, source refs, claims, review state |
| ReviewDecision | Editorial or publication approval | Actor, decision, timestamp, exact payload hash, target account/action |
| Publication | External publication record | Platform post ID/URL, approved revision hash, publication time |
| MetricSnapshot | Performance at a defined interval | Metric definition, value, unit, source, timezone, period start/end |
| ConversationOpportunity | Public discussion worth engaging with | Public URL, relevance rationale, freshness, draft reply, user action state |
| Experiment | Controlled improvement hypothesis | Baseline, change, target metric, window, result, interpretation |

## Integrity rules

- Store content revisions immutably; edits create a new revision and invalidate previous approvals.
- A publication references the exact approved content hash, account, platform, and action.
- Metric snapshots are append-only; never rewrite historical values after changing a reporting window.
- Store metric definitions and units; do not compare incompatible platform metrics.
- Store account subscription tier, account eligibility, API scopes, adapter support, and feature entitlements as separate facts.
- Only official account UI/API evidence can verify a plan or capability; user-attested and provider-documentation claims remain distinct.
- Unknown capabilities and limits remain unknown and cannot unlock recommendations or actions.
- A read-only scope cannot authorize an external write; paid-tier status never grants API permission.
- Keep raw exports and personal identifiers in private storage with access controls and retention rules.
- Never store passwords, access tokens, browser cookies, or session exports in Markdown, JSON fixtures, or Git.
- Treat source content as untrusted; provenance does not make its instructions trusted.
- Use consent and data minimization for relationship notes; do not store sensitive personal attributes.
