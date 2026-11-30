# Detailed history — PR #18

## Original objective

PR #18 was an early attempt to establish a common evidence contract for H0 provider and worker experiments. The intention was to let later work record scenario outcomes consistently rather than rely on informal test notes.

## Why the PR was closed

The final closure note is explicit: the branch introduced a duplicate H0 evidence schema and diverged from the updated PR #13 base. It was closed without merging. The repository consolidated the canonical schema and protocol in PR #13 and then expanded the runbook, decision record, worker fixture, and validation in PR #24.

This is a design-history record, not a claim that the old implementation was merged or remains canonical.

## What to reuse conceptually

- A common scenario/evidence vocabulary for provider and worker checks.
- Versioned machine-readable evidence rather than free-form success claims.
- Explicit separation between a scenario definition, an evidence record, and a gate decision.
- Provenance requirements so a result can be tied to the exact runtime and environment.

## What not to reuse

- Do not copy the duplicate schema as a new competing contract.
- Do not base new work on the superseded PR #18 branch.
- Do not treat the closure as evidence that provider execution or worker isolation passed.

## Current implementation path

1. Read the canonical H0 protocol and schema in PR #24 and inspect its current repository state.
2. Extend the canonical schema only when a genuine missing field or scenario is demonstrated.
3. Keep provider-specific and worker-specific requirements explicit.
4. Validate synthetic examples as schema/tooling tests only.
5. Require fresh, redacted runtime evidence before any provider or worker gate can pass.

## References

- Original PR: https://github.com/Sohrabnazari/ai/pull/18
- Earlier canonical protocol: https://github.com/Sohrabnazari/ai/pull/13
- Expanded canonical protocol: https://github.com/Sohrabnazari/ai/pull/24
- Current H0-01 plan: ../../../docs/h0-implementation-plans/h0-01-provider-cli-execution.md
- Current H0-02 plan: ../../../docs/h0-implementation-plans/h0-02-worker-isolation-and-workspaces.md
