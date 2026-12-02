# Second Brain Core implementation plan

Status: planned delivery. This is a seven-phase implementation plan for the private Second Brain Core runtime. It is a sub-plan of the existing Global Brain B1–B8 track, not a new set of platform milestones and not a claim that runtime services exist.

## Scope and delivery boundary

The selected design is:

- Deployment: hybrid (local capture/outbox, private central service).
- Data: private single-user workspace with support for local documents, media, databases, source code, datasets, and archives. External SaaS connectors remain staged and explicitly authorized.
- Access: private single-user workspace.
- Scale: personal workload, with clean boundaries for later growth.
- Memory integration: AgentMemory as the initial coding-agent capture/session adapter.
- Canonical ownership: SBC owns cross-source knowledge and retrieval; AgentMemory remains replaceable.
- Repository: this public repository owns contracts, schemas, validators, examples, and plans. The running API, database, workers, raw data, credentials, and deployment belong in a separate private runtime repository.

## Relationship to existing platform milestones

| Existing milestone | SBC responsibility |
|---|---|
| B1 — taxonomy and source-of-truth | Reuse existing global/project/private scopes and trust lifecycle |
| B2 — metadata and provenance | Reuse existing knowledge-item and source-record schemas |
| B3 — immutable ingestion | Reuse existing ingestion event/receipt schemas and scope-aware idempotency |
| B4 — retrieval/index abstraction | Implement lexical + optional vector retrieval behind replaceable interfaces |
| B5 — Project Brain isolation | Sync/index project-owned Git context without moving its source of truth |
| B6 — knowledge harvesting/promotion | Review-gated project learning and global promotion |
| B7 — skill/agent/template registry | Link approved Global Brain registry items; do not create another registry |
| B8 — backup/export/lifecycle | Portable source archive, deletion, retention, and rebuildable indexes |

Engineering OS owns tasks and approvals; AI Coding Hub owns run attempts, model routing, usage, workers and artifacts. SBC stores references, not duplicate task/run state.

## Phase plan

There are **7 delivery phases (Phase 0–6)**. Phase 0 is the architecture/contract baseline. Phases 1–6 deliver the runtime in a separate private repository.

| Phase | Name | Scope | State |
|---|---|---|---|
| 0 | Architecture and boundary baseline | Align with B1–B3, define runtime boundary, data flow, API/MCP and acceptance gates | Design delivered in this PR; validation pending |
| 1 | Workstation storage, AgentMemory compatibility and local capture | Stable ext4 HDD mount, SSD/HDD layout, safe originals link, mount guard, pinned capture adapter, encrypted durable outbox | Planned |
| 2 | Canonical core and API/MCP vertical slice | PostgreSQL mapping, source/knowledge CRUD, audit, REST, MCP, private auth | Planned |
| 3 | Multi-format local ingestion and external connectors | PDFs, Office, text, images, audio/video, databases, archives, code, datasets; then AgentMemory, Git, exports, GitHub and Jira | Planned |
| 4 | Retrieval and context assembly | Full-text + pgvector, RRF, reranking, source citations, context capsules, token budgets | Planned |
| 5 | Project Brain and knowledge lifecycle | Project isolation, revision/conflict handling, review queue, promotion, registry integration | Planned |
| 6 | Operations, security and lifecycle | VPN, encrypted archive/backups, restore, deletion, monitoring, performance and recovery tests | Planned |

### Dependency graph

```mermaid
flowchart TD
  P0["Phase 0 — Architecture / contracts"] --> P1["Phase 1 — SSD/HDD foundation + capture + encrypted outbox"]
  P1 --> P2["Phase 2 — Canonical core + REST/MCP"]
  P2 --> P3["Phase 3 — Ingestion connectors"]
  P2 --> P4["Phase 4 — Retrieval + context"]
  P3 --> P4
  P4 --> P5["Phase 5 — Project Brain + governance"]
  P3 --> P5
  P5 --> P6["Phase 6 — Operations + hardening"]
```

### Progress by phase

```mermaid
xychart-beta
  title "Second Brain Core phase status"
  x-axis ["P0 design", "P1 adapter", "P2 core", "P3 ingestion", "P4 retrieval", "P5 project", "P6 ops"]
  y-axis "Phase delivery (%)" 0 --> 100
  bar [100, 0, 0, 0, 0, 0, 0]
```

```mermaid
xychart-beta
  title "Second Brain Core phases by state"
  x-axis ["Design delivered", "Runtime planned", "Runtime in progress", "Runtime complete"]
  y-axis "Phases" 0 --> 7
  bar [1, 6, 0, 0]
```

**Progress interpretation:** 1/7 phases (14.3%) has its design/contract artifacts delivered by this branch. Runtime implementation is **0/6 phases (0%)**. Phase 0 is not a runtime milestone. These are phase counts, not effort-weighted completion percentages. The PR's CI result must be recorded after workflows run; no validation pass is assumed in advance.

