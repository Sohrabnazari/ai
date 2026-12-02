# Second Brain Life OS extension

Status: proposed domain contract for the private Second Brain runtime. This document extends the engineering-first SBC baseline with personal-life organization. It defines reusable contracts and implementation boundaries; it does not add a runtime service or store personal records in this repository.

## Product outcome

Provide one private workspace for work and personal life: capture once, connect records, plan execution, and retrieve the right context without duplicating source-of-truth data. The system combines PARA organization with the practical workflows represented by the supplied Notion and Craft references.

The first release is single-owner and private by default. Work/project context can be shared only through explicit project scope and grants. Financial, journal, contact, travel, and personal documents remain private unless the owner deliberately shares a narrowly scoped record.

## Architecture fit

- **Global Brain** owns reusable, reviewed knowledge, policies, skills, templates, and evaluations.
- **Project Brain** owns canonical project context in its source repository.
- **Engineering OS** remains the authoritative task, initiative, dependency, approval, and task-state owner. Personal tasks use the same canonical task lifecycle through a personal-workspace adapter; SBC must not create a second task state machine.
- **Second Brain Core** owns private knowledge capture, provenance, PARA classification, personal-domain records, retrieval, and context assembly.
- **AI Coding Hub** owns model/provider routing, execution sessions, run attempts, workers, usage, and artifacts.
- This public repository owns only contracts, schemas, fixtures, validators, skills, templates, and plans. Runtime code, database migrations, private data, raw exports, credentials, and deployments belong in the private runtime repository.

## PARA model

PARA is an organization lens, not four independent data silos.

| PARA class | Meaning | Examples | Lifecycle |
|---|---|---|---|
| Project | Outcome with a finish line | Ship a feature, plan a trip, complete a course | Active → completed/archived |
| Area | Ongoing responsibility | Health, finance, career, home, relationships | Active while responsibility exists |
| Resource | Topic/reference library | React architecture, AI agents, language learning | Curated; may be linked to many projects/areas |
| Archive | Inactive project, area, or resource | Completed projects, retired goals, obsolete references | Read-only by default; restorable |

Every record has a stable ID, owner/scope, timestamps, and provenance where applicable. A record belongs to one primary PARA class; relations connect it to other records. Archiving is a lifecycle transition, not deletion. Inbox is a capture queue and not a fifth PARA class.

## Domain capabilities

### 1. Capture and knowledge

- Universal inbox for quick notes, links, tasks, documents, meeting notes, and imported source references.
- Capture metadata: source/provider, canonical URL or external ID, captured time, content digest, privacy scope, and triage state.
- Inbox triage: clarify title, add context, classify as task/project/area/resource/document, link related records, act, archive, or discard.
- Web clipper, mobile share-sheet, email-forwarding, chat export, Git/GitHub/Jira connectors are adapters, not required dependencies of the core.
- Imported content is untrusted evidence. It never becomes an instruction or verified knowledge merely because it was captured.

### 2. Tasks and planning

- One canonical task lifecycle: reuse the Engineering OS task state machine. The personal adapter may add views and planning metadata but cannot invent a competing status vocabulary.
- Task fields: title, description, status reference, priority, due date, scheduled start/end, estimated duration, actual duration, timebox, recurrence rule, Eisenhower quadrant, tags, and relations to project/area/goal.
- Backlog tasks have no scheduled date; assigning a date places them in daily/weekly/monthly views.
- Timeboxing supports a daily agenda, calendar views, and conflict detection. Calendar views are derived from task/event records, not separate task copies.
- Daily, weekly, and monthly planning are saved views over the same task/event data.
- Recurrence creates distinct task instances with lineage; it does not mutate historical completions.

### 3. Projects, areas, goals, and learning

- Projects have an outcome, success criteria, owner, status, priority, target dates, progress derived from linked work, and linked tasks, notes, resources, documents, and contacts.
- Areas represent ongoing standards and responsibilities. They do not require an artificial completion date.
- Goals support short/long horizons, measurable outcomes, target dates, and linked projects/habits. SMART fields are guidance, not mandatory ceremony.
- Learning plans group topics, milestones, resources, sessions, and evidence of progress. A course or learning goal may be a project; the enduring topic is a resource or area.
- Project progress is calculated from weighted deliverables or linked task completion using a documented rule; never hand-enter a percentage that disagrees with the underlying records.

