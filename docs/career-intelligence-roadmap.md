# Career Intelligence — six-phase delivery plan

Career Intelligence is a private Global Brain capability distributed through this repository. This plan is deliberately separate from the platform's numbered template/Brain/Engineering OS phases.

## Phases

| Phase | Scope | Deliverables | Exit criteria | State |
|---|---|---|---|---|
| C1 | Foundation and privacy boundary | Architecture, private-data policy, career-intelligence skill and pack, blank templates, JSON schemas, registry and roadmap integration | Pack/skill/roadmap validators pass; no personal records in public Git | Draft PR |
| C2 | Private career knowledge base | Profile, achievement bank, source provenance, resume variants, interview story bank, import/update workflow | User-approved facts have evidence/source refs; private scope enforced; export works | Planned |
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
  title "Career Intelligence phases by delivery state"
  x-axis ["Draft PR", "Planned"]
  y-axis "Phases" 0 --> 6
  bar [1, 5]
~~~

- Total phases: **6**.
- C1 foundation: implemented in this branch; awaiting review and merge.
- C2–C6: planned; not implemented.
- Milestone progress: **1/6 phases (16.7%) has implementation in the review branch**. This is a phase-count indicator, not effort-weighted completion.
- The end-to-end career workflow is not production-ready until C2–C6 are implemented and tested with private data and approved integrations.

## Acceptance principles

- Private career data never enters this public repository.
- Every resume/interview claim is traceable to an evidence-backed achievement.
- Job-fit scores expose weights, evidence, hard constraints, and unknowns.
- AIHawk and LinkedIn Skills are optional replaceable integrations.
- Submission, messaging, profile edits, and publishing require explicit approval.
- Application analytics report sample size and denominator; no unsupported causal conclusions.
