# Personal Visibility OS — Phase 10 roadmap

Status: initial capability-pack contract and specification proposed on a review branch. No hosted runtime or personal-data integrations are claimed.

## Delivery plan: six phases, eighteen milestones

| Phase | Scope | Milestones | Exit gate |
|---|---|---|---|
| 10.1 | Product foundation and privacy | V1–V3 | Product boundaries, profile contract, privacy and approval rules reviewed |
| 10.2 | Identity and Brand Studio | V4–V6 | Content pillars and evidence-backed content lifecycle usable |
| 10.3 | International Career Engine | V7–V9 | Sourced job discovery, transparent fit scoring, application tracking |
| 10.4 | Relationship Intelligence | V10–V12 | Consent-aware contact records and follow-up workflow |
| 10.5 | Social Discovery | V13–V15 | Verified events/communities and weekly activity planning |
| 10.6 | Analytics and integration | V16–V18 | Outcome metrics, unified inbox, integrations and release checks |

## Current milestone state

| State | Count | Meaning |
|---|---:|---|
| Draft PR | 3 | Phase 10.1 contract/specification artifacts proposed in this review |
| Planned | 15 | Remaining module and runtime milestones |
| Complete / merged | 0 | No Phase 10 milestone is merged |

**Phase 10 progress:** 3/18 milestones are represented in the draft PR (16.7% by milestone count). This is not effort-weighted completion. Phase 10.1 documentation and contract scope is proposed; no runtime feature is complete. Phases 10.2–10.6 have not started.

## Phase dependency graph
~~~mermaid
flowchart TD
  P101[10.1 Product foundation and privacy<br/>V1–V3 · draft PR] --> P102[10.2 Identity and Brand Studio<br/>V4–V6]
  P102 --> P103[10.3 International Career Engine<br/>V7–V9]
  P103 --> P104[10.4 Relationship Intelligence<br/>V10–V12]
  P104 --> P105[10.5 Social Discovery<br/>V13–V15]
  P105 --> P106[10.6 Analytics and integrations<br/>V16–V18]
~~~

## Implementation principles
- Deliver one vertical slice at a time; do not build all connectors before a useful dashboard exists.
- Start with manual import and user-approved drafts; integrate platforms only where supported.
- Reuse the existing platform agent runtime, provider registry, approval model, and audit conventions.
- Keep private records, tokens, exact location, journals, photos, and contact data outside this public repository.
- Every recommendation needs evidence, freshness, and an explanation.
- Measure relevant conversations, referrals, interviews, accepted contributions, event participation, and recurring relationships. Do not optimize for follower count alone.

## Suggested runtime sequence
1. Private identity profile and preference management.
2. Brand Studio with GitHub/manual sources and approval-only drafts.
3. Career engine with a small number of reliable job sources.
4. Personal CRM with manual contact entry and follow-up drafts.
5. Community/event discovery with configured location and verified details.
6. Unified opportunity inbox, calendar, analytics, and additional integrations.
