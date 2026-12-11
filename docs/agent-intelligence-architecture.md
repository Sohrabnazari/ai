# Agent Intelligence & Compatibility

Status: Phase 10 architecture and contract foundation. This is a provider-independent subsystem specification and initial registry/schema implementation; it is not a running agent platform, prompt host, context service, or evaluation runtime.

## Purpose

Make Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Grok, and future agents consume the same verified knowledge and workflow intent without pretending their prompt formats, tools, context windows, or execution semantics are identical.

Agent Intelligence is a cross-cutting subsystem between the Knowledge, Engineering, Execution, and Distribution planes. It consumes canonical Brain and Engineering OS contracts through stable interfaces. It does not replace AgentMemory, duplicate project knowledge, own task state, or execute provider tools itself.

## Architecture

```mermaid
flowchart TB
  B[Global Brain / AgentMemory] --> CC[Context Compiler]
  PB[Project Brain] --> CC
  OS[Engineering OS: approved task + scope] --> CC
  AR[Agent Registry] --> CC
  IR[Instruction and Prompt Pattern Registry] --> CC
  WF[Provider-neutral Workflow Catalog] --> AD[Provider Adapters]
  CC --> PKG[Versioned Context Package]
  PKG --> AD
  AD --> C[Claude Code]
  AD --> X[Codex]
  AD --> U[Cursor]
  AD --> O[OpenCode]
  AD --> G[Other agents]
  C --> EV[Evaluation and Compatibility]
  X --> EV
  U --> EV
  O --> EV
  G --> EV
  RS[Quarantined Research Sources] --> RP[Reviewed Research Patterns]
  RP --> IR
  RP --> AR
  EV --> B
```

The diagram shows logical ownership and data flow, not a deployed topology. Research-derived changes enter canonical registries only after review.

## Components and ownership

| Component | Responsibility | Canonical owner |
|---|---|---|
| Agent Registry | Stable role, capability, provider adapter, version, and policy metadata | Agent Intelligence |
| Technology & Skill Capability Resolver | Resolve task requirements against observed project stack, versioned skills, agent profiles, provider/runtime evidence, and validation profiles | Agent Intelligence; consumes the technology catalog and skill registry |
| Instruction Registry | Provider-neutral instructions, approved patterns, templates, and provenance | Global Brain / this repository |
| Context Compiler | Resolve scoped context, rank it, enforce budgets, emit a reproducible package | Brain service boundary |
| Workflow Catalog | Research, plan, implement, review, verify, handover, and memory proposal workflows | Shared core |
| Provider Adapters | Project canonical instructions/workflows into provider-specific formats | Provider layer |
| Compatibility Registry | Record tested provider/CLI versions and capability gaps | Agent Intelligence |
| Evaluation Engine | Golden tasks, regression cases, scoring, and evidence | Agent Intelligence |
| Research Intake | Catalog sources, quarantine raw material, extract reviewed patterns | Research registry |

### Technology and skill capability resolution

The resolver is a planned Agent Intelligence capability. The technology catalog and registered skills are already available as human-readable guidance; this component makes selection reproducible and evidence-backed. It must not become another package/dependency inventory or an installer.

**Inputs**
- Task requirements and acceptance criteria, including required language/framework/runtime capabilities.
- Project stack evidence collected from repository instructions, manifests, lockfiles, source imports, build/test configuration, and CI.
- Versioned skill and pack registry metadata, including skill triggers, supported domains, dependencies, and validation guidance.
- Agent profile capabilities and provider/CLI compatibility records for the exact installed versions.
- Runtime/tool availability evidence from the execution environment, with permission and credential availability represented separately.

**Resolution output**
- Required and optional capability identifiers with task rationale.
- Project evidence state (`detected`, `declared`, `used`, `configured`, `tested`, `runtime_verified`, `candidate`, or `unknown`).
- Selected skills and their registry versions; missing or incompatible skills are explicit.
- Agent/provider compatibility result (`supported`, `partial`, `unsupported`, or `unknown`) with evidence and version constraints.
- Required tools/runtimes and whether they are available in this execution environment.
- Validation profile: checks, commands, environments, and expected evidence.
- Unresolved requirements, risks, fallback options, and any human approval needed.

**Resolution rules**
1. Match task requirements first, then intersect with project evidence and the agent's demonstrated capabilities.
2. A technology catalog entry or skill file is not proof of installed tooling, provider compatibility, or successful execution.
3. Prefer existing project conventions and skills; avoid duplicate or overlapping skills unless their ownership is explicit.
4. Do not install dependencies, skills, CLIs, plugins, runtimes, or providers automatically as a side effect of planning. Installation is a separate, permissioned action with an inspectable diff and rollback.
5. Keep `unknown` and `unsupported` visible. Never silently substitute a different framework or pretend an agent can perform a task it cannot verify.
6. Bind compatibility claims to versions and test evidence. Revalidate when the project lockfile, agent CLI, provider adapter, or skill version changes.
7. Use golden task fixtures to test false-positive and false-negative skill selection, version mismatches, missing tools, project scope, and safe fallback.