## Phase details and acceptance

### Phase 0 — Architecture and boundary baseline

Deliverables in this repository:

- Architecture and ownership boundary.
- AgentMemory adapter and compatibility policy.
- REST/MCP surface and connector interface.
- Seven-phase plan, dependency graph, machine-readable progress registry, and validator.
- Ubuntu workstation storage topology, ext4 mount runbook, storage configuration schema/example, fail-closed mount preflight, and read-only P1.1 discovery helper with mocked-command tests.
- Explicit reuse of B1/B2/B3 schemas and the existing Global Brain roadmap.

Acceptance:
- No duplicated taxonomy, ingestion schema, project registry, task lifecycle, or skill registry.
- Runtime/data/secret boundary is explicit.
- Progress reports distinguish design artifacts from runtime delivery.

### Phase 1 — Workstation storage, AgentMemory compatibility and local capture

Estimated effort: 3–5 focused days, after the HDD identity and exact AgentMemory release are verified. The public repository supplies the runbook and configuration contract; actual host setup and runtime code execute in the private deployment.

Storage work packages:
- Run the read-only `examples/second-brain-storage-discover.sh` helper against the existing candidate path; verify the HDD partition, ext4 filesystem, filesystem UUID, capacity, and actual current mount target. UUID output is opt-in and must remain private.
- Verify the HDD partition, ext4 filesystem, filesystem UUID, capacity, and actual current mount target with `lsblk`, `blkid`, and `findmnt`.
- Configure a stable UUID-based mount in `/etc/fstab`; never format, repartition, or blindly unmount a path that may only be a directory inside a larger mount.
- Keep originals and large files on HDD; keep PostgreSQL, extracted content, indexes, embeddings, cache, and encrypted outbox on SSD.
- Create an SSD-visible symlink only after verifying the destination is absent and the HDD target is mounted.
- Add a mount/UUID/filesystem preflight that fails closed before any HDD write; never fall back to writing into the unmounted directory on SSD.
- Keep host paths, UUIDs, secrets, and private data in untracked local configuration.
- Migrate existing files by copy → hash verify → link switch → read-only validation; do not use `mv` or `rsync --delete` as the default.

Capture and outbox tasks:
- Pin AgentMemory release/commit and record adapter compatibility.
- Verify capture for Claude Code, Codex, Cursor, and OpenCode individually.
- Verify supported REST/MCP/export paths; do not read internal SQLite tables.
- Capture stable session IDs, timestamps, repository/worktree identity, and source locators.
- Use the offline-first vault contract: Markdown/JSON canonical files, Obsidian local access, and private/shared/published roots.
- Use the reference outbox at examples/second-brain-offline-outbox.py as the P1.7 conformance baseline: age-v1 ciphertext only, SQLite durability, unique idempotency keys, leases, receipt-gated acknowledgement, bounded retry, and dead-letter review.
- Implement the production TypeScript outbox/sync adapter in the private runtime; the public Python tool is a local reference utility, not the production daemon.
- Test offline capture, process restart, duplicate replay, lease recovery, and durable acknowledgment.
- Ensure originals are read-only by default and generated derivatives are written to SSD.
- Confirm a missing or wrong HDD mount stops ingestion writers without writing into the mount-point directory.

P1.1 tooling status: the generic discovery helper and mocked-command regression tests are delivered in the public template repository. P1.7 reference status: the age-encrypted local SQLite outbox reference utility, record schema, synthetic fixture, and deterministic offline/replay tests are added by this PR; this does not complete Phase 1 runtime acceptance. Operator evidence (real device, filesystem UUID, exact mount target, and capacity) has not been captured; therefore Phase 1 remains planned and runtime completion remains 0%.

| Phase 1 work package | Tooling / contract status | Operator or runtime evidence |
|---|---|---|
| P1.1 Storage discovery | Helper and mocked tests delivered | Pending real workstation capture |
| P1.2 Stable mount | Runbook defined | Pending reboot and mount verification |
| P1.3 SSD/HDD layout | Layout contract defined | Pending host layout and ownership audit |
| P1.4 Safe link and guard | Read-only guard script delivered | Pending exact-host mount/link test |
| P1.5 Non-destructive migration | Procedure defined | Pending inventory, checksum, and rollback evidence |
| P1.6 AgentMemory compatibility | Adapter contract defined | Pending pinned-version and real-agent capture |
| P1.7 Offline-first encrypted local outbox | Reference utility, schema, fixture, and offline regression tests added in this branch | Private TypeScript runtime integration, age key provisioning, durable server receipt, and cross-device replay pending |

P1.1 tooling readiness is not Phase 1 runtime acceptance. No host-specific operation has been executed.

