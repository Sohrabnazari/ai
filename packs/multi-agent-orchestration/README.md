# Multi-agent orchestration

A provider-neutral capability pack for evaluating and operating coordinated AI coding teams.

This pack captures the reusable operating model, benchmark protocol, and evidence-backed assessment prompted by the review of [777genius/agent-teams-ai](https://github.com/777genius/agent-teams-ai). It complements frontend and review-loop packs; it does not replace a coding runtime, Engineering OS, or Remote AI Hub.

It also defines an optional [Hermes Agent runtime integration](hermes-runtime-integration.md). Hermes is an execution backend for bounded parent/child agent runs; it is not the task database, scheduler, provider gateway, or workspace authority.

## What it provides

- Bounded team model: coordinator, advisor, implementers, reviewer, verifier, and human operator.
- Rules for task ownership, disjoint write scopes, worktree isolation, handoffs, review, and approval.
- Hermes adapter contract and capability/limitation mapping.
- Repeatable single-agent versus multi-agent engineering benchmark.
- Assessment of Agent Teams AI architecture, upstream benchmark claims, security, and licensing.

## Install

~~~bash
python3 installer/manage.py plan /path/to/project multi-agent-orchestration
python3 installer/manage.py install /path/to/project multi-agent-orchestration
python3 installer/manage.py install /path/to/project multi-agent-orchestration --apply
~~~

Review the plan before applying. The installer writes only under .ai/vendor/packs/ and retains ownership, conflict, backup, and rollback rules.

Install the companion skill separately when needed:

~~~bash
npx skills add Sohrabnazari/ai --skill multi-agent-evaluation -y -a claude-code
~~~

## Documents

- [Team operating model](team-operating-model.md)
- [Hermes runtime integration contract](hermes-runtime-integration.md)
- [Benchmark protocol](benchmark-protocol.md)
- [Agent Teams AI and Hermes assessment](research-assessment.md)
- [Five-phase adoption roadmap](roadmap.md)

## Explicit non-goals

- No claim that multi-agent execution is faster, cheaper, or more reliable than a single agent.
- No embedded copy of Agent Teams AI desktop application or Hermes runtime.
- No provider credentials, private project data, or runtime services.
- No automatic push, merge, release, or deployment.
- No replacement for Engineering OS task state or Remote AI Hub runtime.

## Evidence status

The upstream Agent Teams AI model gauntlet is a narrow integration test of agent communication through one OpenCode execution path. Its small sample does not establish coding productivity. Hermes documentation establishes available runtime capabilities, not productivity or security in this deployment. Use the protocol in this pack to collect local, reproducible evidence before adopting either runtime.