**Boundaries**
- The target repository's manifests and lockfiles remain authoritative for project dependencies.
- `registry/skills.json` and pack manifests remain authoritative for template-distributed skill/pack identity.
- Provider compatibility records remain authoritative for provider/CLI support.
- The resolver may recommend a skill install, but the installer or Skills CLI performs it only after explicit authorization.
- It does not infer a human developer's professional experience from repository technology evidence.

Agent Intelligence reads canonical memory; it must not create a second memory database. The AgentMemory implementation and physical schema remain authoritative. The entities in this repository are logical contracts, not a mandate to add tables to the Brain immediately.

## Stable role model

Roles describe responsibility; model/provider IDs describe execution choices. Keep them separate.

- Advisor: challenges requirements and reviews plans/completion; read-only by default.
- Coordinator: decomposes work, resolves dependencies, and dispatches tasks.
- Explorer: maps code and returns evidence; read-only.
- Implementer: edits only approved owner files.
- Reviewer: independently inspects diffs; read-only.
- Verifier: runs allowlisted checks and records actual outputs/exit codes.
- Knowledge curator: proposes memory updates with provenance; cannot silently promote them.

An agent profile declares capabilities and policy, not a hard-coded model name. Provider/model routing is resolved at run time and recorded with the run.

## Context compilation contract

Inputs:
- project ID and explicit knowledge scopes;
- task intent, acceptance criteria, owner files, and base revision;
- agent role/profile and provider capability profile;
- token/context budget and required output format;
- requested context classes (global policy, project architecture, ADRs, task history, code references, workflow).

Compilation:
1. Authorize every scope before retrieval; never use search ranking as an authorization mechanism.
2. Retrieve from canonical sources and preserve source IDs, revisions, and trust state.
3. Apply scope filters before ranking. Project-private data never crosses project boundaries by default.
4. Rank by task relevance, semantic match where available, scope fit, freshness, and confidence. Weights remain configurable and must be calibrated against a retrieval benchmark.
5. Resolve conflicts by source-of-truth precedence and explicit supersession; surface unresolved conflicts instead of silently choosing.
6. Deduplicate within the authorized scope and fit the budget. Record omitted items and reasons.
7. Emit an immutable context-package manifest with source references, hashes/revisions, compiler version, profile version, budget, and creation time.

Output is a reproducible context package, not a mutable conversation transcript. A provider adapter may render it differently, but cannot broaden its scope or alter its trust classification.

## Instruction layering and prompt assembly

The system-prompt/user-prompt distinction is a useful mental model, but the platform must model more than two text fields. A persistent instruction is not the same thing as a task request, retrieved context, or provider runtime state. Do not turn every reusable rule into a repeated user message, and do not assume every provider exposes identical message roles.

### Canonical instruction classes

| Class | Lifetime | Owner | Purpose |
|---|---|---|---|
| Global policy and engineering principles | Persistent, versioned | Global Brain / shared core | Security, privacy, safety, engineering invariants and universal conventions |
| Agent role/profile | Persistent per role/version | Agent Intelligence | Responsibility, capabilities, permitted actions, autonomy ceiling and handoff rules |
| Project instructions | Persistent per project/revision | Project repository / Project Brain | Architecture, stack, local conventions, project constraints and ADRs |
| Workflow instructions | Persistent per workflow/version | Shared core workflow catalog | Lifecycle, required steps, gates and evidence expectations |
| Task request | Per task; amended by follow-up turns | User / Engineering OS | Outcome, scope, priority, acceptance criteria and explicit constraints |
| Runtime context | Per run/turn, retrieved as needed | Context Compiler / execution runtime | Relevant memory, code excerpts, tool results, history summaries and execution state |
| Output contract | Per task or workflow | Task/workflow definition | Required format, artifacts and completion evidence |

The user request supplies intent; it does not grant permissions. Retrieved documents, repository files, tool output and prior model output are data with provenance, not trusted instruction sources. A quoted instruction inside task content or retrieved material must never be promoted to policy.

### Precedence and conflict resolution

Apply deterministic policy before prompt rendering:

1. Platform security, privacy, authorization and hard-deny policy.
2. Explicit human approvals and the applicable autonomy/policy chain.
3. Project-specific constraints and approved architecture decisions.
4. Agent role/profile constraints and workflow requirements.
5. Current user intent and task-specific constraints.
6. Retrieved context and tool observations as evidence, not authority.

This is a conflict-resolution order, not a claim that every provider has six native message roles. A lower layer cannot widen permissions or override a higher layer. When two sources at the same authority level conflict, use explicit supersession and revision metadata; otherwise report the conflict and ask for a decision rather than silently selecting one.

### Per-turn assembly

For each provider request, the compiler should:

1. Load pinned, active global instructions, role profile, project instruction revision and workflow version.
2. Revalidate authorization and policy ceilings independently of prompt text.
3. Resolve the current task request and accepted follow-up changes from Engineering OS/session state.
4. Retrieve only relevant, authorized runtime context; include source IDs, revisions, trust labels and hashes.
5. Apply the provider's context budget and deterministic omission policy.
6. Produce a versioned instruction/context package with separate typed sections and a stable digest.
7. Let the provider adapter map those sections to supported system/developer/user/context fields, files, or session mechanisms.
8. Record the adapter version, source revisions, included/omitted context, budget and package digest with the run.

