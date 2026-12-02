# Agent orchestration integration matrix

Snapshot: 2026-11-29. This is an architectural fit assessment, not a production compatibility certification.

| Project | Category | Best use | Decision | Must not own |
|---|---|---|---|---|
| [Loop Engineering](https://github.com/cobusgreyling/loop-engineering) | Continuous operations | Scheduled triage, CI/PR babysitting, dependency and maintenance sweeps | Adopt patterns; pilot first | Canonical tasks, approvals, global memory, unrestricted write authority |
| [Open SWE / Robin](https://github.com/langchain-ai/open-swe) | Coding execution | Investigate an issue, implement in a sandbox, verify, prepare a PR | Prototype behind a coding-runtime adapter | Global orchestration policy, durable task state, unrestricted GitHub credentials |
| [Agent Squad](https://github.com/2FastLabs/agent-squad) | Intent routing | Route requests to focused specialists; optionally coordinate bounded subagents | Evaluate selectively; compare with a custom router | Code execution, workspaces, canonical task state |
| [Ruflo](https://github.com/ruvnet/ruflo) | Agent harness | Study hooks, MCP integration, lifecycle, and run observability | Sandbox only; adopt individual patterns if justified | Authoritative memory, task state, permissions, another control plane |

## Platform mapping

| Platform plane | Canonical owner | Candidate contribution |
|---|---|---|
| Global Brain / Project Brain | Existing Brain architecture and AgentMemory | Candidates consume scoped context; none becomes canonical knowledge |
| Engineering OS | Task, dependency, ownership, approval, and evidence contracts | Candidate task IDs map to OS IDs; no duplicate task DB |
| AI Coding Hub | Planned Hub control plane | Owns routing policy, run attempts, budgets, audit, approvals |
| Coding execution | Provider adapters and isolated workers | Open SWE is the first prototype candidate |
| Continuous operations | OS scheduler / Hub policies | Loop Engineering supplies reusable loop patterns |
| Specialist routing | Hub-owned router; Agent Squad optional | Classify and delegate; persist lifecycle in Engineering OS |
| Agent harness | Provider-native runtime and Hub adapter | Ruflo is optional, not a required dependency |

## Selection rules

1. One owner per responsibility. Do not combine frameworks to solve the same layer.
2. Keep the existing Codex/Cursor workflow as baseline and fallback.
3. Use Open SWE only inside a sandbox with scoped repository access and explicit network/credential policy.
4. Start Loop Engineering in report-only mode; enable assisted changes only after verifier quality is measured.
5. Agent Squad must beat a small deterministic router on measurable complexity or quality.
6. Ruflo must pass permission, hook, memory, and dependency audits in a disposable environment.
7. Pin upstream commits/releases and record license, model, runtime, and configuration versions in every evaluation run.

## Status

The four candidates have been researched and assigned integration boundaries. These are not runtime test results.
