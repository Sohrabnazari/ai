# LangChain / LangGraph adoption assessment

Status: architecture assessment and proposed adoption boundary. This is not a production integration or a benchmark result.

## Executive decision

**Evaluate LangGraph.js as an optional workflow engine; do not adopt the full LangChain stack as the AI Native platform foundation.**

The current architecture already has a Claude Code execution runtime, a custom model/task router, MCP policy, isolated Git worktrees, Engineering OS task ownership, and SQLite-backed local orchestration state. Replacing those boundaries with a framework would add a second control plane and make the system harder to reason about.

LangGraph is worth a controlled prototype where durable, resumable, stateful workflows provide a concrete advantage over the existing SQLite workflow engine. LangChain.js is useful only for specific model/tool abstractions or middleware that the existing runtime does not already provide.

## What each component contributes

| Component | What it provides | Fit in this platform | Decision |
|---|---|---|---|
| LangChain.js | Model/tool abstractions, agent harness, middleware, structured model interactions | Useful for API-backed model calls or a custom tool loop; does not replace Claude Code CLI | Optional adapter |
| LangGraph.js | Stateful graph execution, checkpoints, interrupts, resumability, deterministic + agentic steps | A candidate for complex multi-step task orchestration and approval pauses | Prototype |
| LangSmith | Tracing, debugging, datasets, offline/online evaluation | Useful for controlled evaluation; trace data requires privacy review | Optional, disabled by default |
| Deep Agents | Higher-level planning, filesystem tools, subagents, context management | Overlaps with Claude Code's coding harness and our existing agent/worktree model | Defer |

LangChain's current documentation describes createAgent as a configurable model/tool/middleware harness. LangGraph is the lower-level option for advanced deterministic and agentic workflows. LangSmith can trace and evaluate agents built with either framework.

## Where it can help

1. **Durable task workflows:** persist execution state between plan, implementation, review, and verification.
2. **Human approval pauses:** interrupt before plan approval, branch publication, or pull-request creation, then resume after an explicit decision.
3. **Failure recovery:** resume from a known checkpoint instead of replaying already-completed expensive steps.
4. **Conditional workflow paths:** retry, request clarification, escalate, or stop based on typed outcomes.
5. **Workflow observability:** capture node transitions, timings, errors, retries, and tool/model invocation metadata.
6. **Future provider adapters:** use LangChain model integrations only where the hub actually needs API-backed model calls.

## What it must not own

| Concern | Existing owner | Framework boundary |
|---|---|---|
| Global and Project Brain knowledge | Brain repositories/services | LangGraph may call retrieval tools; it does not own canonical knowledge |
| Task status, dependencies, acceptance criteria | Engineering OS | Graph state references task IDs and evidence; it cannot independently complete a task |
| Model selection and routing policy | AI Native orchestrator | Keep the custom router; graph nodes request a resolved execution profile |
| Claude Code execution | Existing Claude Code CLI adapter | Invoke through a bounded executor node; do not replace it with an API model call by default |
| MCP permissions and tool grants | Hub policy gateway | Framework tools must pass through the existing policy boundary |
| Worktree ownership and concurrency | Engineering OS / worker manager | Graph receives a granted workspace; it does not invent ownership |
| Budgets, usage ledger, and audit | AI Coding Hub | Emit normalized events to the existing ledger |
| Approval decisions | Engineering OS / human operator | Interrupts are a transport for approval, not the approval system of record |

## Claude Ultra subscription constraint

The initial operating constraint is **one Claude Ultra subscription and no additional paid model/API providers**.

A LangChain Anthropic integration normally uses Anthropic API credentials and API billing. It does not inherit or convert a Claude Ultra subscription into API access. Therefore:

- Keep Claude Code CLI as the default execution runtime and preserve its existing authenticated session.
- If LangGraph is tested, call the existing Claude Code CLI adapter from a graph node; validate the exact headless/session behavior before relying on it.
- Do not add Anthropic API model integrations, API keys, or API-backed model calls to the default path.
- Keep any future API-backed adapter behind a separate credential mode, budget, and explicit approval.
- Do not claim that a CLI invocation is covered by the subscription until the exact usage and account terms are verified.

## Recommended TypeScript boundary

Use the existing TypeScript orchestrator as the owner of intake, task policy, model routing, budgets, MCP grants, and run records.

A future LangGraph.js adapter may own the execution graph for one run:

- Input: immutable task/run snapshot, approved plan, workspace grant, resolved execution profile.
- Nodes: retrieve context, plan, approval interrupt, execute bounded work, verify, review, publication approval interrupt, report.
- Side effects: use existing OS/Hub APIs and the existing Claude Code CLI adapter.
- Output: typed run result, evidence references, artifact references, usage events, and audit events.

Keep the framework behind a replaceable WorkflowEngine interface. The current SQLite workflow implementation remains the baseline and fallback.

## Persistence and state ownership

- Engineering OS remains authoritative for task state and approval records.
- AI Coding Hub remains authoritative for run attempts, usage, artifacts, and audit.
- LangGraph checkpoints are execution-resume state only. They must not become a second task database.
- For the local prototype, evaluate a checkpoint adapter alongside the existing SQLite store.
- For the future remote runtime, use the platform's PostgreSQL durability target after the H1 control-plane foundation exists.
- A retry creates a new immutable run attempt. Do not mutate or silently replay a terminated attempt.

## Security and privacy

- Never place provider credentials, environment dumps, or secret-bearing files in graph state or checkpoint payloads.
- Treat repository content, retrieved Brain content, model output, and tool output as untrusted input.
- Require tool grants and path-scoped workspace claims before graph nodes can perform side effects.
- Bind approvals to canonical action payload hashes; any changed payload invalidates the approval.
- Keep push, pull-request creation, merge, release, deployment, and destructive actions approval-gated.
- LangSmith tracing remains off until trace redaction, retention, data residency, access control, and cloud/self-hosted deployment are reviewed. Banking/project source code and private Brain content must not be sent to a hosted trace service by default.

## Adoption rule

Do not add a framework because it is popular or because it reduces the amount of code in a demo. Adopt only if a reproducible benchmark shows a material advantage in workflow reliability, recovery, maintainability, or operational effort without weakening permissions, privacy, task-state ownership, or cost controls.

## Official references

- [LangChain.js repository](https://github.com/langchain-ai/langchainjs)
- [LangGraph.js repository](https://github.com/langchain-ai/langgraphjs)
- [LangChain agent overview](https://docs.langchain.com/oss/javascript/langchain/overview)
- [LangGraph.js overview](https://docs.langchain.com/oss/javascript/langgraph/overview)
- [LangGraph persistence](https://docs.langchain.com/oss/javascript/langgraph/persistence)
- [LangGraph interrupts](https://docs.langchain.com/oss/javascript/langgraph/interrupts)
- [LangChain middleware](https://docs.langchain.com/oss/javascript/langchain/middleware)
- [LangSmith evaluations](https://www.langchain.com/langsmith/evaluation)
