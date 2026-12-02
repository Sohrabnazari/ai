# AI-Native Engineering: Integrated Implementation Sequence

**Status:** implementation-agent guide; architecture synthesis, not a runtime deployment claim  
**Snapshot:** 2026-12-02  
**Audience:** engineering owner, architecture advisor, coordinator, implementation agents and reviewers  
**Purpose:** connect the recent discussions and merged repository work into one safe, ordered path for building and operating an AI-native software engineering environment.

## 1. Executive direction

The repository now contains individual designs and foundations for an AI-native engineering platform: control plane, agent roles, provider routing, account entitlements, Second Brain, memory, GraphRAG, knowledge wiki, hooks, MCP, worker isolation, Dify workflows and Software Agency operations.

The next step is **integration and evidence**, not another framework or parallel platform.

The operating principle is:

> One canonical owner for each kind of state; replaceable agents and tools at the edges; deterministic policy at execution boundaries; independent verification before acceptance; human approval for irreversible actions.

A future implementation agent must first audit and reuse the existing artifacts. It must not create another orchestrator, task store, memory database, provider router, agent registry, scheduler, event ledger or permissions system.

This document is the cross-cutting sequence and acceptance guide. The linked architecture, schema and runtime documents remain authoritative for detailed contracts.

## 2. Target architecture and ownership

| Plane | Canonical owner | Owns | Must not become |
|---|---|---|---|
| Product and risk authority | Human owner | Product intent, design decisions, risk acceptance, external-action approval, merge/release/deploy approval | A passive approver of autonomous decisions |
| Work lifecycle | Engineering OS | Initiatives, task DAG, dependencies, owner files, leases, acceptance criteria, approvals and evidence state | A provider runtime or worker |
| Execution control plane | AI Coding Hub | Sessions, attempts, dispatch, provider/runtime routing, budgets, retries, tool policy, usage and audit | A second task or Brain store |
| Knowledge and memory | Global Brain / Second Brain Core + Project Brain | Authorized sources, provenance, scope, trust lifecycle, retrieval and context assembly | A session transcript dump or task database |
| Agent definitions | Agent Intelligence | Role profiles, skills, context manifests, anti-jobs, workflow contracts and evaluations | A provider-specific bot catalogue |
| Execution | Isolated worker / worktree | Repository checkout, bounded edits, commands, tests, logs and task artifacts | Shared mutable workspace or policy authority |
| External capabilities | Scoped MCP servers / provider adapters | Narrow, declared tools and resources | An unrestricted shell, credential bridge or hidden workflow owner |
| Workflow automation | Optional Dify runtime | Visual, bounded business workflows and deterministic transformations | Task authority, coding worker or universal model gateway |
| Operator surfaces | Local companion, workbench, Herdr | Visibility into projects, tasks, runs, artifacts, terminal sessions and approvals | Canonical task/run state or permission authority |
| Fast feedback | Runtime hooks and watchers | Event-scoped checks, context refresh and observations | The only security boundary or final acceptance verifier |

The public repository distributes contracts, schemas, policies, skills, adapters, tests and documentation. Private Brain data, credentials, databases, Hub services, worker hosts and deployment state stay in their authorized environments.

## 3. Three connected lifecycle paths

### 3.1 Engineering execution path

1. Human/product owner supplies intent and constraints.
2. Advisor resolves the decision frontier: unknowns, trade-offs, domain terms, acceptance and non-goals.
3. Engineering OS records the approved task and dependency graph.
4. Coordinator assigns bounded tasks with explicit file ownership and worktree isolation.
5. AI Coding Hub selects an eligible runtime under account, capability, usage, budget and policy gates.
6. Worker executes only its assigned task and allowed tools.
7. Deterministic checks run during work; an independent verifier checks acceptance at the task boundary.
8. Human reviews the diff and approves merge, release or deployment.
9. Reusable learning is proposed to the Brain with provenance and review state.

A completed agent session is not an accepted task. A successful command is not proof of the whole feature. A green CI job is evidence only for the checks it actually ran.

### 3.2 Knowledge and memory path

