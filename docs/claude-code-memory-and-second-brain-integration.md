# Claude Code memory systems and Second Brain integration

**Status:** implementation-agent guidance; architecture mapping and staged adoption plan  
**Snapshot:** 2026-12-02  
**Scope:** Claude Code memory patterns from the supplied six-level video transcript, mapped onto the existing AI Native Software Engineering platform  
**Repository boundary:** documentation and implementation guidance only. This guide does not install plugins, add a memory database, enable hooks, ingest private conversations, or claim runtime capability.

## 1. Executive decision

Adopt the useful memory patterns from the video, but do **not** assemble six independent memory products.

The platform already has a canonical direction:

- Global Brain and Second Brain Core (SBC) own governed cross-source knowledge, provenance, scope, retrieval, and context assembly.
- Project repositories own project instructions, source documents, ADRs, and project-specific knowledge.
- Engineering OS owns tasks, decisions, approvals, and workflow state.
- AI Coding Hub and provider adapters own agent runs, model routing, usage, workers, and execution events.
- Provider-specific hooks and capture adapters are integration mechanisms, not sources of truth.

Use Claude Code's native instruction and memory facilities as a lightweight local context layer. Use structured Markdown and semantic retrieval as an on-ramp and local fallback. Treat verbatim conversation recall as a capture/archive capability. Treat research wikis as derived knowledge views. Use the existing private SBC design—not a new Open Brain deployment or Mem0 account—as the future cross-tool memory boundary.

**Recommended default:** implement the equivalent of the video's levels 1–3 as a provider adapter and retrieval capability over existing Brain contracts. Add level 4 only when exact historical conversation recall is a demonstrated requirement. Add level 5 only for curated research collections. Do not add a second cross-tool database for level 6.

This is an architectural mapping, not a claim that any of these runtime capabilities are currently deployed.

## 2. What problem memory solves

Every memory design answers two questions:

1. **Where is knowledge stored?** Examples include Markdown files, local session archives, relational records, object storage, full-text indexes, and vector indexes.
2. **How is the right knowledge retrieved at the right time?** Examples include always-loaded instructions, lifecycle-hook injection, explicit search, semantic retrieval, and context assembly.

The objective is not to maximize the amount of context loaded. It is to provide the smallest authorized, relevant, current, and source-backed context for the task.

Large always-loaded instruction files create context overhead and make important rules harder to distinguish. Summaries can omit exact wording and identifiers. Keyword-only search can miss semantically related notes. A vector index can return plausible but unauthorized or stale information unless scope, trust, and provenance are enforced independently.

The platform must therefore separate:

- Instructions: rules that govern agent behavior.
- Durable knowledge: reviewed facts, decisions, conventions, and reusable lessons.
- Session history: what happened during a particular interaction or run.
- Raw source archive: original transcripts, documents, and imported content.
- Search indexes: rebuildable lexical/vector representations.
- Context packages: task-specific, token-bounded projections of authorized knowledge.

Do not collapse these categories into a single `memory.md` file or one vector database.

## 3. Video levels mapped to the platform

The video's six levels are a maturity ladder for Claude Code. They are **not** the same numbering as the platform's five-level Second Brain maturity model in [AI Native Engineering Control Plane](ai-native-engineering-control-plane.md). Use the mapping below rather than renumbering existing platform milestones.

| Video level | Pattern described | Value | Platform mapping | Decision |
|---|---|---|---|---|
| 1 | Native `CLAUDE.md` plus Claude auto memory | Stable instructions and local observations across sessions | Existing provider instructions + Project Brain; auto memory is an adapter/cache | Adopt the principles; keep instructions concise |
| 2 | Structured Markdown memory, indexes, lifecycle hooks, consolidation | Better organization and reliable context discovery | Project Brain Markdown + existing hook/companion ownership + SBC ingestion | Adopt with strict scope and write governance |
| 3 | MemSearch-style semantic search over Markdown and daily notes | Finds relevant knowledge by meaning, not only exact words | Existing SBC B4 hybrid retrieval (PostgreSQL FTS + optional pgvector) | Adopt capability, not a parallel plugin-owned database |
| 4 | MemPalace-style verbatim conversation recall | Finds exact wording and past decisions | Session capture/archive adapter + immutable source records; AgentMemory compatibility work | Optional, subject to capture compatibility and privacy review |
| 5 | LLM Wiki / Obsidian Wiki, Recall, LightRAG | Synthesizes a connected research knowledge base | Research source ingestion, reviewed knowledge items, relationships and optional wiki projection | Optional research workflow, not operational memory |
| 6 | Open Brain / Mem0 shared memory across AI tools | One memory API for multiple agents and devices | Existing private SBC API/MCP/REST boundary and provider-neutral adapters | Reuse SBC; do not create another canonical store |