Exit gate:
- One real session from each intended agent is captured or an explicit provider gap is documented.
- A session can be imported twice without duplicate canonical records.
- Local coding remains usable when the central service is offline.

### Phase 2 — Canonical core and API/MCP vertical slice

Estimated effort: about one focused week.

Tasks:
- Implement the existing B1/B2/B3 contracts in the private runtime database.
- Use PostgreSQL as canonical metadata store and encrypted object storage for raw payloads.
- Add knowledge/source revisions, evidence links, audit events, connector cursors, and idempotency.
- Implement private authentication and scope authorization.
- Implement the v1 REST and MCP contracts.
- Start with one project and one coding agent.

Exit gate:
- Save one global and one project memory.
- Retrieve them through REST and MCP.
- Project A cannot retrieve Project B or private records.
- Every canonical memory resolves to one or more authorized source records.

### Phase 3 — Multi-format local ingestion and external connectors

Estimated effort: 2–3 focused weeks, depending on media volume and cloud provider limits.

Local file families:
1. PDF and Office documents (layout-aware extraction, tables, page/slide locators, OCR fallback).
2. Plain text, Markdown, HTML, CSV, and spreadsheets (section/sheet/cell provenance).
3. Images (OCR and policy-approved vision descriptions).
4. Audio and video (FFmpeg extraction, timestamped cloud transcription, bounded keyframes).
5. Databases and SQL dumps (read-only schema inspection and consistent native exports; never scrape live database files).
6. Archives (quarantine, path traversal/decompression-bomb limits, bounded recursive extraction).
7. Source code and datasets (symbol/line or schema/partition-aware parsing).

External connector order:
1. AgentMemory session capture and export.
2. Local Git/repository metadata.
3. ChatGPT and Claude conversation exports.
4. GitHub issues, pull requests, reviews, and commits.
5. Jira tickets/comments.
6. Additional explicitly configured local documentation roots.

Tasks:
- Build normalized connector adapters with stable external IDs.
- Add source registry, resumable cursors, rate-limit handling and dead-letter review.
- Preserve raw payloads in private encrypted object storage or the configured HDD archive, with a durable source reference and retention policy.
- Implement scope-aware idempotency and deduplication.
- Put uncertain project mappings into an unassigned queue.

Exit gate:
- Re-importing the same export produces no duplicate source records.
- Every imported item has source provenance and an explicit scope.
- Failed jobs resume from a checkpoint.

### Phase 4 — Retrieval and context assembly

Estimated effort: 1–2 focused weeks.

Tasks:
- PostgreSQL full-text search for exact terms, paths, ticket IDs, symbols and SHAs.
- pgvector semantic search with model/version metadata.
- Reciprocal rank fusion, freshness/authority adjustments, bounded relationship expansion and deduplication.
- Deterministic global/project context capsules.
- Token-budgeted context assembly and source citations.
- Versioned caches and invalidation.

Exit gate:
- A 100–200 question golden dataset measures Recall@5, MRR, precision, scope accuracy and source coverage.
- Cached context p95 target <200 ms and uncached p95 target <800 ms under the agreed test fixture.
- No private or cross-project record appears in unauthorized results.
- Qdrant is considered only if measured PostgreSQL performance/relevance is insufficient.

### Phase 5 — Project Brain and knowledge lifecycle

Estimated effort: about one focused week.

Tasks:
- Index project-owned Brain files and ADRs without moving or silently rewriting their source.
- Add repository-to-project mapping and explicit access grants.
- Add duplicate/conflict detection and immutable revisions.
- Add review queue for extracted facts, lessons, and decisions.
- Implement reviewed-copy promotion from project to global.
- Reference existing versioned skills/agent/template registries rather than creating another registry.

Exit gate:
- Project Brain source remains in the owning Git repository.
- A project learning cannot become global without explicit review.
- Superseded knowledge remains traceable.
- Cross-project grants are explicit, auditable, and revocable.

### Phase 6 — Operations, security and lifecycle

Estimated effort: about one focused week.

Tasks:
- Private VPN access (WireGuard/Tailscale) and TLS.
- Per-client credentials, least-privilege scopes, rotation and revocation.
- Secret scanning/redaction before persistence, search, or embeddings.
- Encrypted database/object backups and tested restore.
- Source deletion, index/cache invalidation, retention and backup-expiry policy.
- Queue backpressure, worker retry limits, observability, health checks and recovery drills.
- Load tests and measured capacity limits.

Exit gate:
- Restore test succeeds from an encrypted backup.
- Offline queue replay is lossless and idempotent.
- Deletion removes live canonical and derived copies according to policy.
- Security tests prove authorization-before-search/deduplication.
- Performance and operational limits are documented.

## Initial technology decisions

