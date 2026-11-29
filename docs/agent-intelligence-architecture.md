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
| Instruction Registry | Provider-neutral instructions, approved patterns, templates, and provenance | Global Brain / this repository |
| Context Compiler | Resolve scoped context, rank it, enforce budgets, emit a reproducible package | Brain service boundary |
| Workflow Catalog | Research, plan, implement, review, verify, handover, and memory proposal workflows | Shared core |
| Provider Adapters | Project canonical instructions/workflows into provider-specific formats | Provider layer |
| Compatibility Registry | Record tested provider/CLI versions and capability gaps | Agent Intelligence |
| Evaluation Engine | Golden tasks, regression cases, scoring, and evidence | Agent Intelligence |
| Research Intake | Catalog sources, quarantine raw material, extract reviewed patterns | Research registry |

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
