# Multi-agent orchestration

A provider-neutral capability pack for evaluating and operating coordinated AI coding teams.

This pack captures the reusable operating model, benchmark protocol, and evidence-backed assessment prompted by the review of 777genius/agent-teams-ai. It complements the frontend and review-loop packs; it does not replace a coding runtime, Engineering OS, or Remote AI Hub.

## What it provides

- A bounded team model: coordinator, advisor, implementers, reviewer, verifier, and human operator.
- Rules for task ownership, disjoint write scopes, worktree isolation, handoffs, review, and approval.
- A repeatable single-agent versus multi-agent engineering benchmark.
- An assessment of Agent Teams AI architecture, upstream benchmark claims, security, and licensing.
- An optional Hermes Agent runtime integration contract.
- A reproducible benchmark runner for local adapter-driven evaluation.

## Install

~~~bash
python3 installer/manage.py plan /path/to/project multi-agent-orchestration
python3 installer/manage.py install /path/to/project multi-agent-orchestration --apply
~~~

The installer writes only under .ai/vendor/packs/ and retains its ownership, conflict, backup, and rollback rules.

Install the companion skill separately when needed:

~~~bash
npx skills add Sohrabnazari/ai --skill multi-agent-evaluation -y -a claude-code
~~~

## Documents and tools

- Team operating model: team-operating-model.md
- Benchmark protocol: benchmark-protocol.md
- Agent Teams AI assessment: research-assessment.md
- Five-phase roadmap: roadmap.md
- Hermes runtime integration contract: hermes-runtime-integration.md
- Harness usage: ../../tools/multi-agent-benchmark/README.md
- Example plan: ../../examples/multi-agent-benchmark/plan.example.json

The harness is repository tooling and is not copied into target projects by the capability-pack installer.

## Explicit non-goals

- No claim that multi-agent execution is faster, cheaper, or more reliable than a single agent.
- No embedded copy of Agent Teams AI or Hermes runtime.
- No provider credentials, private project data, or runtime services.
- No automatic push, merge, release, or deployment.
- No replacement for Engineering OS task state or Remote AI Hub runtime.

## Evidence status

The upstream model gauntlet is a narrow integration test, not general coding productivity evidence. Hermes documentation establishes runtime capabilities, not productivity or security in this deployment. The local harness provides measurement mechanics, not benchmark results. Run the controlled pilot before making adoption claims.