1. Capture an authorized source without modifying the original.
2. Create an immutable, scope-bound source record with provenance.
3. Extract candidate claims, concepts, entities, decisions and relationships.
4. Propose updates to derived wiki pages and graph projections.
5. Validate citations, scope, trust, freshness, conflicts and entity resolution.
6. Promote knowledge only through the existing review/trust lifecycle.
7. Retrieve the smallest relevant, authorized context package for a task.
8. Preserve source references so agents and reviewers can verify synthesized claims.

### 3.3 Event automation path

1. A documented runtime event occurs.
2. A narrow hook or watcher detects the event and validates its payload.
3. The handler checks the exact tool contract, scope, idempotency key and permission policy.
4. A bounded operation runs with timeout and resource limits.
5. The result and freshness/failure evidence are recorded in existing Hub/Engineering OS state.
6. Required acceptance checks still run through the independent verifier.

Hooks accelerate feedback. They do not grant permissions, replace policy enforcement or approve their own output.

## 4. Memory, wiki and GraphRAG: one Brain, several retrieval views

Do not treat all context as the same kind of memory.

| Information type | Correct home | Retrieval/use |
|---|---|---|
| Stable behavioral and project instructions | Concise AGENTS.md / CLAUDE.md and versioned project rules | Loaded by the relevant coding runtime |
| Reviewed durable knowledge | Global Brain or Project Brain | Scoped search and task-specific context assembly |
| Raw source documents and transcripts | Immutable source archive with access policy | Exact-source retrieval and citation |
| Session/run history | Existing conversation/run archive and Hub audit | Historical recall when explicitly needed |
| Lexical/vector indexes | Rebuildable Brain indexes | Exact and semantic retrieval |
| LLM Wiki pages | Derived, linked, claim-cited knowledge projection | Fast synthesis and navigation |
| Knowledge graph | Derived entities, typed relationships and community summaries | Multi-hop and corpus-level queries |
| Task/run state | Engineering OS / Hub | Workflow coordination, never a memory note |

### Retrieval selection

Use the least expensive method that answers the question with sufficient evidence:

- Exact identifier, symbol, path or quoted phrase: lexical search.
- Focused semantic question: lexical + vector retrieval with scope filters.
- Known source or recent change: direct source retrieval.
- Multi-hop dependencies, entities or decisions: graph traversal plus source evidence.
- Corpus-wide themes: community summaries plus graph and source evidence.
- Ambiguous query: hybrid retrieval with bounded fallback and explicit uncertainty.

GraphRAG is optional and query-driven. It does not replace lexical/vector retrieval, does not guarantee correctness and does not create a new source of truth. Graph nodes, edges, summaries and wiki pages are rebuildable projections. Answers must retain provenance to the underlying source records and spans.

The two merged GraphRAG documents overlap in architecture. Treat them as complementary specifications to reconcile during implementation, not as two graph products or two persistence layers. Start with the existing relational/Brain data model and measured retrieval baselines; do not select a dedicated graph database before benchmarks justify it.

### Knowledge compounding workflow

- Preserve original source content and source scope.
- Cite claims at the smallest practical level.
- Update existing pages for existing concepts; create pages only for genuinely new concepts.
- Record contradiction, supersession, confidence and freshness rather than silently overwriting claims.
- Run structural, citation, freshness, link and semantic lint after ingestion.
- Require review before global promotion.
- Measure answer quality and source traceability against a baseline; more pages or graph edges alone are not success.

## 5. Provider routing and cost control

Provider selection is a policy decision, not a model-name lookup.

Before dispatch, combine the evidence required by existing contracts:

1. Account identity and authentication state.
2. Plan and feature entitlements.
3. Runtime compatibility and tested capabilities.
4. Native subscription usage window or API billing mode.
5. Fresh remaining-usage evidence where the provider exposes a supported source.
6. Task risk, quality requirements, latency and tool needs.
7. Budget reservation, concurrency limits and approval policy.

Keep these dimensions separate:

- A subscription tier does not prove authentication, model access, remaining allowance or parallel capacity.
- API-metered usage is not subscription allowance.
- A model listed in a price table is not proof that the exact model ID, price or API endpoint is currently available.
- Unknown, stale, unsupported or operator-attested evidence must not silently authorize dispatch.
- Never silently fall back from subscription execution to paid API usage.
- Do not compare or sum provider-native quota units unless an explicit, source-backed contract permits it.
- Record provider, exact model/runtime, billing mode, policy decision, evidence freshness, budget, attempt and outcome.

Start with shadow routing and synthetic fixtures. Compare runtimes on identical golden tasks and acceptance criteria. Measure accepted-task quality, rework, time, cost per accepted task, failure/recovery, conflict rate and policy denials. Promote from shadow to supervised execution only after evidence and owner approval.

## 6. Agent teams, runtime adapters and workbench

### Agent profile contract

Every specialist role must define:
- mission and measurable output;
- approved inputs and context scope;
- typed output artifact;
- anti-jobs and prohibited actions;
- tool permissions and data scope;
- file/worktree ownership;
- handoff and dependency contract;
- verification and evidence requirements;
- tested runtime compatibility and known limitations.

A coordinator owns decomposition and integration. Workers do not share mutable files. Parallel tasks require disjoint write sets, explicit dependency edges, bounded concurrency and isolated worktrees. Use sequential execution when contracts are unsettled or tasks share files.

### Framework policy

Claude Code, Codex, OpenCode, Hermes and local/cloud worker runtimes are replaceable adapters behind stable task, context, tool and evidence contracts. Do not adopt a framework because it supports more agents or has a larger community. Benchmark equivalent tasks with equal permissions, context, repository revision and acceptance criteria.

### Operator surfaces

The workbench, local companion and Herdr may show task DAGs, run states, agent panes, diffs, previews, approvals and audit history. They must read from canonical Engineering OS/Hub APIs and events. Their UI state is a projection, not a second task database. Terminal pane status is not task acceptance evidence.

### Remote execution and operator access

Remote access is a transport and execution-placement choice, not a new authority layer. Keep these modes distinct:

- **Local worker:** runs in a task-specific worktree on the developer workstation, under the existing worker and tool policy.
- **Provider-hosted remote session:** product-native modes discussed in the source material (for example Cloud, Remote Control, Dispatch or Channels) are optional runtime capabilities. Verify the exact installed product/version, supported repository access, data handling, permissions, cancellation, reconnect behavior, artifacts, logs and billing before use. Do not assume these modes are interchangeable or available to every account.
- **Self-hosted Hub worker:** executes on an approved remote host behind the existing control-plane/worker trust boundary. The Hub owns run policy; Engineering OS owns task state; the worker receives only task-scoped credentials, files and tools.
- **SSH/Tmux/Herdr operator access:** provides human access to an approved machine or persistent terminal session. It does not establish worker isolation, task completion, authorization or acceptance. Use company-managed hosts only for company data.

Before a remote pilot, verify host identity and ownership, repository/data classification, source-code residency, secret handling, network egress, worktree isolation, resource/time limits, cancellation/recovery, audit evidence and cost attribution. Never transfer credentials through prompts, workspace files or terminal-pane automation. A remote session must not bypass the same write scopes, policy checks, independent verification or human approval required locally.

Reuse the [Remote AI Hub architecture](remote-ai-hub-architecture.md) and [implementation plan](remote-ai-hub-implementation-plan.md) for self-hosted workers, and the [Herdr operator guide](herdr-multi-agent-terminal-workspace.md) for supervised SSH terminal access. Keep provider-native remote modes behind the existing runtime adapter and capability-evidence contracts; do not create a second remote-session manager in this repository.

## 7. Hooks, MCP and Dify

### Hooks

Use hooks for narrow lifecycle actions: cheap formatting or syntax checks, structured observations, context refresh, or task-boundary verification triggers. Discover exact event names, matchers, payload schemas, exit-code semantics and runtime versions from the installed product before registering handlers.

The merged hook self-test tool provides isolated script tests. Use it before enabling or changing a hook, then separately confirm registration and behavior in the actual runtime. Script self-tests do not prove that Claude Code invoked the hook.

