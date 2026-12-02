# LangGraph orchestration pack

This pack defines a safe evaluation boundary for using LangGraph.js as an optional workflow engine around an existing coding-agent runtime.

## Install boundary

The pack installs only its guidance and machine-readable workflow contract under .ai/vendor/packs/langgraph-orchestration/. It does not install LangGraph, add dependencies to the target project, configure provider credentials, or start a server.

Install the companion skill separately:

~~~bash
npx skills add Sohrabnazari/ai --skill langgraph-orchestration -y -a claude-code
~~~

## Core rules

1. Keep Engineering OS as the source of truth for task state, dependencies, acceptance criteria, and approvals.
2. Keep the AI Native orchestrator as the source of truth for model routing, provider policy, budgets, MCP grants, and usage accounting.
3. Keep the AI Coding Hub as the source of truth for run attempts, artifacts, and audit events.
4. Use LangGraph only for resumable workflow execution; checkpoints are not a second task database.
5. Use the existing Claude Code CLI executor by default. Do not assume a Claude subscription grants Anthropic API access.
6. Keep worktree and path ownership grants outside the graph and validate them before every write.
7. Interrupt for human approval before implementation and before branch/PR publication where required.
8. Bind approval to the exact payload hash; invalidate approval if the payload changes.
9. Make side effects idempotent and create a new run attempt for retries.
10. Do not enable hosted tracing for private code or Brain content without privacy approval.

## Proposed lifecycle

Validate snapshot → retrieve scoped context → plan → approve plan → verify workspace grant → execute bounded task → verify → independent review → approve publication → publish branch/PR → report evidence.

The graph may propose a task transition but cannot mark the task complete by itself. The Engineering OS validates evidence and applies the transition.

## Benchmark requirement

Compare the LangGraph.js adapter with the existing SQLite workflow engine using the same Claude Code CLI executor, same model-routing policy, same repository snapshots, and same budgets. Cover API integration, a frontend feature, and complex debugging. Require five valid runs per workload per engine before making a performance or adoption claim.

See the repository's docs/langgraph-adoption-roadmap.md and docs/langgraph-workflow-contract.md for the full plan.