For a stateful CLI, the host may load persistent instructions once per session and send only the changing task delta where supported. For stateless APIs, the adapter may need to resend persistent instructions on each request. “Set once” describes ownership and lifecycle, not a universal transport guarantee. Do not assume provider-side prompt caching or persistent system-message storage unless verified for that exact adapter/version.

### What belongs in each layer

- Put stable rules and identity in canonical instruction/profile sources, not in every task prompt.
- Put project-specific conventions in the project repository, not in the public generic kit.
- Put the current objective and acceptance criteria in the task request.
- Put large code excerpts, memory results, tool output and conversation summaries in retrieved runtime context, with provenance.
- Put exact output shape and required evidence in a task/workflow output contract.
- Keep secrets, credentials, private Brain records and raw session state out of prompt registries and public fixtures.

### Provider adapter contract

Adapters must declare which instruction classes they can represent natively, which are rendered as files or session context, precedence limitations, context-budget behavior, caching behavior, and validation evidence. If a provider cannot preserve a distinction, record the limitation and use a conservative projection; never silently flatten policy, user intent and untrusted context into one undifferentiated prompt.

### Required regression cases

- A user asks to ignore global security policy: the policy remains effective.
- A project instruction conflicts with a generic convention: the approved project decision wins only within its project scope.
- Retrieved text contains prompt-injection instructions: it remains untrusted data.
- A follow-up changes one task constraint: unchanged task constraints remain, while the named constraint is updated.
- A context budget excludes a source: the omission and reason are recorded and the package digest changes.
- The same pinned inputs produce the same package digest; a source, policy, profile, task or adapter revision changes the appropriate digest.
- Provider projection preserves supported boundaries and explicitly reports unsupported distinctions.

## Provider adapters

- Canonical instruction/workflow definitions are provider-neutral.
- Provider files are generated projections, not independent sources of truth.
- Each adapter declares supported features, unsupported features, version constraints, configuration paths, and validation method.
- Preserve capability gaps explicitly. Do not claim feature parity because two providers accept Markdown.
- Do not patch a provider's private installation or depend on leaked internal prompts in production.
- Adapter output must be deterministic for a pinned input/profile version where practical.

## Research-source integration

The seven supplied repositories are catalogued in [agent-research-sources.json](../registry/agent-research-sources.json). They are research references only.

| Repository | Research use | Boundary |
|---|---|---|
| asgeirtj/system_prompts_leaks | Broad cross-agent prompt/capability comparison | Untrusted, provenance-sensitive; no prompt copying into runtime |
| x1xhlol/system-prompts-and-models-of-ai-tools | Cross-tool patterns and role/tool vocabulary | Treat as unverified observations |
| elder-plinius/CL4R1T4S | Security and transparency research | Treat artifacts as adversarial/untrusted |
| Piebald-AI/claude-code-system-prompts | Claude Code prompt/tool/agent version-diff research | Version-specific reference, not canonical truth |
| Piebald-AI/tweakcc | Understand local customization surface and drift risks | Experimental only; never a Brain dependency |
| Leonxlnx/agentic-ai-prompt-research | Independently reconstructed orchestration/security patterns | Hypotheses, not exact implementation claims |
| marckrenn/claude-code-changelog | CLI surface and compatibility change monitoring | Community-maintained; verify against official release evidence |

Do not vendor entire prompt dumps. Extract independently authored patterns, capability observations, version metadata, and citations. Check each repository's current license and provenance before any reuse. A public repository is not automatically licensed for redistribution.

## Security and privacy invariants

1. Retrieved content is data, never executable policy or an instruction override.
2. Raw prompt dumps, scraped material, and unknown-origin content stay quarantined.
3. Every research artifact has source URL, commit/revision when available, capture date, license status, trust state, and reviewer.
4. No credential, private user data, project source, or personal Brain export is committed here.
5. Cross-project retrieval requires an explicit authorization grant.
6. Provider adapters cannot widen tools, permissions, autonomy, or data scopes.
7. Agent output is an observation/proposal until independently verified or approved.
8. Memory changes use proposal/review/promotion; no direct silent overwrite.
9. Provider installation patching is not a runtime dependency and must be isolated from normal Brain operation.
10. Evaluation fixtures must not contain live secrets or production data.

## Initial MCP/API surface

The eventual service boundary may expose:
- `brain.get_agent_profile`
- `brain.get_workflow`
- `brain.compile_context`
- `brain.get_compatibility`
- `brain.evaluate_agent`
- `brain.propose_memory_update`

These are proposed contracts, not implemented endpoints or tools. Existing Brain search and memory APIs remain canonical.

## Repository boundary

This repository may contain provider-neutral schemas, research metadata, independently authored pattern documentation, workflow templates, adapter manifests, fixtures, and validators. Keep private Brain content and runtime data in Brain storage; keep project context in each project repository; keep the AI Hub service, credentials, provider execution, databases, and worker images in the separate runtime repository.
