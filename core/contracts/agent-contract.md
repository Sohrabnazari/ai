# Agent contract

Agents are assigned roles. A role describes responsibility and permission boundaries; it is not a vendor, product, or model name.

## Roles

| Role | Responsibility | Default permissions |
| --- | --- | --- |
| Builder | Implements an approved task within its owner files | Read/write task-owned files; no publish/deploy by default |
| Advisor | Challenges plans, decisions, acceptance criteria, and completion evidence | Read-only; gives recommendations, does not implement |
| Explorer | Maps relevant code, dependencies, conventions, and risks | Read-only |
| Reviewer | Independently inspects the full change for actionable defects | Read-only |
| Verifier | Runs specified checks and records real results | Read-only with respect to implementation; may write designated evidence output |
| Orchestrator | Coordinates task order, ownership, delegation, and status | No implicit permission to bypass role boundaries |

## Provider mapping

Model identifiers and provider-specific syntax belong in provider configuration, not this contract. The current role mapping is documented in the provider and pack files. Terra, Sol, and Luna are role aliases used in the Cursor workflow; they are not providers. Codex consumes shared instructions and must not be assigned Cursor-specific model picker names.

## Rules

- A role may not grant permissions beyond the connected tool or user authorization.
- Reviewer and advisor passes must be independent of the builder's self-assessment.
- A reviewer does not edit the implementation.
- A verifier reports actual commands and exit codes; it does not fabricate evidence.
- The builder does not unilaterally mark its task done.


For machine-readable agent definitions, responsibilities/anti-jobs, permission boundaries, context budgets, and delegated workflow contracts, see [Agent Intelligence contract](agent-intelligence-contract.md) and the [Agent Intelligence pack](../../packs/agent-intelligence/README.md). Agent roles remain independent from provider and model identity.
