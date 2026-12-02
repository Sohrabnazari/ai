# Platform implementation boundaries

This document prevents the AI template repository, personal Brain, project repositories, and remote runtime from collapsing into one repository or duplicating state.

| Concern | Implement here (`Sohrabnazari/ai`) | Implement elsewhere |
|---|---|---|
| Shared instructions, contracts, schemas | Yes | No duplicate copies |
| Provider-native adapter definitions/examples | Yes | Runtime adapter execution in hub |
| Capability packs and project generators | Yes | Project-specific generated output in target repo |
| Safe pack installation and upgrades | Yes; extend existing manager | No second installer |
| Global Brain personal knowledge and raw exports | No | Brain repository/storage |
| Project Brain source context | Contract and bootstrap template only | Each project repo |
| Engineering OS APIs/database/UI | Contract/specs initially | Separate OS service/runtime or agreed hub service |
| AI Coding Hub API/orchestrator/database | No runtime implementation here | Prefer separate `ai-hub` repository |
| Worker images, secrets, deployment | No | Hub deployment repository/infrastructure |
| Run artifacts and audit records | Contract/reference only | Hub storage with project-scoped access |

## Integration rules

1. Pin this repository by release or immutable commit in every project/hub configuration.
2. Generate one canonical `.ai/` configuration and provider-specific projections from it.
3. Treat provider files as adapters; never fork shared instructions per provider.
4. Extend `installer/manage.py`; do not add a parallel `cp -rf` installer.
5. Keep Project Brain source in the project repository. The hub may index it but must not silently rewrite it.
6. Keep Engineering OS task state authoritative. The hub stores run attempts and references task IDs.
7. Keep model routing and MCP policy centralized, but preserve provider-specific capability gaps.
8. Store no credentials, private notes, raw personal exports, or runtime database records in this public repository.
9. Require explicit approval before promoting project learnings into global knowledge.
10. Do not implement a dashboard before stable task/run/approval contracts and a working vertical slice exist.


## AI-assisted development module contracts

The four-module contract foundation is maintained in this repository:

- Agent Router: `core/contracts/agent-router-contract.md`
- DAG Scheduler: `core/contracts/dag-scheduler-contract.md`
- Agent Runtime: `core/contracts/agent-runtime-contract.md`
- Workspace Manager: `core/contracts/workspace-manager-contract.md`

See [the architecture](ai-development-orchestrator.md) and [implementation plan](ai-development-orchestrator-plan.md). These are reusable contracts and validation assets, not running services. Implement the runtime modules in the separate AI Coding Hub repository.