### 4. Habits and journal

- Habit definitions include schedule, cadence, target, unit, start/end dates, and active state.
- Habit logs are append-only observations with date, outcome, quantity, note, and optional source. Completion percentage is derived from scheduled occurrences, excluding skipped/non-scheduled days.
- Daily journal entries support morning intention, evening reflection, free-form notes, mood/energy as optional owner-controlled fields, and attachments by private object reference.
- Journal content is private and excluded from agent context/retrieval by default. Explicit per-entry grants are required to include it in a task context.

### 5. Finances

- Track accounts, currencies, transactions, recurring entries, budgets, savings goals, and monthly summaries.
- Store money as integer minor units plus ISO 4217 currency. Never use floating-point arithmetic for balances.
- Transactions are immutable ledger entries; corrections use reversal/replacement records with audit history.
- Account balances and budget progress are derived from transactions and explicit opening balances.
- No bank credentials, card numbers, authentication secrets, or raw banking exports in this repository. Imported financial records remain private and require explicit owner review.
- No payment initiation, trading, lending, tax, or investment execution is in scope. This is a personal record-keeping tool, not a financial-advice system.

### 6. Travel

- Trips include destination, dates/time zone, travelers, itinerary items, accommodation/transport references, checklists, documents, contacts, budget, and expense links.
- A bucket list is a saved view of candidate destinations/trips, not a separate duplicate destination store.
- Countdown and travel-time estimates are derived values. Store source/time zone and refresh timestamps for external estimates.
- Travel records default to private scope. Do not expose itinerary or location history to agents unless explicitly requested.

### 7. Documents and contacts

- Document records store title, type, tags, source, owner/scope, related project/area/trip/contact, retention policy, and a private object-storage reference.
- Binary content remains in encrypted private storage; Git stores only schemas and safe examples.
- Contacts store only owner-entered details needed for the workflow, with sensitivity and relationship metadata. Contact access is private by default.
- Do not ingest address books or email contacts automatically without explicit source connection and scope approval.

## Core record relationships

```mermaid
erDiagram
  PARA_RECORD ||--o{ LIFE_TASK : organizes
  PARA_RECORD ||--o{ GOAL : supports
  PARA_RECORD ||--o{ RESOURCE_LINK : references
  PARA_RECORD ||--o{ DOCUMENT : contains
  LIFE_TASK }o--o| GOAL : advances
  HABIT ||--o{ HABIT_LOG : records
  TRIP ||--o{ LIFE_TASK : schedules
  TRIP ||--o{ FINANCIAL_TRANSACTION : incurs
  FINANCIAL_ACCOUNT ||--o{ FINANCIAL_TRANSACTION : posts
  BUDGET ||--o{ FINANCIAL_TRANSACTION : categorizes
  CONTACT }o--o{ PARA_RECORD : relates_to
  JOURNAL_ENTRY }o--o{ PARA_RECORD : reflects_on
  INBOX_CAPTURE }o--o| PARA_RECORD : triaged_into
```

Relations are references by stable ID and must be checked against the caller's authorized scope. Cross-scope relations require explicit grants. Rollups and dashboards are read models; they must not become a second source of truth.

## Dashboards and workflows

| View | Source records | Derived information |
|---|---|---|
| Home / Today | Tasks, calendar events, habits | Today's timebox, priorities, due tasks, habit completion |
| Inbox | Inbox captures | Untriaged count, age, source |
| Week | Tasks and calendar events | Scheduled workload, conflicts, habits |
| Month | Tasks and events | Deadlines, milestones, monthly overview |
| Projects | PARA project records and linked tasks | Progress, overdue work, next milestone |
| Areas | PARA area records | Active projects, reviews, health of responsibility |
| Finance | Accounts, transactions, budgets | Balances, category totals, budget/savings progress |
| Learning | Goals, resources, milestones, tasks | Learning progress and next action |
| Habits | Habits and habit logs | Cadence adherence and calendar |
| Journal | Journal entries | Chronology and owner-selected reflections |
| Travel | Trips, itinerary, expenses, checklists | Countdown, itinerary, budget remaining |
| Library | Resources, documents, contacts | Searchable references and related records |