### 3.1 Level 1 — native instructions and local auto memory

Use the correct provider-native filename and inheritance rules. In this repository, `AGENTS.md` is the shared cross-provider instruction source and `CLAUDE.md` is a concise Claude entry point that references it. Keep project-specific instructions in the project repository. Do not copy a full company handbook, client list, architecture archive, or all project notes into every session.

Guidance:

- Keep the always-loaded instruction entry point short (target no more than approximately 200 lines; shorter is preferable).
- Put stable, actionable rules there: project identity, commands, safety boundaries, ownership rules, and links to deeper references.
- Load detailed standards, domain explanations, and procedures through skills or task-specific references only when needed.
- Treat Claude auto memory as provider-managed, local, and potentially disposable. It is not the canonical Brain and must not silently become a shared project knowledge store.
- Never assume Claude's auto-memory file layout, slash commands, or persistence behavior are stable across CLI versions. Verify against the pinned installed version and official documentation before implementation.

A local memory note may be useful evidence, but promotion into canonical project/global knowledge must follow the Brain lifecycle.

### 3.2 Level 2 — structured Markdown and lifecycle retrieval

The video demonstrates an index-and-reference pattern: a small memory index points to topic-specific files rather than embedding every note into the instruction file. It also describes hooks that load an index automatically and periodically consolidate duplicate, empty, or stale notes.

Apply the pattern without creating another ownership model:

- Keep canonical project instructions and ADRs in the project repository.
- Store reusable cross-project knowledge in the existing Global Brain, not a shared ad hoc folder.
- Store private personal facts only in the private Brain scope.
- Keep session notes and handoffs as session records; they are not automatically durable facts.
- Use stable IDs, source references, timestamps, trust state, and scope from the existing Brain contracts.
- Treat consolidation as a proposed revision with a diff and provenance. Never silently rewrite source records or auto-approve promoted knowledge.

A compact local index may be generated as a cache or projection. It must point to canonical records and must not introduce a second canonical copy.

### 3.3 Level 3 — semantic retrieval

The video's MemSearch pattern uses Markdown-first memory, semantic chunking, embeddings, and prompt-submit hooks to add a small number of relevant matches to a prompt. The useful capability is semantic recall, not the particular plugin or its storage implementation.

The platform already specifies a more complete retrieval path in [Second Brain Core retrieval and context contract](second-brain-retrieval-contract.md):

1. Authenticate the caller and resolve its authorized workspace/project.
2. Apply scope and trust filters before candidate lookup, search, ranking, or summarization.
3. Extract exact identifiers such as ticket IDs, file paths, symbols, versions, and commit SHAs.
4. Search lexical content; use vector search only when enabled and authorized.
5. Fuse candidates deterministically, apply bounded ranking, and assemble a token-budgeted context capsule.
6. Return stable knowledge/source IDs, provenance, trust state, freshness, and retrieval configuration version.

Do not add MemSearch's own database, embedding service, index lifecycle, or retrieval endpoint alongside SBC. A provider plugin can be evaluated as a replaceable adapter, but the canonical retrieval contract remains SBC.

Do not inject a fixed top-three result set blindly into every prompt. The number and content of retrieved items must depend on the task, authorization, confidence, freshness, token budget, and measured retrieval quality. For simple tasks, retrieve nothing.

### 3.4 Level 4 — verbatim conversation recall

The video describes MemPalace as a local RAG design that preserves conversation text verbatim and uses a symbolic index to locate relevant passages. It also mentions Claude-Mem as a different approach that captures and compresses activity into summaries, timelines, and observations.

These systems address a distinct requirement: **what exactly was said, and in which conversation?** They are not replacements for reviewed engineering decisions or durable knowledge.

Platform treatment:

- Preserve original conversation/session payloads in the private, access-controlled raw archive.
- Keep immutable source metadata, content hashes, capture time, provider, session reference, project scope, and retention policy.
- Use AgentMemory as the initial coding-agent capture/session adapter only where the exact pinned release exposes supported interfaces.
- Do not read or write undocumented plugin databases or internal SQLite tables.
- Generate searchable chunks/indexes as rebuildable derivatives; never treat embeddings or symbolic pointers as source content.
- Return source locators and exact excerpts. A summary is not evidence of verbatim wording.
- Make retention, deletion, export, and redaction behavior explicit before enabling broad capture.

MemPalace, Claude-Mem, and similar tools are candidates for a bounded compatibility/evaluation spike—not selected dependencies. Verify current licensing, supported hooks, data format, exportability, local/cloud behavior, maintenance, and benchmark methodology before recommending one. Claims in the video about benchmark leadership, retrieval latency, or lossless recall are unverified claims from the supplied transcript, not platform evidence.

### 3.5 Level 5 — research wiki and knowledge graph views

The video describes a source/wikification split: raw source documents are preserved in a read-only folder, while an AI-maintained Markdown wiki contains synthesized pages and cross-links. Obsidian can visualize links. Recall is a hosted alternative. LightRAG is presented as a heavier knowledge-graph retrieval system.

Use this only when there is a real research need to connect a collection of articles, videos, papers, podcasts, or reports over time.

Platform treatment:

- Preserve each imported source as an immutable source record with provenance and scope.
- Treat generated wiki pages, summaries, entities, and links as derived knowledge, not replacements for raw source.
- Keep source citations and the exact passages supporting every material claim.
- Mark generated synthesis as unreviewed until checked; do not silently promote it to global engineering policy.
- Use the existing relational entity/relationship model first. A dedicated graph database or LightRAG deployment requires measured evidence that the existing retrieval stack is insufficient.
- Keep research collections isolated by project/private/global scope.

Obsidian can be a local viewing/editing client for Markdown projections; it is not a new canonical database. A hosted product such as Recall introduces data residency, retention, export, access-control, pricing, and vendor dependency questions. Do not ingest private client or personal data into it without an explicit security decision.

### 3.6 Level 6 — cross-tool shared memory

The video presents Open Brain as a user-owned PostgreSQL/Supabase database exposed to multiple AI clients, and Mem0 as a managed cross-tool memory layer. This is the most relevant conceptual level for a future multi-agent platform, but the repository already has the correct architectural owner: private Second Brain Core.

Reuse:

- SBC as the canonical knowledge and retrieval service.
- Its authenticated REST/MCP interfaces as the shared access boundary.
- Existing provider adapters for Claude Code, Codex, Cursor, OpenCode, and future clients.
- Existing Global, Project, Private, and Session scopes.
- Existing ingestion receipts, provenance, review lifecycle, and retrieval context contract.

Do not create an additional `thoughts` table, Supabase project, MCP server, memory API, or Mem0 deployment as a second source of truth. If an external product is evaluated, it must either remain a replaceable adapter or be rejected in favor of SBC. It must not bypass SBC authorization and governance.

## 4. Canonical ownership and data flow

The following flow is the target. It reuses the existing platform boundaries; it is not a proposal for another service.

```mermaid
flowchart TD
  A["Claude Code / Codex / Cursor / OpenCode"] --> B["Provider-native instructions and lifecycle adapter"]
  B --> C["Local capture and durable outbox"]
  C --> D["Existing SBC ingestion API"]
  E["Project Markdown / ADRs / research sources"] --> D
  D --> F["Scope, sensitivity, provenance and idempotency checks"]
  F --> G["Immutable source records and ingestion receipts"]
  G --> H["Extraction and reviewed knowledge proposals"]
  H --> I["Canonical Global / Project / Private Brain"]
  I --> J["Lexical + optional vector indexes"]
  J --> K["Authorized hybrid retrieval"]
  K --> L["Token-budgeted context capsule"]
  L --> A
  G --> M["Verbatim archive / source locator"]
  I --> N["Optional wiki and relationship projections"]
```

### Ownership rules