**Important current risk:** the bundled destructive-command and secrets hooks are documented as fail-open on unreadable/empty input, and the destructive-command matcher has known gaps. Do not treat them as a security boundary. Preserve server/worker-side least privilege and policy enforcement; harden the hooks and add adversarial cases before relying on them.

### MCP

MCP configuration makes a capability available; it does not automatically execute it. Discover exact tool names, schemas, side effects, auth scopes, version and timeout behavior. Treat tool output and retrieved content as untrusted input. Use allowlists and narrow service contracts rather than unrestricted shell access.

### Dify

Dify is an optional visual workflow runtime for bounded, repeatable workflows such as routing recommendations, evidence aggregation, authorized Brain retrieval and verified-change summaries. Reuse the existing Dify pack and DSL prototypes. Validate import against a pinned disposable target instance before claiming runtime support. Dify does not own Engineering OS tasks, coding worktrees, provider budgets, permissions or the universal model gateway.

## 8. Ordered implementation plan

This sequence is a dependency-aware adoption order, not a new phase numbering system. The implementation agent must reconcile it with current repository roadmaps and open PRs before creating tasks.

| Step | Work | Reuse | Exit evidence |
|---|---|---|---|
| 0. Audit | Read architecture, inspect main, branches, PRs, schemas, tests and runtime versions; classify merged, draft, contract-only, missing and unverified work | Discussion map and canonical docs | Dated inventory, ownership map, duplicate/conflict report |
| 1. Foundation | Confirm task/run/Brain/provider ownership and event/evidence contracts | Control plane, Engineering OS, Hub, Brain, Agent Intelligence | Schema/contract checks; no duplicate authority |
| 2. Design and roles | Decision brief, glossary, ADR, acceptance criteria, task DAG, agent missions/anti-jobs | Design-first playbook and Agent Intelligence | Human-approved design and bounded task contracts |
| 3. Worker safety | Worktree isolation, one-writer ownership, tool allowlists, bootstrap safety, local evidence capture | Workspace Manager, worker contracts, bootstrap hardening | Isolation tests, path/permission tests, rollback |
| 4. Memory vertical slice | Authorized source capture, provenance, scope filters, context assembly and reviewed promotion | Second Brain Core, memory mapping, ingestion contract | Source-linked retrieval tests; privacy and scope negatives |
| 5. Knowledge synthesis | Wiki update/lint and conflict handling; add GraphRAG only for a measured multi-hop use case | LLM Wiki and GraphRAG specifications | Claim citations, freshness/conflict checks, retrieval benchmark vs baseline |
| 6. Routing | Shadow policy using entitlement, runtime compatibility, usage and budget evidence | P6/P7/P8/P9/P13 and cost-aware routing docs | Golden-task routing report; unknown/stale evidence fails closed |
| 7. Automation | Self-tested hooks, one idempotent MCP operation, bounded Dify workflow if needed | Hook playbook/debugger/self-test, event-driven MCP guide, Dify pack | Actual runtime event proof, idempotency, failure and permission tests |
| 8. Supervised pilot | One low-risk vertical slice end-to-end; no broad permissions or live external writes | Existing Hub/OS/worker/verification contracts | Accepted task with traceable evidence, cost, time, rollback and owner sign-off |
| 9. Expand | Add concurrency, additional providers, GraphRAG paths or external actions only when measured | Existing evaluation and approval contracts | Comparative evidence, safety review and explicit rollout approval |

### Recommended first vertical slice

Start with a repository-only, read-only or synthetic workflow:

1. Select a bounded engineering task with a clear acceptance test.
2. Build a task-scoped context package from authorized Project Brain sources.
3. Route in shadow mode; record why the chosen runtime would be eligible without dispatching paid or external work.
4. Run one implementation worker in an isolated worktree with explicit owner files.
5. Run focused tests and an independent diff/acceptance review.
6. Produce a human-readable change summary with commands, exit codes and evidence references.
7. Record the result and propose reusable learning without auto-promoting it.

