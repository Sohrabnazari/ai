# Agent Intelligence contract

This contract extends [the shared agent role contract](agent-contract.md). It defines machine-readable profiles and delegated workflows; it does not replace Engineering OS task state or AI Coding Hub runtime ownership.

## Identity

- An agent ID identifies a stable, versioned role profile.
- Role identity is independent of provider, model, subscription, or CLI executable.
- Provider-specific model selection belongs to runtime routing configuration.
- Agent profiles are immutable for a run; a run records the exact profile version/hash it used.

## Required profile sections

Every profile defines responsibilities, anti-jobs, capabilities, filesystem scope, Git permissions, allowed/denied tools, secret access, external-action policy, compatible providers, context scope/budget, output contract, and approval requirements.

## Delegation

- The coordinator proposes a directed acyclic graph of bounded steps.
- Every step references a registered agent profile and declares dependencies, write scope, outputs, retry limit, and approval gate.
- Parallel writes require disjoint Engineering OS ownership claims. Existing E3 lease/fencing rules remain authoritative.
- The coordinator does not gain implementation permissions by coordinating a task.
- A workflow cannot introduce new task states; Engineering OS remains the lifecycle owner.

## Context

The Context Compiler emits a reference-based manifest. It records source, scope, sensitivity, trust state, content hash, inclusion decision, and token budget. Private and cross-project context is excluded unless explicitly authorized.

## Approval and execution

- Human plan approval precedes implementation.
- Protected external actions require approval bound to the exact action payload hash.
- Provider adapters cannot widen permissions in the canonical profile.
- Tool, filesystem, network, and secret restrictions must be enforced by the Hub/worker host; prompts are advisory only.
- Retries create new immutable run attempts. They do not mutate completed attempt records.

## Evidence and evaluation

Every run records profile/workflow versions, provider/model/runtime, context manifest reference, task and base revision, usage, latency, retry count, output artifacts, verification results, review findings, policy decisions, and correlation IDs. Operational views derive success/failure, retry rate, p50/p95 latency, token/cost attribution, budget utilization, review rework, policy denials, approval wait, ownership conflicts, and context efficiency from the existing append-only UsageEvent/AuditEvent records. Evaluation records distinguish contract_only from live_runtime evidence. Evaluation results must distinguish contract validation from live runtime tests.