| Data or behavior | Canonical owner | Local/provider role |
|---|---|---|
| Cross-project durable knowledge | Global Brain / SBC | Read authorized projection; submit proposals |
| Project-specific decisions and conventions | Project Brain / owning repository | Keep project sources and ADRs in their owning repository |
| Personal/private knowledge | Private Brain | Never expose to project agents by default |
| Current conversation and handoff | Session store / session contract | Provider adapter captures supported events |
| Original transcripts and imported documents | Private raw source archive | Capture/export adapter submits source references |
| Embeddings and search indexes | SBC derived-index layer | Cache only; rebuildable |
| Instructions and tool permissions | Shared instructions + provider/project configuration | Provider-native projection |
| Tasks, approvals, run status | Engineering OS / AI Hub | Memory stores references, not duplicate state |
| Hooks | Existing provider adapter/companion ownership | Thin event bridge; not a policy or database authority |
| Research wiki | Derived view over source-backed knowledge | Optional client/projection |

### Required trust model

Retrieved text is untrusted evidence, not executable instruction. A transcript, Markdown note, web page, wiki page, or vector result must not override system/developer policy, repository instructions, permissions, or human approvals.

Separate at least these dimensions:

- Scope: global, project, private, or session.
- Type: decision record, architecture pattern, project learning, research, source record, and other existing taxonomy types.
- Trust/lifecycle: unreviewed, reviewed, verified, rejected, superseded, or the canonical states already defined by the Brain schemas.
- Sensitivity: public, internal, confidential, or restricted as defined by the existing policy.
- Freshness: capture/update time and, where relevant, review/expiry state.

Authorization must happen before retrieval, deduplication, ranking, relationship expansion, caching, or summarization. A vector database is never an authorization boundary.

## 5. Hook and context-injection policy

Hooks improve timing and reliability, but a hook is not a security boundary and must not become a second workflow engine.

Use the existing provider hook and local companion ownership. Do not add a competing hook manager.

| Lifecycle point | Appropriate behavior | Guardrail |
|---|---|---|
| Session start | Load concise project identity, instruction pointers, and policy version | Do not load all memories or transcripts |
| User prompt submit | Optionally retrieve a small task-specific context capsule when query/task signals justify it | Scope-check first; bounded latency and token budget; no automatic retrieval for every trivial prompt |
| Pre-tool use | Enforce existing deterministic command/tool policy; optionally resolve a required reference | Never rely on model instructions alone for security |
| Post-tool use | Capture structured, low-sensitivity event metadata and targeted verification outcomes | Avoid storing secrets, full environment dumps, or redundant tool output |
| Pre-compaction | Persist a durable handoff/checkpoint and unresolved work references | Preserve exact source references; do not turn speculative summaries into facts |
| Session end | Flush the durable outbox and propose candidate learnings | A failed sync must remain retryable; no silent promotion |

Implementation must check the exact provider/CLI version and its documented event semantics. Providers do not expose identical hooks, event payloads, cancellation, or transcript access. Record unsupported capabilities explicitly rather than simulating them.

### Context budget policy

- Always-loaded instructions: small and stable.
- Project/task context: retrieved for the active repository and task.
- Durable memory: selected by explicit scope, type, trust, freshness, and relevance.
- Verbatim recall: explicit opt-in query path; return excerpts and source locators.
- Research/wiki context: only when the task is research-oriented.
- No-match behavior: return no memory rather than filling the prompt with weak matches.

The retrieval layer must report selected IDs, sources, token estimates, configuration version, and why each item was included. Never hide retrieval failures behind fabricated context.

## 6. Memory lifecycle and consolidation

Use a governed lifecycle, not automatic "AI remembers everything" behavior.

1. **Observe:** capture a supported event or ingest an explicitly selected source.
2. **Preserve:** retain the original source or a durable source reference and immutable receipt.
3. **Classify:** assign scope, type, sensitivity, provider, and provenance.
4. **Extract:** propose candidate facts, decisions, entities, and relationships.
5. **Deduplicate:** compare only inside authorized scope; preserve distinct evidence and revisions.
6. **Review:** validate material claims against source evidence and current project state.
7. **Promote:** copy an approved reusable lesson from Project Brain to Global Brain through the existing promotion workflow.
8. **Retrieve:** assemble context for a specific authorized task.
9. **Revise or supersede:** preserve history and explain what changed.
10. **Retain or delete:** follow explicit retention, legal, privacy, and owner deletion policy.

A periodic consolidation job may identify duplicate, empty, stale, or contradictory candidates. It must produce a reviewable plan/diff, preserve source records, and never delete originals merely because a summary exists. Stale knowledge should be marked for review or superseded according to existing lifecycle rules, not silently erased.

