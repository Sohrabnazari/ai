# Multi-agent orchestration

A provider-neutral capability pack for evaluating and integrating agent coordination tools into the AI Native Software Engineering platform.

This pack evaluates four requested upstream projects—Loop Engineering, Open SWE (now presented upstream as Robin), Agent Squad, and Ruflo. It does not bundle or vendor any upstream runtime.

## What it provides

- Responsibility map for recurring engineering loops, coding execution, agent routing, and agent harnesses.
- Provider-neutral integration boundaries that preserve Engineering OS and AI Coding Hub ownership.
- Machine-readable candidate catalog, five-phase roadmap, and controlled benchmark protocol.
- Safe operating model for bounded teams, worktrees, verification, and human approval.
- Read-only Loop Engineering report tool, deterministic Agent Squad routing baseline, and Open SWE/Ruflo preflight tools.

## Install

```bash
python3 installer/manage.py plan /path/to/project multi-agent-orchestration
python3 installer/manage.py install /path/to/project multi-agent-orchestration
python3 installer/manage.py install /path/to/project multi-agent-orchestration --apply
```

Review the plan before applying. The installer writes only under .ai/vendor/packs/ and retains its ownership, conflict, backup, and rollback rules.

## Documents

- [Integration matrix](integration-matrix.md)
- [Research assessment](research-assessment.md)
- [Platform integration contract](../../docs/agent-orchestration-integration.md)
- [Team operating model](team-operating-model.md)
- [Benchmark protocol](benchmark-protocol.md)
- [Five-phase adoption roadmap](roadmap.md)
- [Phase 3 adapter spike workbench](phase-3-adapter-spikes.md)

## Decision summary

| Upstream | Primary responsibility | Decision |
|---|---|---|
| Loop Engineering | Recurring repository maintenance loops | Adopt patterns; pilot bounded loops |
| Open SWE / Robin | Asynchronous coding execution and PR lifecycle | Prototype behind an isolated runtime adapter |
| Agent Squad | Intent routing and specialist-agent dispatch | Evaluate selectively against a small custom router |
| Ruflo | Coding-agent harness, hooks, MCP, and monitoring | Sandbox only; do not make it the system of record |

Do not deploy all four as competing orchestration layers. They occupy different boundaries and should remain replaceable.

## Non-goals

- No vendored copy of any upstream application or runtime.
- No duplicate Brain store, task ledger, approval system, scheduler database, or usage ledger.
- No claim that multi-agent execution is faster, cheaper, or more reliable than a single agent.
- No provider credentials, private project data, or runtime services.
- No automatic push, merge, release, deployment, or production access.

## Evidence status

Research, integration contracts, and four local spike tools are implemented. **Zero of four upstream runtimes have been validated.** The Loop tool is read-only; Open SWE and Ruflo preflights do not start runtimes; the Agent Squad tool is a deterministic baseline, not the upstream package. Phase 3 remains in progress until sandboxed experiments produce run-level evidence.