| Concern | Initial choice | Replacement trigger |
|---|---|---|
| Runtime language | TypeScript / Node.js | Only if measured library/runtime limitation |
| API | Fastify + Zod contracts | Keep domain layer transport-neutral |
| Database | PostgreSQL | Not expected to change for personal scale |
| Query layer | Drizzle or Kysely | Choose after a small migration/query spike |
| Local originals | ext4 HDD archive behind a verified mount and SSD-visible symlink | Host-specific mount path is configuration, not a repository constant |
| Central raw archive | S3-compatible encrypted object storage | Provider-neutral object adapter |
| Search | PostgreSQL full-text + pgvector | Qdrant only after retrieval/load evaluation |
| Cloud AI | Multi-provider capability adapters for LLM, embeddings, vision, OCR, transcription | Provider selection by privacy, capability, cost, and measured quality |
| Queue | Durable PostgreSQL outbox first; BullMQ/Redis when needed | Queue throughput/backpressure evidence |
| MCP | Official TypeScript MCP SDK | Keep tool schemas versioned |
| Dashboard | Defer until API/context workflow is proven | Stable operator needs |
| Deployment | Docker Compose + private VPN | More orchestration only when operationally needed |

Redis is optional for the first slice. It must never be the only durable record of an ingestion event, job, or handoff. PostgreSQL transactions/outbox records provide durability.

## Initial database mapping

This is a runtime design map, not a migration added to this public repository.

| Runtime entity | Existing contract / role |
|---|---|
| `projects`, `repositories` | Project registry and exact repository mapping |
| `source_records` | Existing `source-record.schema.json` |
| `ingestion_events`, `ingestion_receipts` | Existing B3 event/receipt schemas |
| `knowledge_items` | Existing `knowledge-item.schema.json` |
| `knowledge_revisions` | Immutable corrections and supersession |
| `knowledge_sources` | Many-to-many evidence/provenance links |
| `chunks`, `embeddings` | Derived, rebuildable search records |
| `entities`, `relationships` | Bounded relational knowledge graph |
| `sessions`, `handoffs` | Agent session references and continuation |
| `connector_cursors`, `ingestion_jobs` | Resumable connector processing |
| `audit_events` | Append-only security and lifecycle audit |

Do not duplicate Engineering OS tasks, AI Hub run attempts, model routing, provider usage, worker leases, or artifact state in SBC.

## Initial performance targets

Targets are hypotheses for the first private deployment and must be validated:

| Metric | Initial target |
|---|---:|
| Cached context p95 | < 200 ms |
| Uncached hybrid context p95 | < 800 ms |
| Normal MCP context | < 1 s |
| Source provenance | 100% for canonical memories |
| Cross-project leakage | 0 |
| Import replay | Idempotent |
| Index rebuild | Reproducible from canonical data |

Keep LLM extraction, embedding generation, and document parsing off the retrieval read path. Batch them in background workers. Add caches only with version-based invalidation.

## Migration and rollout

For the workstation filesystem, follow [the dedicated SSD/HDD storage runbook](second-brain-core-workstation-storage.md). It is deliberately non-destructive and requires exact UUID verification, a copy/hash-verify/link-switch sequence, and a rollback window before any old copy is removed.

1. Back up the current AgentMemory data directory.
2. Pin the exact AgentMemory release and run the Phase 1 compatibility spike.
3. Import through documented export/API mechanisms; never copy internal SQLite tables as a migration contract.
4. Preserve original IDs and timestamps as external references.
5. Run AgentMemory and SBC side by side for at least two weeks.
6. Compare session recall, duplicate rates, missing events, and project assignment.
7. Switch cross-source/global/project recall to SBC only after scope and provenance tests pass.
8. Keep AgentMemory local session capture as a fallback until SBC capture/replay is independently proven.

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| AgentMemory API changes | Versioned adapter, compatibility tests, external IDs |
| Unclear project mapping | Unassigned queue; no semantic guessing |
| Duplicate imports | Idempotency key + scope-aware content digest |
| Hallucinated memories | Draft-first lifecycle, evidence, review |
| Stale technical facts | Revisions, freshness and supersession |
| Retrieval noise | Golden dataset and ranking evaluation |
| Central outage | Local durable outbox and AgentMemory fallback |
| Secret leakage | Scan/redact before archive/index/embed |
| Cross-project leakage | Authorization before lookup and ranking |
| Premature infrastructure | PostgreSQL first; add Qdrant/Redis only with evidence |

## Review decisions requested

1. Confirm AgentMemory is only the initial local capture/session adapter, not the canonical knowledge store.
2. Confirm PostgreSQL + encrypted object storage, with pgvector initially and Qdrant only if measurements justify it.
3. Confirm the private runtime repository boundary.
4. Confirm engineering-first connector order and deferred general personal-data ingestion.
5. Confirm the seven-phase plan and the distinction between design progress and runtime progress.

No runtime completion, provider compatibility, load-test result, or deployment success is claimed by this plan.
