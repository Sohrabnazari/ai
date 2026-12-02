# Personal Visibility OS — architecture

Status: Phase 10 capability specification and reusable pack proposal. No hosted application, personal-data ingestion service, or social publishing integration is claimed.

## Product objective
Help one person build professional recognition, meaningful relationships, international career opportunities, and an active personal life. Optimize for evidence-backed outcomes and real participation rather than follower counts or automated activity.

## Six modules
1. Identity and Brand Studio: confirmed positioning, skills, interests, content pillars, and channel preferences.
2. Content and Proof of Work: turn real engineering work, research, projects, and user-selected experiences into evidence-backed drafts, case studies, and talks.
3. Career Opportunities: discover and evaluate international roles, research companies, prepare applications, and track outcomes.
4. Relationship Intelligence: maintain a consent-aware personal CRM, discover relevant professional connections, and draft contextual follow-ups.
5. Social Discovery: discover communities, events, hobbies, and activities from user-configured location and interests.
6. Visibility Analytics: measure meaningful conversations, referrals, interviews, accepted contributions, participation, and portfolio freshness.

## Logical architecture
~~~mermaid
flowchart TB
  UI[Personal Visibility dashboard] --> API[Profile and workflow API]
  API --> ID[Identity and preferences]
  API --> BRAND[Brand and content]
  API --> CAREER[Career opportunities]
  API --> REL[Relationship CRM]
  API --> DISC[Community and events]
  API --> ANALYTICS[Visibility analytics]
  BRAND --> AGENTS[Shared agent runtime]
  CAREER --> AGENTS
  REL --> AGENTS
  DISC --> AGENTS
  AGENTS --> SOURCES[Authorized source adapters]
  AGENTS --> APPROVAL[Human approval inbox]
  APPROVAL --> ACTIONS[Approved publish / message / apply / RSVP]
  ID --> PRIVATE[(Private user data store)]
  REL --> PRIVATE
  DISC --> PRIVATE
  ACTIONS --> AUDIT[Action audit and provenance]
~~~

This is a logical target architecture, not a deployed service topology.

## Data boundaries
- Private: profile details, contact records, journal, photos, location preferences, application notes, private conversations.
- Internal: fit scores, research notes, relationship suggestions, draft content, recommendations.
- Public: only explicitly approved posts, portfolio material, public projects, and public profile fields.

Records retain source/provenance and freshness where applicable. Personal data must not be committed to this public repository. Public schemas and synthetic fixtures are acceptable.

## Agent roles
Identity Steward, Brand Strategist, Content Editor, Career Opportunity Analyst, Relationship Researcher, Community Discovery Agent, and Privacy Reviewer. Roles are provider-neutral and do not imply unsupported provider integrations.

## Human approval boundary
Require explicit approval for publishing, connection requests, messages, job applications, RSVP/registration/payment, photo sharing, calendar sharing, private-data export, and deletion. Approval must show the exact payload, destination, source evidence, and consequences.

## Integration principles
Use official APIs and user-authorized connectors first. Where unavailable, use manual import/export or user-assisted browser workflows. Do not bypass platform controls, scrape restricted profiles, or store credentials in the pack.

## Non-goals
- Mass-posting or mass-messaging bots.
- Fake engagement, relationships, or fabricated achievements.
- A public database of contacts or personal journal.
- Autonomous applications or event purchases.
- A competing general-purpose agent runtime.
- A runtime application deployed from this template repository.

## Implementation boundary
This repository owns the reusable pack, schemas, skills, prompts, and workflows. A future private runtime owns accounts, personal records, connector tokens, queues, dashboards, and audit data. Reuse the existing AI platform agent runtime and approval contracts.
