---
name: langgraph-orchestration
description: Design, review, or evaluate a LangGraph.js workflow adapter around an existing coding-agent runtime without transferring task ownership, model routing, permissions, or billing to the framework. Use when designing a durable multi-step engineering workflow, evaluating LangGraph.js, or reviewing a proposed LangGraph integration.
---

# LangGraph orchestration

Use this skill when designing a durable multi-step engineering workflow, evaluating LangGraph.js, or reviewing a proposed integration with the AI Native Software Engineering platform.

## Read first

1. Read the installed pack guidance at .ai/vendor/packs/langgraph-orchestration/ORCHESTRATION.md.
2. Read the target project's current architecture and workflow-engine contract.
3. If working in the AI Native template repository, consult:
   - docs/langchain-adoption-assessment.md
   - docs/langgraph-workflow-contract.md
   - docs/langgraph-adoption-roadmap.md
   - registry/langgraph-adoption-roadmap.json

## Non-negotiable ownership boundaries

- Engineering OS owns task status, dependencies, acceptance criteria, and approvals.
- AI Coding Hub owns run attempts, usage, artifacts, and audit.
- The custom orchestrator owns provider/model routing, budgets, MCP policy, and execution profiles.
- The worker manager owns workspaces, worktrees, path claims, and leases.
- LangGraph owns only the resumable workflow execution state.
- The existing Claude Code CLI adapter remains the default coding executor.
- Do not use Anthropic API model integrations by default; a Claude subscription is not an API credential.
- Do not put credentials, secret-bearing environment values, or unrestricted tool outputs in graph checkpoints.
- Require action-hash-bound approval before publication. Merge and deployment stay disabled in the initial pilot.

## Workflow design

Prefer deterministic nodes for validation, policy checks, workspace grants, verification, evidence capture, and reporting. Use model-driven nodes only for bounded planning, coding, or review tasks.

Persist checkpoints around side effects. Make every external action idempotent. Revalidate approvals, base SHA, policy snapshot, and workspace leases after resuming. A retry must create a new immutable run attempt.

## Evaluation discipline

Compare the candidate with the existing workflow engine using identical task specifications, base commits, executor, model routing, permissions, budgets, and verification commands.

Use three workloads: API integration, frontend feature, and complex debugging. Require five valid runs per workload per engine. Report failures and invalidated runs; do not cherry-pick successful traces. Measure correctness, review findings, latency, retries, recovery, duplicate side effects, usage, and maintenance effort.

Do not claim LangGraph improves productivity or quality before the benchmark completes. If it adds operational complexity without a measurable advantage, retain the custom engine.
