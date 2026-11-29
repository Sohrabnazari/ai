# Personal Visibility Agency Task Board

| ID | Task | Depends on | Status | Owner | Exit evidence |
|---|---|---|---|---|---|
| PV-01 | Review AI employee project landscape | — | completed | Researcher | Source-linked comparison |
| PV-02 | Evaluate AI Employees routines and social role | PV-01 | completed | Researcher | Role/routine adaptation |
| PV-03 | Evaluate OpenCompany runtime and social helper | PV-01 | completed | Researcher | Runtime adoption decision |
| PV-04 | Evaluate GitHub Squad team model | PV-01 | completed | Researcher | Team/governance adaptation |
| PV-05 | Evaluate YouTube Agency architecture and license | PV-01 | completed | Researcher | Architecture and license notes |
| PV-06 | Audit real social profiles and capture baseline | PV-01 | blocked | Strategist | Separately authorized account data |
| PV-07 | Approve positioning and audience | PV-06 | planned | Strategist | Approved positioning brief |
| PV-08 | Define content pillars and voice | PV-07 | planned | Strategist | Editorial guide |
| PV-09 | Build source-backed topic backlog | PV-08 | planned | Researcher | Ranked topic backlog |
| PV-10 | Produce and review first content batch | PV-09 | planned | Creator + Editor | Approved drafts |
| PV-11 | Configure authorized scheduling | PV-10 | planned | Analyst | Integration and approval test |
| PV-12 | Run 30-day measurement cycle | PV-11 | planned | Analyst | Comparable metrics and experiment report |
| PV-13 | Compare additional AI employee runtimes (OpenLabor, Markus, Suparagent, Personal AI Employee, RagLeap, Brigade) | PV-01 | completed | Researcher | Source-linked capability, memory, scheduling, approval and license matrix |
| PV-14 | Compare publishing/analytics adapters (TryPost, Postiz, Postmill, Pendpost, Loopmark) | PV-13 | completed | Researcher | Platform, setup, scheduling, analytics and license matrix |
| PV-15 | Define provider-neutral publishing adapter contract | PV-14 | completed | Architect | Adapter schema and synthetic fixture |
| PV-16 | Define exact-payload external action approval contract | PV-15 | completed | Architect | Approval schema and tamper-boundary fixture |
| PV-17 | Validate adapter and approval contracts in CI | PV-15, PV-16 | in_progress | Verifier | Validator and passing GitHub Actions run |
| PV-18 | Run mock-only adapter conformance spike | PV-17 | planned | Engineer | Deterministic tests with network writes disabled |
| PV-19 | Evaluate one provider against official platform APIs | PV-18 | planned | Engineer | Version-pinned capability evidence and scope matrix |
| PV-20 | Connect an account for read-only baseline | PV-19, PV-06 | blocked | Strategist | Separate explicit authorization and provenance-backed baseline |
| PV-21 | Run human-approved publishing pilot | PV-20, PV-11 | planned | Analyst | Exact-payload approvals, provider receipts and measured outcomes |

| PV-22 | Define OpenCompany employee-runtime adapter contract | PV-03, PV-17 | in_progress | Runtime Architect | Runtime capability schema, six-role mapping, task/result contract and security boundary |
| PV-23 | Run mock-only OpenCompany adapter conformance test | PV-22 | planned | Runtime Engineer | Delegation, idempotency, result normalization and denial-path evidence; no network writes |

Completed means repository research/contracts exist, not that a live account was operated. PV-06 and PV-20 are blocked until separately authorized account data is available. PV-17 is not complete until CI passes. PV-22 is contract-only; PV-23 is not started. Task state in a deployment remains owned by Engineering OS.
