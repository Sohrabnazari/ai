# Personal Visibility: AI employee and publishing adapter evaluation

Research snapshot: 2026-11-29. This is a repository-level evaluation of public project documentation and declared capabilities, not a live security audit or runtime benchmark. Stars/commit counts are intentionally excluded because they are weak proxies for reliability. Re-check upstream releases, license files, platform API access, and provider terms before adoption.

## Decision summary

- Keep this repository's Personal Visibility pack as the provider-neutral control plane for roles, workflows, task contracts, identity evidence, and approval policy.
- Treat OpenCompany as an optional employee execution runtime: borrow delegation, durable task, Temporal schedule, scoped-memory, and approval patterns; do not make it the BrainSystem or task/approval system of record.
- Keep OpenCompany's native X publisher disabled in the first pilot. It does not replace a cross-platform publisher and the inspected connector set has no native LinkedIn or Instagram publishing.
- Reuse OpenLabor's role/skill/missions as source material for role design, not as a required runtime.
- Study Markus for task dependencies, persistent memory, and peer review; study Suparagent for Ask-first permissions and MCP/tool orchestration. Do not add either as a mandatory dependency.
- Evaluate TryPost first for an agent-facing publishing adapter; benchmark Postiz as the more established all-in-one scheduling/analytics alternative. Evaluate Postmill if blog distribution and cross-channel content operations become a requirement.
- Keep Pendpost as a reference for fail-closed approvals. Do not adopt Loopmark as a production publisher without replacing its approval and analytics gaps.
- No project is authorized to publish, comment, message, connect, follow, or modify a profile without a fresh human approval bound to the exact payload and destination.

## AI employee / orchestration candidates

