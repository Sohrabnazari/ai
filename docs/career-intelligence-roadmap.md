# Career Intelligence — six-phase delivery plan

Career Intelligence is a private Global Brain capability distributed through this repository. This plan is deliberately separate from the platform's numbered template/Brain/Engineering OS phases.

## Phases

| Phase | Scope | Deliverables | Exit criteria | State |
|---|---|---|---|---|
| C1 | Foundation and privacy boundary | Architecture, private-data policy, career-intelligence skill and pack, blank templates, JSON schemas, registry and roadmap integration | Pack/skill/roadmap validators pass; no personal records in public Git | Implemented in review PR #44 |
| C2 | Private career knowledge base | Profile provenance, immutable source metadata, source checksums, achievement evidence, STAR interview stories, reviewed import batches, blank templates and validation | Private runtime enforces scope; imported facts require user approval; source refs resolve; export/deletion covers originals and derivatives | In progress — contract/template layer in this PR |
| C3 | Job discovery and AIHawk adapter | Job source registry, deduplication, import contract, fit-score adapter, platform compatibility/evidence tracking | Jobs are traceable to source URLs; no unattended submissions; receipts are verified | Planned |
| C4 | LinkedIn brand and content | Story-bank interview workflow, profile optimizer, technical content calendar, post/comment/reply drafts | Profile and content changes remain draft-first and user-approved | Planned |
| C5 | Evaluation and application preparation | Job scorecards, gap analysis, role-specific CV/cover letter/message generation, human approval packet | Every claim traces to profile evidence; each application pins document versions | Planned |
| C6 | Career CRM and feedback analytics | Application pipeline, contacts, follow-ups, interview history, outcome taxonomy, market/role/document analytics | Stage metrics have denominators; feedback updates evidence; user can export/delete records | Planned |

## Dependency flow

~~~mermaid
flowchart TD
  C1[C1 Foundation] --> C2[C2 Private career knowledge]
  C2 --> C3[C3 Job discovery / AIHawk]
  C2 --> C4[C4 LinkedIn positioning]
  C3 --> C5[C5 Evaluation and tailored applications]
  C4 --> C5
  C5 --> C6[C6 CRM and analytics]
~~~

C3 and C4 may run in parallel after C2. C5 requires both a reliable evidence bank and at least one discovery/content input. C6 follows the application lifecycle.

## Current Career Intelligence progress

~~~mermaid
xychart-beta
  title "Career Intelligence phase implementation status"
  x-axis ["Implemented in review", "In progress", "Planned"]
  y-axis "Phases" 0 --> 6
  bar [1, 1, 4]
~~~

- Total phases: **6**.
- C1: implementation present in draft PR #44; awaiting review and merge.
- C2: contract/template implementation in progress in this PR; private runtime ingestion, access enforcement, and export/delete execution are not implemented here.
- C3–C6: planned.
- **Fully implemented in review branches: 1/6 (16.7%). Work started: 2/6 (33.3%).**
- These are phase-count indicators, not effort-weighted completion or production-readiness percentages. The end-to-end career workflow is not production-ready until the remaining runtime and integration exit criteria are implemented and verified.

## C2 deliverables in this PR

- Three new contracts: CareerSource, CareerInterviewStory, and CareerImportBatch.
- Profile-level and experience/education source-reference support.
- Three synthetic, blank pack templates for source metadata, interview stories, and import batches.
- Validator expansion to seven schemas and seven fixtures/templates, including basic source-reference integrity checks.
- Review-first ingestion workflow and explicit private-storage boundary.
- Carries forward the non-mobile engineering career pathway and its private planning template from the superseded growth-plan PR branch.

## Acceptance principles

- Private career data never enters this public repository.
- Every resume/interview claim is traceable to an evidence-backed achievement/source.
- Job-fit scores expose weights, evidence, hard constraints, and unknowns.
- AIHawk and LinkedIn Skills are optional replaceable integrations.
- Source promotion, submission, messaging, profile edits, and publishing require explicit approval.
- Application analytics report sample size and denominator; no unsupported causal conclusions.