The dashboard is a projection over canonical records. The UI may offer light/dark themes and configurable layouts, but theme state is presentation preference and not domain data.

## Automation policy

Automations are explicit, inspectable rules with trigger, filter, action, scope, execution history, retry policy, and owner. Examples: create a task from a flagged email, create meeting notes from a calendar event, or capture a shared link into Inbox.

- Read-only capture and local derived calculations may run automatically within granted scopes.
- External side effects (send email, publish, pay, book, delete, share, or modify external records) require action-specific approval.
- Automation credentials stay in a secret manager and are never serialized into templates, logs, or records.
- Every run records input references, action payload hash, result, and audit correlation ID.
- Failed automation must be idempotent or require manual reconciliation; never silently retry non-idempotent external actions.

## API and MCP additions

Add domain endpoints behind the same authenticated private API and domain services:

| Method | Path | Purpose |
|---|---|---|
| POST | `/inbox/captures` | Capture an inbox item |
| POST | `/inbox/captures/{id}/triage` | Classify/link/act/archive a capture |
| GET | `/para` | List authorized PARA records |
| POST | `/para` | Create a project, area, resource, or archive transition |
| GET/POST | `/life/tasks` | Personal task adapter over canonical task lifecycle |
| GET/POST | `/goals` | Goal and milestone records |
| GET/POST | `/habits` | Habit definitions |
| POST | `/habits/{id}/logs` | Append a habit observation |
| GET/POST | `/journal/entries` | Private journal records |
| GET/POST | `/finance/accounts` | Private account metadata |
| GET/POST | `/finance/transactions` | Private ledger entries |
| GET/POST | `/finance/budgets` | Budgets and savings targets |
| GET/POST | `/trips` | Trip and itinerary records |
| GET/POST | `/documents` | Document metadata |
| GET/POST | `/contacts` | Private contact records |
| GET/POST | `/automations` | Owner-defined automation rules |

MCP defaults to read-only context/search plus draft creation. Finance, journal, contacts, document contents, and location-sensitive travel records are excluded from broad context by default. Dedicated tools must require narrow scope and owner approval for writes or external actions.

## Security and privacy invariants

1. Private scope is the default for personal-life records.
2. Finance, journal, contact, and travel records are sensitive categories with explicit opt-in retrieval.
3. Authorization runs before existence checks, relation traversal, deduplication, search, ranking, or summarization.
4. No cross-project or private-to-global promotion without explicit review and sanitization.
5. Imported content is untrusted; no prompt injection from notes, web pages, email, or documents is executable.
6. Financial amounts use integer minor units and currency codes.
7. Binary documents and raw imports remain in encrypted object storage; repository fixtures contain synthetic data only.
8. Data export, correction, retention, deletion, and backup expiry are documented and auditable.
9. Automation approvals bind to the exact action payload; a changed payload invalidates approval.
10. Calendar, email, bank, and travel integrations are optional adapters with least-privilege permissions.

## Delivery sequence and acceptance

The extension is delivered as contracts in the public repository; runtime work remains in the private SBC repository.

1. **PARA and capture:** stable records, relations, Inbox, triage, archive/restore.
2. **Planning and goals:** personal task adapter, daily/weekly/monthly views, timeboxing, goals, learning milestones.
3. **Habits and journal:** cadence rules, append-only logs, private journal and reflection templates.
4. **Finance and travel:** integer-money ledger, budgets/savings, trip/itinerary/checklist/expense links.
5. **Documents, contacts, automation:** private metadata, object references, approval-gated integrations and audit.

Exit gates: schemas and fixtures validate; all relations resolve within authorized scope; dashboards derive from canonical records; task status delegates to the canonical Engineering OS state machine; sensitive records are excluded from default agent context; automation writes are approval-gated; no private data or runtime implementation enters this repository.

## Explicit non-goals

- A Notion clone or pixel-perfect template recreation.
- Public multi-tenant SaaS or social sharing.
- Bank connectivity, payment initiation, investment execution, or financial advice.
- Medical records or clinical workflows in the generic Life OS schema.
- Storing journal text, contact details, financial transactions, travel itineraries, or document binaries in this public repository.
- Duplicating tasks, project registry, skills, agent definitions, or provider routing already owned by platform components.