This validates the end-to-end control flow before introducing multi-agent concurrency, paid API routing, live GraphRAG services or external publishing.

## 9. Benefits and measurable outcomes

| Capability | Expected engineering benefit | Measure |
|---|---|---|
| Design-first workflow | Less ambiguity and rework | Clarification cycles, escaped requirement changes, first-pass acceptance |
| Agent role contracts and isolation | Safer delegation and fewer integration conflicts | Conflict rate, rework, ownership violations |
| Provider-aware routing | Lower cost without sacrificing task quality | Cost per accepted task, quality, latency, fallback rate |
| Governed memory and wiki | Less repeated investigation and better knowledge reuse | Retrieval success, citation coverage, stale/contradictory claims |
| Hybrid GraphRAG | Better multi-hop and corpus-level answers when needed | Recall/precision against graph-specific golden queries |
| Hooks and MCP | Faster feedback and less manual repetitive work | Detection latency, false blocks, missed events, operation failures |
| Independent verification | More trustworthy completion claims | Evidence completeness, defect escape rate |
| Workbench/Herdr | Better operator visibility and coordination | Time to detect blockers, handoff latency, operator interventions |

Do not optimize agent count, token count, generated document count, hook count or workflow count as primary success measures. Optimize accepted outcomes, quality, cost, safety and maintainability.

## 10. Implementation-agent operating contract

Before making changes:

1. Read `ARCHITECTURE.md`, this guide, the discussion map, the control-plane guide and every canonical document linked to the assigned capability.
2. Inspect current `main`, relevant branches, all open/stacked PRs and recent merged PRs. Do not rely on an old conversation snapshot.
3. Record the current commit SHA, PR state, base/head, dependency chain and CI status.
4. Classify every requested item as merged, draft, contract-only, runtime-unverified, blocked or genuinely missing.
5. Search for existing code, schemas, tests, skills and documentation before adding files.
6. Identify the canonical owner and get interface agreement before parallel implementation.
7. Create a unique branch from the correct current base; one bounded PR per distinct change.
8. Use synthetic fixtures in public tests. Keep credentials, raw transcripts, private Brain content, account identifiers and real usage exports out of Git.
9. Run focused local tests and validators; report exact commands, exit codes and limitations.
10. A CI startup failure with zero jobs is blocked validation, not a passing test.
11. Do not install tools, connect accounts, spend API budget, publish externally, merge, release or deploy without explicit owner authorization.
12. Update the roadmap/map only when state actually changes; do not create a parallel phase counter.

### Definition of done

- [ ] Canonical owner and existing work identified before implementation.
- [ ] No duplicate task store, Brain, graph database, vector database, agent registry, scheduler, event ledger, router or permission system introduced.
- [ ] Data scope, provenance, freshness, trust and privacy are enforced.
- [ ] Provider and billing eligibility are evidence-backed; unknown states fail closed.
- [ ] Agent write scopes and worker isolation are tested.
- [ ] Hooks and MCP operations are tested for malformed input, idempotency, timeout and failure behavior.
- [ ] Required tests run and results are recorded; zero-job CI is not represented as success.
- [ ] Independent verification covers the acceptance criteria.
- [ ] Human approvals remain required for irreversible and external actions.
- [ ] Rollback, observability, limitations and operator handoff are documented.

## 11. Existing work to reuse (audit snapshot: 2026-12-02)

The following PRs were confirmed merged during this repository review. Merged means the artifacts are in the repository; it does not mean the associated services or integrations are deployed.

| Work | Merged PR | Reuse |
|---|---:|---|
| AI-native control plane, Second Brain and MCP v2 integration | #156 | Authority and integration blueprint |
| Design-first engineering playbook and cross-cutting agent/automation guide | #164 | Design, decomposition, verification and automation composition |
| Cost-aware multi-provider routing | #170 | Billing modes, evidence-based routing and staged rollout |
| Routing research / hook evidence map update | #172 | Traceability update |
| LLM Wiki knowledge compounding | #174 | Derived, claim-cited wiki and maintenance workflow |
| Claude Code memory mapped to Second Brain | #175 | Memory levels, scope and context policy |
| GraphRAG retrieval specification | #176 | Detailed hybrid retrieval and implementation plan |
| Hybrid GraphRAG architecture | #177 | Companion architecture; reconcile overlap with #176 |
| Bootstrap and private-inventory permission hardening | #178 | Safer local setup and private data handling |
| Claude Code automation/hooks playbook | #179 | Verified lifecycle automation reference |
| Hook self-test and debugging guide/tool | #180 | Script-level hook regression tests and operator debugging |

