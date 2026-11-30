# PR #18 — H0: add provider and worker spike evidence contracts

- **Pull request:** https://github.com/Sohrabnazari/ai/pull/18
- **Repository:** `Sohrabnazari/ai`
- **Status at archive time:** Closed; superseded without merge.
- **Original intent:** Introduce a shared evidence contract for provider CLI and worker spikes.

## Summary

PR #18 attempted to define provider/worker spike evidence in an early H0 iteration. The repository's later audit identified that its evidence schema duplicated work already being consolidated on the updated H0 protocol branch, and that the PR had diverged from its intended base.

## Closure reason and successor

The PR's closure note states that it was superseded and closed without merging because it introduced a duplicate H0 evidence schema and diverged from the updated PR #13 base. The canonical schema and protocol were maintained in PR #13, while the expanded runbook, decision record, worker fixture, and validation were carried into PR #24.

- **Canonical protocol successor:** https://github.com/Sohrabnazari/ai/pull/24
- **Earlier protocol reference:** https://github.com/Sohrabnazari/ai/pull/13

Do not revive or merge the old PR #18 branch as an independent protocol implementation.

## Implementation lessons

1. Maintain one versioned evidence schema shared by provider and worker scenarios where the semantics are genuinely common.
2. Keep provider-specific and worker-specific requirements as conditional schema/validator rules rather than competing top-level formats.
3. Rebase follow-up work on the current canonical protocol before adding scenarios or validators.
4. Record evidence provenance and environment identity; never infer a live pass from a synthetic fixture.
5. Audit existing branches and PRs before creating a parallel contract.

## Relevance to the reusable H0 plans

- [H0-01 provider CLI execution](../../../docs/h0-implementation-plans/h0-01-provider-cli-execution.md)
- [H0-02 worker isolation and Git workspaces](../../../docs/h0-implementation-plans/h0-02-worker-isolation-and-workspaces.md)
- [H0 archive index](../README.md)

## Historical status boundary

The PR's closure does not mean provider execution or worker isolation was verified. It records a superseded contract attempt only. Current readiness must be determined from the live evidence gate and current canonical artifacts.
