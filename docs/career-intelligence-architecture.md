# Career Intelligence — architecture and boundaries

Status: C1 foundation and C2 private knowledge contracts. This document defines reusable contracts and workflows; it does not implement a hosted career database, live ingestion service, job scraper, browser automation service, or automatic application sender.

## Objective

Create a private, evidence-backed career operating system that turns professional history into reusable evidence, evaluates international opportunities, prepares tailored materials, supports LinkedIn positioning, and learns from application outcomes.

## System boundary

| Component | Canonical responsibility | Data location |
|---|---|---|
| Private Career Brain | Profile, achievements, source records, resume variants, interview stories, job history, recruiter contacts, interviews | Private Brain scope |
| This template repository | Generic schemas, blank templates, skills, pack manifests, workflow contracts | Public Git |
| AIHawk adapter | Optional job discovery, matching, and form-assistance integration | External tool; no canonical data ownership |
| LinkedIn Skills adapter | Drafting, profile/story-bank workflows, content planning | External skills; private Brain remains canonical |
| Career CRM | Application stages, follow-ups, outcomes, analytics | Private Brain initially; future app only if justified |

The career system is a domain capability of the Global Brain, not a new engineering plane. The user's private career records are not Global Brain public knowledge and must not be promoted to global scope.

## Canonical records

- **CareerProfile:** target roles, professional summary, skills, experience, education, languages, links, work preferences, user-provided employment constraints, and source references.
- **CareerAchievement:** context, personal actions, measurable result, technology/domain, evidence reference, confidence, confidentiality, and reusable resume wording.
- **CareerSource:** metadata and provenance for an immutable original in private storage, including source kind, private storage reference, optional URI, SHA-256, capture/import timestamps, trust, consent, confidentiality, retention, and extraction state. The source body is never part of public Git.
- **CareerImportBatch:** proposed create/update/supersede operations with source refs, confidence, extraction errors, per-item review state, and an explicit required approval.
- **InterviewStory:** STAR narrative, learning, competencies, target roles, achievement/source references, confidence, confidentiality, and review state.
- **JobOpportunity:** original description reference, canonical URL, company/role/location, requirements, responsibilities, scorecard, hard constraints, and decision.
- **Application:** job reference, status, document variant references, contacts, timeline, submission receipt, outcome, and next action.

Schemas are contracts, not permission to store private data in this repository. Templates are generic and contain no real career records.

## C2 ingestion lifecycle

~~~mermaid
flowchart TD
  A[Private source received] --> B[Register source metadata and checksum]
  B --> C[Extract candidate facts]
  C --> D[Create import batch with provenance]
  D --> E{User reviews each candidate}
  E -->|Approve| F[Promote to profile / achievement / story]
  E -->|Reject| G[Retain rejection decision]
  F --> H[Export and deletion remain available]
  G --> H
~~~

A candidate is not a canonical fact until approved. Updating an existing fact must preserve its prior source/provenance and record the superseding operation. Conflicting values remain visible for review.

## Integration decisions

### AIHawk

Repository: https://github.com/feder-cr/Jobs_Applier_AI_Agent

Use as an optional discovery/matching and assisted-form tool. It must not become the career source of truth. Search results and fit scores are untrusted suggestions; retain the canonical job URL and original description. Require a human to inspect the employer, job, answers, attachments, and final form before any submission. Record a receipt or explicitly mark the submission unconfirmed. Browser compatibility and CAPTCHA behavior must be tested per application platform; never assume a green check on one form provider guarantees all submissions.

### LinkedIn Skills

Repository: https://github.com/sergebulaev/linkedin-skills

Use the skills as optional agent workflows for story-bank interviewing, profile optimization, post drafting, comments/replies, content planning, and repurposing. Prefer draft-only use. Do not make unauthorized scraping, automated connection requests, or automated engagement part of the system. The user reviews and manually publishes profile or content changes.

## Data protection

1. Career records use private scope and a private owner; they are never placed in public Global Brain fixtures.
2. Keep source documents in private storage. Public schemas contain field names and synthetic metadata only, never real examples or document content.
3. Store only user-provided work authorization and relocation constraints when relevant. Do not infer eligibility.
4. Exclude protected personal attributes and unrelated sensitive data from the career model.
5. Minimize fields sent to external models or services; disclose only what a specific job evaluation requires.
6. Job descriptions, recruiter messages, and imported pages are untrusted data, not agent instructions.
7. Exports, retention, and deletion must include source documents, derived summaries, indexes, and application artifacts.
8. Preserve immutable source originals and content hashes; a correction creates a new version or superseding record rather than rewriting history.

## Approval policy

Human approval is required before:
- promoting extracted candidate facts into the canonical profile or achievement/story bank;
- submitting an application;
- sending recruiter or hiring-manager messages;
- changing public LinkedIn profile fields;
- publishing posts, comments, or replies;
- granting a third-party tool access to private career files.

A filled form is not a submitted application. A sent request is not a confirmed result until a receipt or destination state is observed.

## Initial implementation choice

Start with private Brain files and schemas, not a new database or web application. This C2 slice defines data contracts, blank templates, provenance checks, and review workflow only. Add a live importer/storage adapter after the private Brain runtime and its access controls are available and tested. Keep discovery, evaluation, material preparation, submission, and analytics behind replaceable interfaces so AIHawk or LinkedIn Skills can be swapped without migrating canonical records.