The event-driven MCP and agent-team documents are already present in the merged documentation set. Closed unmerged duplicate PRs #166 and #167 must not be revived as separate workstreams without a new gap audit.

### Draft work observed during the 2026-12-02 audit

These PRs were open drafts at the time of this snapshot. They are proposals, not merged capabilities or runtime completion. Re-check their live state and branch lineage before implementation:

| PR | Focus | Relationship to this integrated guide |
|---|---|---|
| [#184](https://github.com/Sohrabnazari/ai/pull/184) | Adaptive design-interview policy and reuse of registered feature/review skills | Focused refinement of the design-first workflow |
| [#185](https://github.com/Sohrabnazari/ai/pull/185) | Memory integration across the engineering lifecycle | Focused workflow mapping for the existing Brain/memory architecture |
| [#186](https://github.com/Sohrabnazari/ai/pull/186) | GraphRAG applied to engineering requirements, decisions, tasks, tests and incidents | Focused engineering use cases; reconcile with the canonical GraphRAG guides and #191 |
| [#187](https://github.com/Sohrabnazari/ai/pull/187) | Navigation for the existing Claude automation/hooks playbook | Discoverability only; does not add a hook runtime |
| [#188](https://github.com/Sohrabnazari/ai/pull/188) | Conversation-to-repository change preflight | Focused operational procedure for no-op/update/new-PR decisions |
| [#189](https://github.com/Sohrabnazari/ai/pull/189) | Context-engineering operating model | Cross-layer context selection and governance; branch is stacked on #164 |
| [#190](https://github.com/Sohrabnazari/ai/pull/190) | Copy-ready design-first workflow artifact templates | Concrete D2 artifacts for the design-first playbook |
| [#191](https://github.com/Sohrabnazari/ai/pull/191) | GraphRAG traceability in the discussion map | Map/navigation handoff for the existing GraphRAG architecture |

This integrated guide is a cross-cutting adoption sequence, not a replacement for these focused changes. If a focused draft is later merged, update this snapshot and reuse its accepted artifacts. Do not implement a capability solely because its draft exists, and do not create a competing PR while its scope is still under review.

## 12. Pending companion PRs and integration order (audit: 2026-12-02)

The following workstreams were open during this audit. They are documentation/specification work, not proof of deployed runtime behavior. Re-fetch their current status and diffs before relying on them; do not create duplicate documents or start implementation from an unmerged branch without reconciling it with `main`.

| PR | Scope | Integration guidance |
|---|---|---|
| [#184](https://github.com/Sohrabnazari/ai/pull/184) | Adaptive design-interview policy and reuse of registered skills | Integrate with the design-first playbook; preserve the decision-frontier rule |
| [#185](https://github.com/Sohrabnazari/ai/pull/185) | Workflow-stage memory retrieval and governed context use | Reconcile with the context-engineering model; memory remains evidence, not authority |
| [#186](https://github.com/Sohrabnazari/ai/pull/186) | GraphRAG engineering lifecycle integration and canonical guide cleanup | Overlaps the discussion-map/README edits in #191; combine the non-conflicting content before merging |
| [#187](https://github.com/Sohrabnazari/ai/pull/187) | Navigation for the existing Claude automation/hooks playbook | Navigation-only; do not duplicate the playbook or event-driven MCP spec |
| [#188](https://github.com/Sohrabnazari/ai/pull/188) | Conversation-to-repository contribution preflight | Adopt as the mandatory audit/no-op/update/new-PR decision procedure |
| [#189](https://github.com/Sohrabnazari/ai/pull/189) | Cross-cutting context engineering model: skills, memory, retrieval and code intelligence | Integrate with #185 and #190; it is stacked on the already-merged #164 branch, so reconcile/retarget before merge |
| [#190](https://github.com/Sohrabnazari/ai/pull/190) | Copy-ready design-first workflow artifacts and templates | Use as the artifact format for briefs, specs, tickets, review and retrospectives; reconcile overlapping playbook edits with #184 |
| [#191](https://github.com/Sohrabnazari/ai/pull/191) | GraphRAG traceability into the implementation map | Overlaps #186's README/map changes; consolidate both rather than merging competing copies |

### Required reconciliation before implementation

1. Refresh all PR metadata and file diffs; the table is a dated audit snapshot, not live status.
2. Resolve overlapping edits to `README.md`, `CHANGELOG.md`, the design-first playbook and discussion map before merging. In particular, reconcile #186 with #191, #185 with #189, and #184 with #190.
3. Retarget/rebase stacked branches onto the current default branch after their intended parent is merged. Do not use a merged PR's historical head branch as a long-lived integration base.
4. Update this sequence's audit table after merges and distinguish **merged documentation**, **approved contract**, **implemented code**, **validated runtime**, and **deployed capability**.
5. Only then create implementation tasks from the canonical merged documents. The first pilot remains repository-only, isolated, read-only/synthetic and independently verified.

This section exists to prevent a future agent from mistaking several parallel draft PRs for one coherent, merged specification or duplicating their work.

## 13. Canonical references

- [AI-native discussion-to-implementation map](ai-native-discussion-to-implementation-map.md)
- [AI-native engineering control plane](ai-native-engineering-control-plane.md)
- [AI-native automation and agent-team patterns](ai-native-automation-and-agent-team-patterns.md)
- [Design-first engineering playbook](design-first-ai-native-engineering-playbook.md)
- [Cost-aware multi-provider routing](cost-aware-multi-provider-agent-routing.md)
- [Claude Code memory and Second Brain integration](claude-code-memory-and-second-brain-integration.md)
- [LLM Wiki knowledge compounding](llm-wiki-knowledge-compounding.md)
- [GraphRAG retrieval design](graphrag-brain-retrieval.md) and [hybrid GraphRAG architecture](ai-native-graphrag-architecture.md)
- [Claude Code automation and hooks playbook](claude-code-automation-and-hooks-playbook.md), [event-driven MCP automation](claude-code-event-driven-mcp-automation.md) and [hook debugging](hook-debugging.md)
- [Agent architecture and safe operations](ai-native-agent-architecture-and-safe-operations.md)
- [Supervised local agent execution worker](supervised-local-agent-execution-worker.md)
- [Remote AI Hub architecture](remote-ai-hub-architecture.md) and [implementation plan](remote-ai-hub-implementation-plan.md)
- [Herdr multi-agent terminal workspace](herdr-multi-agent-terminal-workspace.md)
- [Anthropic agentic engineering practices crosswalk](anthropic-agentic-engineering-practices.md)


## 14. Anthropic guide synthesis

The four Anthropic guides on organizational adoption, skills, agent architecture and code modernization are mapped to the existing platform in [Anthropic Agentic Engineering Practices](anthropic-agentic-engineering-practices.md).

The implementation decision is to strengthen existing owners rather than add infrastructure:
- skill design and evaluation extend Agent Intelligence and model/skill routing;
- execution-pattern selection extends existing agent profiles, workflow catalog and Engineering OS task contracts;
- adoption reuses shared instructions, packs, installer and repository onboarding;
- application modernization extends the existing migration, compatibility, test-impact and rollback standards;
- always-on work reuses Hub run/checkpoint/recovery and event automation contracts.

The first pilot should be one repository, a small set of recurring workflows and comparable golden tasks. Start with a single agent plus skills; add parallel or supervisory execution only when independent work, domain specialization or measured quality gains justify the coordination cost. This is documentation guidance only; no new runtime, scheduler, skill registry or agent registry is implemented here.