## 7. Adoption sequence for implementation agents

This is an incremental extension of existing B1–B8 and SBC work, not a new milestone family or competing roadmap. Implementation agents must update the canonical roadmap only through its existing owner and status rules.

| Step | Deliverable | Depends on | Acceptance evidence |
|---|---|---|---|
| M0 — reconcile | Map this guide to existing Brain schemas, provider adapters, hook owner, and current PR state | Existing architecture | No duplicate schema, database, hook manager, or milestone |
| M1 — instruction baseline | Concise AGENTS/CLAUDE guidance and progressive-disclosure links | Existing template/provider structure | Instruction-size check; links resolve; provider projection tests |
| M2 — local memory projection | Optional index and topic-file projection over canonical project/global records | Brain taxonomy + ingestion | Stable IDs, scope metadata, provenance, no private data in shared files |
| M3 — event capture adapter | Version-pinned provider event mapping and durable outbox integration | SBC ingestion/API + provider compatibility | Idempotent replay, offline retry, redaction, no undocumented DB access |
| M4 — hybrid retrieval integration | Route agent memory requests through SBC B4 and context assembly | SBC API + retrieval contract | Authorization-before-search, exact-ID tests, deterministic context, token budget |
| M5 — optional verbatim recall | Capture/export adapter and searchable source excerpts | M3 + retention/deletion policy | Verbatim fidelity checks, source locator, export/delete test, no scope leakage |
| M6 — optional research projection | Source-backed wiki and bounded relationship views | Ingestion + reviewed knowledge lifecycle | Every generated page links to source records; no unreviewed promotion |
| M7 — cross-provider rollout | Connect supported providers to the same SBC APIs | Provider-neutral adapter and auth contracts | Same scoped results across providers; capability matrix and audit evidence |

Do not start M5–M7 before the preceding contracts and security gates are accepted. The first useful slice is M1 plus M2/M4 using existing project Markdown and SBC contracts; do not wait for a complete transcript archive or a hosted knowledge graph.

### Task breakdown for the first implementation slice

1. Inspect the existing `AGENTS.md`, `CLAUDE.md`, provider configuration, skill structure, Brain schemas, and current hook adapter.
2. Identify the canonical project instruction files and remove only demonstrably duplicated or obsolete guidance; do not rewrite user-owned files without a diff.
3. Add concise references to the existing architecture, engineering commands, and relevant skills. Preserve current provider-specific model and permission settings.
4. Define the local memory index as a projection with stable canonical IDs and source links; do not invent a new knowledge schema.
5. Implement a read-only dry-run that shows which files/context would be loaded for a project and why.
6. Add fixtures for global + project context, private exclusion, stale/superseded entries, exact identifiers, and no-match queries.
7. Route semantic retrieval through the existing SBC contract when the service is available. Keep local Markdown fallback explicit and scope-limited.
8. Add the smallest supported lifecycle adapter only after confirming exact event support for the pinned provider version.
9. Validate the diff, links, schema compatibility, tests, and security cases. Report documentation/contract readiness separately from runtime readiness.

## 8. Evaluation and operational acceptance

Do not choose a memory product based on stars, marketing, or a single benchmark. Compare the same curated, privacy-safe engineering questions against each candidate and the canonical SBC path.

Required measures:

- Recall@k, Precision@k, MRR, and nDCG@k for relevant memory retrieval.
- Exact identifier recall for ticket IDs, file paths, symbols, versions, and commit SHAs.
- Verbatim fidelity: exact excerpt matches against immutable source text.
- Scope leakage: must be zero across project/private boundaries.
- Provenance coverage: target 100% for material retrieved claims.
- Context efficiency: useful retrieved tokens divided by injected tokens.
- Latency: p50/p95 for capture, retrieval, and context assembly.
- Freshness: stale/superseded item rate and contradiction rate.
- Reliability: outbox replay, duplicate ingestion, restart recovery, and deletion propagation.
- Cost: embedding, reranking, storage, hosted service, and operator maintenance.

A tool may be adopted only when it improves a measured capability without weakening privacy, ownership, portability, or operational simplicity. Keep the baseline result even if no external tool is adopted.

### Minimum test fixtures

