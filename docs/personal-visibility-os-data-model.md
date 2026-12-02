# Personal Visibility OS — data model

Conceptual model for a future private runtime. It does not authorize storing personal records in this public repository.

| Entity | Key fields | Data class | Owner |
|---|---|---|---|
| IdentityProfile | positioning, skills, target roles, interests | Private | User |
| ChannelPreference | channel, purpose, cadence, consent | Private | User |
| ContentProposal | draft, source refs, claim evidence, review state | Internal | User approval |
| Publication | URL, channel, timestamp, metrics | Public metadata | User |
| Contact | display name, relationship type, consent, source | Private | User |
| Interaction | date, context, follow-up, notes | Private | User |
| CareerOpportunity | role, company, location, compensation confidence, fit, source | Internal | User |
| Application | role, status, CV version, interview events | Private | User |
| Community | name, topic, source, membership URL | Internal/Public | Source-backed |
| Event | organizer, date, location, cost, verification | Internal | Source-backed |
| Experience | user-authored note, optional media refs, visibility | Private | User |
| VisibilityMetric | metric, period, value, source, confidence | Internal | Derived |

## Relationships
~~~mermaid
erDiagram
  IDENTITY_PROFILE ||--o{ CONTENT_PROPOSAL : owns
  CONTENT_PROPOSAL ||--o{ PUBLICATION : may_publish_as
  IDENTITY_PROFILE ||--o{ CONTACT : maintains
  CONTACT ||--o{ INTERACTION : has
  IDENTITY_PROFILE ||--o{ CAREER_OPPORTUNITY : evaluates
  CAREER_OPPORTUNITY ||--o| APPLICATION : may_create
  IDENTITY_PROFILE ||--o{ EVENT : discovers
  IDENTITY_PROFILE ||--o{ EXPERIENCE : records
  PUBLICATION ||--o{ VISIBILITY_METRIC : measures
~~~

## Data minimization
Do not store passwords, API tokens, passport/identity documents, sensitive demographic attributes, health details, precise home address, or private third-party details in this public repository. Keep connector credentials in a secret manager in the future runtime. Contacts must be user-provided or sourced from permitted public professional context; do not enrich or message them without consent.