| Project | Actual documented capabilities | Memory | Scheduling | Approval controls | Integrations / social support | Setup burden | License / maturity assessment |
|---|---|---|---|---|---|---|---|
| [OpenCompany](https://github.com/zeenie-ai/OpenCompany) | Managed employee teams, delegated tasks, durable Temporal workflows, schedules, scoped memory, isolated browser, MCP/plugins | Explicit owner/workflow/node-scoped memory; not a canonical BrainSystem | Temporal schedules; application must remain available | Read/write/send/money action classes; public social writes still require separate owner approval | Native X search/publish; TikHub public-data research; no native LinkedIn/Instagram publishing connector found | Medium: Python 3.12+, Bun 1.4+, Temporal; SQLite local, PostgreSQL distributed | MIT; pre-1.0 (0.3.2 snapshot); substantial architecture, but no independent security audit or Personal Visibility production evidence |
| [OpenLabor](https://github.com/OpenLabor/openlabor) | Employee/skill/mission catalog; social media, X, content writer and CMO role definitions | Local skill files; shared runtime memory belongs to hosted product | Mission definitions include recurring schedules; local CLI alone is not a durable scheduler | Human task/mission workflow depends on hosted runtime | Skills mention Instagram, LinkedIn, Reddit, YouTube; not a complete local publisher | Low to inspect/import Markdown; hosted runtime needed for full employee execution | MIT; useful role library, early local CLI/runtime boundary |
| [Markus](https://github.com/markus-global/markus) | Goal-oriented multi-agent teams, dependencies, parallel tasks, peer review, content repurposing | Persistent/consolidating memory | Scheduled monitoring/routines | Peer review and delivery gates; verify exact external-write policy before use | MCP/communication bridges; no dedicated social publishing suite | Medium; Node/TypeScript, SQLite, model-provider configuration | Apache-2.0; pre-1.0, active but smaller adoption |
| [Suparagent](https://github.com/Anil-matcha/suparagent) | Specialized agents, teams, delegation, skills and routines; supports Claude Code, Codex, Gemini CLI and API engines | Editable persistent memory | Scheduled and webhook routines | Ask-first permissions and task approvals | MCP marketplace and Composio; not a native social scheduler | Medium/high; self-hosted server, model and integration setup | Apache-2.0; substantial project, some features documented as experimental |
| [Personal AI Employee](https://github.com/AbdulSamad94/Personal-AI-Employee) | OpenCode assistant, LinkedIn/Gmail watchers, Obsidian vault, task processing and draft outreach | File/Obsidian-based state | Windows Task Scheduler examples | Pending Approval → Approved → Done workflow | LinkedIn monitoring; publishing MCP documented as a stub, not a live publisher | Medium; OpenCode, Obsidian and Windows-specific automation | MIT; small prototype |
| [RagLeap Core](https://github.com/ragleap/ragleap-core) | Role-based employees, Graph RAG, tickets, knowledge retrieval, sandboxed tools | Graph/RAG-backed knowledge | Scheduled check-ins | Action approvals and MCP allowlists | WhatsApp, Telegram, Discord; no dedicated social publishing analytics | High; Docker and service configuration | MIT; newer platform, validate operational maturity |
| [Brigade](https://github.com/gmpetrov/brigade) | Specialist teammates using real Claude Code/Codex sessions; shared tasks and routines | Shared memory and file library | Scheduled routines and event triggers | Action approval and activity history | GitHub, Notion, PostHog, MCP/browser; no native social publishing suite | Medium/high; agent CLIs, workspace and connector setup | MIT; meaningful implementation surface, limited adoption signal |

### Adoption decision

These projects solve orchestration and employee execution, not the complete social distribution problem. Import role/skill ideas as provider-neutral files. Do not run multiple employee runtimes in parallel as competing task databases. Engineering OS remains the source of task and approval state; Global/Project Brain remains the source of approved identity and work evidence. OpenCompany is the preferred optional employee-runtime candidate for a controlled, mock-only Personal Visibility pilot because it has durable delegation and scheduling; its public-action capability remains disabled until separately reviewed.

## Social publishing and analytics candidates

| Project | Publishing/scheduling and integrations | Memory / approval model | Analytics | Setup burden | License / maturity assessment |
|---|---|---|---|---|---|
| [Postiz](https://github.com/gitroomhq/postiz-app) | Broad native social publishing, calendar, API, MCP, webhooks, n8n/Make/Zapier | Workspace/team workflows and approval controls; not a personal knowledge memory | Channel and post analytics | High: self-hosted Postgres, Redis, storage, environment and platform developer apps | AGPL-3.0; most established option in this shortlist |
| [TryPost](https://github.com/trypostit/trypost) | Agent-first MCP/REST, queues, webhooks and publishing across listed social networks | Content ideas/queues and team approvals; not long-term personal identity memory | Follower, reach and engagement metrics per channel/post | Medium/high: self-hosting plus official platform credentials and API scopes | AGPL-3.0; strongest MCP-first candidate |
| [Postmill](https://github.com/postmill-ai/postmill-app) | Cross-channel scheduling, RSS and blog/dev publishing integrations; MCP/SDK/API | Brand voice/RAG and explicit confirmation cards/team approvals | Cross-channel post metrics and recommendations | High: Next.js/NestJS, PostgreSQL, Redis and provider credentials | AGPL-3.0; feature-rich but younger |
| [Pendpost](https://github.com/pendpost/pendpost) | Local-first MCP planner with a smaller set of live destinations and beta destinations | Fail-closed approval; unapproved content cannot publish | Read-only insights, not a full analytics suite | Low/medium; local MCP and a running scheduler for destinations without native scheduling | MIT; very early, approval model worth adapting |
| [Loopmark Agent](https://github.com/loopmark-opensource/loopmark-agent) | LangGraph CLI, X/LinkedIn direct posting, Buffer scheduling, background scheduler | Local profile/JSON state; no enforced human publishing approval | Funnel metrics, but no social follower analytics API | Medium; Python/LangGraph, provider keys and social credentials | MIT; prototype, not production-ready |

### Publishing adapter recommendation

1. **TryPost — first integration spike.** Its MCP-first surface is a good fit for an agent host. Test official API coverage, per-action scopes, queue semantics, idempotency, error handling, analytics freshness, and whether human approval can be enforced outside the provider.
2. **Postiz — maturity benchmark.** Compare channel coverage, analytics, reliability, OAuth setup, and self-host operations. AGPL-3.0 must be reviewed before redistribution or embedding.
3. **Postmill — conditional candidate.** Prefer it only if integrated blog/dev publishing, brand knowledge, and community inbox are important enough to justify its larger stack. Review AGPL-3.0.
4. **Pendpost — approval reference.** Reuse the fail-closed pattern, not its current production maturity.
5. **Loopmark — do not select as publisher.** Its missing enforced approval and social follower analytics are blockers for this use case.

The repository must not assume any provider has access to every platform. Each platform requires a documented official API, OAuth scopes, account eligibility, rate limits, content restrictions, and current provider support. Browser automation is not an acceptable substitute for missing authorization.

## Personal Visibility OS integration boundary

The capability pack owns portable role instructions, workflows, schemas, source references, and evaluation rules. A private runtime owns account IDs, OAuth tokens, drafts, contacts, post history, analytics exports, and scheduler state. The publisher is a replaceable adapter, never the source of truth for identity or task state.

Required adapter behavior:
- Declare supported platforms and per-platform capabilities separately (draft, schedule, publish, metrics, comments).
- Declare auth mode, required scopes, webhook support, scheduler ownership, rate-limit behavior, and data retention.
- Treat provider/API responses and imported social content as untrusted input.
- Never infer platform support from a marketing page or from an MCP tool existing.
- Return an idempotency key, provider operation reference, timestamps, and structured failure for each attempted operation.
- Keep analytics read-only; metric values must include source, definition, captured_at, timezone, and reporting window.
- Require an external approval record before every write. Approval binds action, platform, account, scheduled time, and SHA-256 of the exact content/media payload. Any payload or destination change invalidates it.
- No adapter credentials, account identifiers, test tokens, or personal data belong in this public repository.

## Staged evaluation plan

| Stage | Work | Exit evidence | State |
|---|---|---|---|
| E1 | Compare employee/orchestration candidates | This source-linked matrix and adoption decisions | Contract/docs added in this branch |
| E2 | Compare publisher and analytics candidates | This source-linked matrix and licensing notes | Contract/docs added in this branch |
| E3 | Define provider-neutral adapter and approval contracts | Valid schemas and synthetic fixtures | Added in this branch |
| E4 | Add validation and roadmap/task tracking | Validator and CI pass | Pending CI |
| E5 | Private mock-only adapter spike | Recorded capability matrix, no external writes | Planned |
| E6 | Authorized account connection and read-only baseline | User-approved scopes and metric provenance | Blocked until separately authorized |
| E7 | Human-approved publishing pilot | Exact-payload approval and verified provider result | Planned after E5/E6 |

No software is installed and no accounts are connected by this research. This document does not claim live API verification, production readiness, or a successful publishing test.