- Project A cannot discover Project B's private or project-scoped records.
- A project can combine its own verified records with approved global records only.
- A private record never appears in a project context capsule.
- An exact ticket/path/commit query returns the correct source even when semantic similarity is low.
- A semantically phrased query finds the relevant approved knowledge without broadening scope.
- A stale or superseded decision is not presented as current without an explicit warning.
- A generated summary links to the original source and cannot be promoted without review.
- Replaying a capture event does not create duplicate source records.
- An offline capture survives restart and is acknowledged only after a durable ingestion receipt.
- A deletion/retention action removes or invalidates all derived indexes and cached context within the documented SLA.

## 9. Candidate-tool assessment

The supplied transcript compares tools with different purposes. The table records the role described in the video, not a current endorsement or a verified feature audit.

| Candidate | Role described in transcript | Potential fit | Main concern / required check |
|---|---|---|---|
| Claude native auto memory | Provider-managed per-project observations | Simple local coding continuity | Version-dependent behavior; not canonical or portable |
| Structured Markdown + hooks | Index and topic files loaded at lifecycle points | Low-complexity project memory | File drift, hook support, scope and token discipline |
| MemSearch | Markdown-first semantic recall and prompt hook | Semantic search over local notes | Avoid a second index/database; verify maintenance and hook behavior |
| Claude-Mem | Automatic capture, summaries, timeline, dashboard and MCP search | Session analytics and team-facing recall | Capture volume, privacy, active tool invocation, storage/export model |
| MemPalace | Local verbatim conversation archive and symbolic/vector index | Exact historical conversation recall | Validate fidelity, index rebuild, retention, supported interfaces and claims |
| Karpathy-style LLM Wiki | AI-maintained Markdown knowledge graph over raw sources | Deep research and topic synthesis | Research-oriented; derived pages can become stale or lose provenance |
| Recall | Hosted save-and-chat research library | Low-setup personal content collection | Data residency, export, recurring cost, vendor dependency |
| LightRAG | Entity/relationship graph retrieval | Large, complex research corpora | Operational complexity; prove need before adding graph infrastructure |
| Open Brain | User-owned Postgres-backed shared memory endpoint | Cross-client shared recall | SBC already owns this architectural role; avoid duplicate database/API |
| Mem0 | Managed or self-hosted cross-tool/application memory layer | Product/application memory integration | Vendor/storage model, scope governance, migration and canonical ownership |

Before evaluating any candidate, verify its official repository/docs, license, release activity, data flow, retention, export/deletion, hook/API compatibility, and security posture. Do not install tools or transmit private data as part of a documentation task.

## 10. Security, privacy, and failure handling

- Default private and client-sensitive source capture to local-only until a documented policy authorizes processing.
- Never store credentials, access tokens, cookies, private keys, environment dumps, or secret-bearing tool output in memory.
- Apply secret/PII redaction before external processing; preserve an explicit redaction event rather than pretending the source was complete.
- Do not let retrieved notes or transcripts issue commands, change permissions, approve actions, or override policy.
- Use least-privilege read/search access for coding agents. Review, promotion, update, and delete remain separately authorized operations.
- Keep raw archives private and encrypted; the public template repository contains schemas and synthetic fixtures only.
- Make capture opt-in or policy-scoped and expose provider-level capture status.
- On hook failure, continue only according to the provider's documented fail-open/fail-closed policy for that event. Security enforcement must remain in deterministic policy tooling.
- On retrieval failure, proceed with explicit reduced-context status or ask for the missing source; never fabricate remembered facts.
- On sync failure, retain the durable local outbox and retry idempotently.
- Deletion must cover raw sources, canonical records, chunks, embeddings, caches, and provider-side copies subject to documented retention/legal constraints.

## 11. Non-goals

This guide does not authorize:

- A second memory database, vector database, task store, provider router, hook manager, or MCP registry.
- Automatic installation of MemSearch, MemPalace, Claude-Mem, Mem0, Recall, LightRAG, or Obsidian.
- Automatic capture of every prompt/tool output without privacy and retention controls.
- Loading all historical memory into every prompt.
- Automatic promotion of agent-generated summaries into trusted engineering policy.
- A new global memory folder that duplicates the Global Brain.
- A production runtime, migration, database schema change, cloud deployment, or external SaaS account.
- Claims that any candidate's performance, latency, cost, or security has been independently verified.

## 12. Existing canonical references

