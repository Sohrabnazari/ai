# Career Intelligence — six-phase delivery plan

Career Intelligence is a private Global Brain capability distributed through this repository. This plan is deliberately separate from the platform's numbered template/Brain/Engineering OS phases.

## Phases

| Phase | Scope | Deliverables | Exit criteria | State |
|---|---|---|---|---|
| N1 | Foundation and privacy boundary | Architecture, private-data policy, career-intelligence skill and pack, blank templates, JSON schemas, registry and roadmap integration | Pack/skill/roadmap validators pass; no personal records in public Git | Draft PR |
| N2 | Private career knowledge base | Private record envelope, Brain type mapping, source/import workflow, evidence bank, resume/story templates, export contract | Owner-bound private scope; immutable/idempotent source ingest; reviewed claims; export/import round-trip and deletion tests | In progress (contracts) |
| N3 | Job discovery and AIHawk adapter | Job source registry, deduplication, import contract, fit-score adapter, platform compatibility/evidence tracking | Jobs are traceable to source URLs; no unattended submissions; receipts are verified | Planned |
| N4 | LinkedIn brand and content | Story-bank interview workflow, profile optimizer, technical content calendar, post/comment/reply drafts | Profile and content changes remain draft-first and user-approved | Planned |
| N5 | Evaluation and application preparation | Job scorecards, gap analysis, role-specific CV/cover letter/message generation, human approval packet | Every claim traces to profile evidence; each application pins document versions | Planned |
| N6 | Career CRM and feedback analytics | Application pipeline, contacts, follow-ups, interview history, outcome taxonomy, market/role/document analytics | Stage metrics have denominators; feedback updates evidence; user can export/delete records | Planned |

## Dependency flow

~~~mermaid
flowchart TD
  N1[N1 Foundation] --> N2[N2 Private career knowledge]
  N2 --> N3[N3 Job discovery / AIHawk]
  N2 --> N4[N4 LinkedIn positioning]
  N3 --> N5[N5 Evaluation and tailored applications]
  N4 --> N5
  N5 --> N6[N6 CRM and analytics]
~~~

N3 and N4 may run in parallel after N2. N5 requires both a reliable evidence bank and at least one discovery/content input. N6 follows the application lifecycle.

## Current Career Intelligence progress

~~~mermaid
xychart-beta
  title "Career Intelligence phases by delivery state"
  x-axis ["Draft PR", "In progress", "Planned"]
  y-axis "Phases" 0 --> 6
  bar [1, 1, 4]
~~~

- Total phases: **6**.
- N1 foundation: implemented in this branch; awaiting review and merge.
- N2 private Brain contracts, provenance mapping, templates, and validator: in progress in this review branch; private runtime/export execution is not implemented.
- N3–N6: planned.
- **2/6 phases (33.3%) have implementation work in review branches** (N1 foundation and N2 contract slice). This is a phase-activity count, not effort-weighted completion.
- **Runtime completion: 0/6 phases.** No private database, encrypted storage deployment, parser, export executor, or production integration is claimed.
- The end-to-end career workflow is not production-ready until N2 runtime acceptance and N3–N6 are implemented and tested with private data and approved integrations.

## Acceptance principles

- Private career data never enters this public repository.
- Every resume/interview claim is traceable to an evidence-backed achievement.
- Job-fit scores expose weights, evidence, hard constraints, and unknowns.
- AIHawk and LinkedIn Skills are optional replaceable integrations.
- Submission, messaging, profile edits, and publishing require explicit approval.
- Application analytics report sample size and denominator; no unsupported causal conclusions.


## N2 contract implementation in this review branch

- Reuses existing Global Brain source records, immutable ingestion events/receipts, provenance, and private-scope controls.
- Adds career-specific private record envelopes and evidence-linked resume variant contracts.
- Adds a private Career Brain layout, interview story bank, and resume variant templates.
- Defines import, review, version, export, and deletion workflows.
- Adds synthetic fixtures and privacy-focused contract validation.

The PR delivers reusable contracts and templates only. N2's runtime exit criteria remain open.