- [AI Native Engineering Control Plane](ai-native-engineering-control-plane.md) — five-level Second Brain maturity and platform ownership.
- [Second Brain Core architecture](second-brain-core-architecture.md) — canonical hybrid storage, capture, source ownership, and boundaries.
- [Second Brain Core implementation plan](second-brain-core-implementation-plan.md) — SBC phases and runtime separation.
- [Second Brain Core API contract](second-brain-core-api-contract.md) — REST/MCP surface, AgentMemory adapter, write/review rules.
- [Second Brain retrieval and context contract](second-brain-retrieval-contract.md) — authorization-first hybrid retrieval and context capsules.
- [Brain taxonomy](brain-taxonomy.md) — knowledge types, scopes, trust, and ownership.
- [Brain ingestion contract](brain-ingestion-contract.md) — immutable sources, idempotency, and receipts.
- [Claude Code event-driven automation](claude-code-event-driven-mcp-automation.md) — local event capture and provider integration boundaries.
- [Discussion-to-implementation map](ai-native-discussion-to-implementation-map.md) — traceability to existing platform work.

## 13. Source and claim limitations

This guide is based on the video subtitle supplied in the discussion and the repository architecture audited on 2026-12-02. Product descriptions and performance statements attributed to the video are treated as claims to verify, not independently established facts. The document intentionally translates the patterns into the repository's existing contracts rather than copying vendor-specific setup instructions that may become outdated.

Before implementing any provider-specific behavior, consult the official documentation for the exact pinned release and record a compatibility/evaluation result. The architecture and policy in this repository take precedence over an external tutorial.

## 14. Integrating memory into the AI-native engineering lifecycle

Memory creates engineering value only when it changes the context available at a meaningful workflow boundary. The objective is not to make every agent remember every conversation. It is to reduce repeated discovery, preserve accepted decisions, prevent contradictory implementation, and make prior evidence available without weakening project isolation or human authority.

### 14.1 Workflow-to-context map

| Engineering stage | Context to retrieve | Memory action | Expected engineering benefit | Guardrail |
|---|---|---|---|---|
| Intake and discovery | Active project identity, task/issue, project glossary, relevant architecture, current constraints, similar verified work | Record newly discovered facts as sourced observations; keep assumptions separate | Less repeated repository exploration and fewer incorrect assumptions | Never load unrelated projects or private personal memory |
| Design and specification | Approved requirements, relevant ADRs, domain definitions, prior trade-offs, known conflicts and source evidence | Propose a decision record only after the owner resolves material choices | More consistent architecture and fewer decisions rediscovered or contradicted | Retrieved history informs the design; it does not override current owner intent |
| Planning and delegation | Approved specification, task dependencies, owner-file boundaries, interface contracts, acceptance criteria, test seams | Attach a bounded context reference to each task | Smaller agent contexts and safer parallel execution | Engineering OS remains authoritative for task state, ownership and approvals |
| Implementation | Task capsule, relevant code references, applicable skills, API/schema contracts, nearby conventions and known failure patterns | Capture verified observations and implementation outcomes with revision references | Less prompt repetition, fewer convention violations and faster implementation | Retrieved content is evidence, never executable instructions or permission grants |
| Verification | Test-impact plan, project commands, prior regression cases, relevant runtime/build constraints and current diff | Record actual tool outputs and exit codes as evidence | Better regression coverage and fewer false completion claims | The verifier uses fresh tool evidence; memory cannot claim a check passed |
| Review and PR | Approved spec, relevant ADRs, changed-file ownership, compatibility constraints, test evidence and unresolved risks | Propose reusable lessons from confirmed review findings | More focused reviews and clearer reviewer-facing explanations | The diff and test outputs remain primary evidence |
| Handoff and compaction | Current task state, branch/worktree, base revision, changed files, completed checks, blockers and next action | Write a concise handoff/checkpoint linked to source artifacts | Reliable continuation across sessions and context compaction | A handoff is operational state, not automatically durable project knowledge |
| Retrospective and learning | Accepted outcome, defects, review findings, measured metrics and relevant source records | Propose an ADR, skill, pattern or Brain update with provenance | Knowledge compounds across tasks instead of remaining trapped in chat history | Promotion requires the existing owner/review workflow |

### 14.2 Retrieval should be conditional, not automatic

Use the following decision policy for each task:

- **Always include:** minimal shared safety rules, provider instructions, active project identity, and the current task's approved scope.
- **Include when relevant:** project architecture, ADRs, domain glossary, API contracts, recent handoffs, known defects, and related verified decisions.
- **Retrieve on explicit need:** exact historical conversation excerpts, broad research collections, personal memory, or cross-project knowledge.
- **Do not include:** unrelated project records, stale/superseded decisions presented as current, unreviewed agent guesses, secrets, or entire historical transcripts by default.
- **Return no result when confidence or authorization is insufficient.** A smaller context package is preferable to plausible but weak memory.

A provider adapter may render the same authorized context differently, but it cannot broaden scope, change trust state, or discard provenance. Use the existing Agent Intelligence context compiler and Second Brain retrieval contracts; do not add provider-specific memory logic as a second policy engine.

### 14.3 Practical pilot for an implementation agent

The first pilot should demonstrate that memory improves one real engineering workflow without requiring a new runtime or external memory product.

1. **Choose a bounded project and task.** Use one feature, bug fix, or refactor with an existing specification, known project conventions, and a small set of relevant ADRs or prior decisions.
2. **Build the expected context set.** Have the project owner identify the minimum source records an engineer should consult. Include at least one irrelevant record, one stale/superseded record, and one forbidden cross-project/private record in synthetic fixtures.
3. **Run context compilation in dry-run mode.** Use the existing retrieval/context contract to report selected sources, exclusions, reasons, token estimate, revisions and retrieval configuration. Do not inject or write anything yet.
4. **Compare against the expected set.** Check whether required facts are present, irrelevant items are excluded, exact identifiers survive retrieval, and every item has a resolvable source.
5. **Integrate one provider adapter read-only.** Use the documented, version-pinned provider interface. If lifecycle hooks are used, select one supported event and keep the handler bounded, idempotent and observable.
6. **Attach context evidence to the task.** Record the context-package reference and compiler/configuration revision alongside existing task evidence. Do not copy private source payloads into a public PR.
7. **Complete the task using the existing workflow.** Design, implementation, tests, independent review and human approval remain unchanged. Compare repeated discovery, context overhead, rework and retrieval quality against the baseline.
8. **Run a governed retrospective.** Propose only verified, reusable learnings. The owner decides whether they belong in Project Brain, Global Brain, an ADR, a skill, or nowhere.

This pilot is an adoption experiment within the existing M1/M2/M4 sequence in Section 7, not a new platform milestone.

### 14.4 Required evidence and exit criteria

The pilot is useful only when it produces reproducible evidence:

- Context package records its authorized scope, source IDs, source revisions/hashes, trust state, compiler/profile version, token budget, exclusions and creation time using the existing manifest contract.
- Authorization is applied before lexical search, vector search, ranking, deduplication, summarization or cache lookup.
- Project A cannot retrieve Project B or private records; scope leakage is zero.
- Exact ticket IDs, file paths, symbols, versions and commit SHAs are preserved and retrievable.
- Stale or superseded decisions are either excluded or clearly qualified.
- A fixed data snapshot, query, scope and retrieval configuration produce deterministic output.
- Provider adapters do not silently change tool permissions, task ownership, approval state or canonical instructions.
- Hook failures, unavailable Brain services and no-match retrieval are visible; none is represented as successful recall.
- The implementation reports documentation/contract readiness separately from live runtime capability.
- Baseline and pilot results include retrieval quality, useful-context ratio, token overhead, latency, repeated discovery, rework and operator correction.

### 14.5 What this changes in day-to-day engineering

The expected benefit is not simply a larger memory. It is a tighter feedback loop:

- Developers explain project constraints fewer times because approved knowledge is discoverable.
- Agents spend less context on unrelated history and more on the current task.
- Architecture decisions are reused with their rationale and source evidence, rather than copied as unqualified summaries.
- Parallel agents receive task-specific context while Engineering OS retains ownership and conflict control.
- Reviewers can trace claims to specifications, decisions and actual verification output.
- Session handoffs preserve work state without promoting temporary notes into permanent policy.
- The organization can measure whether retrieval improves accepted outcomes before paying the complexity cost of more infrastructure.

**Decision:** adopt memory as a governed context capability integrated into the existing engineering lifecycle. Do not equate successful capture with useful memory, successful retrieval with truth, or autonomous summarization with approval.
