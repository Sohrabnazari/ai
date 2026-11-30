# PR #65 — test(workspace): add Workspace Manager conformance suite

- **Pull request:** https://github.com/Sohrabnazari/ai/pull/65
- **Repository:** `Sohrabnazari/ai`
- **Status at archive time:** Closed; historical conformance artifact.
- **Original intent:** Add a reusable evidence schema, fixture, validator, regression tests, and operator guide for a separate Workspace Manager runtime.

## Summary

PR #65 defined seven workspace lifecycle scenarios:

1. Create an isolated worktree under the configured root at the requested base SHA.
2. Give concurrent tasks distinct workspace paths and branches.
3. Preserve dirty workspaces.
4. Preserve workspaces after failure or cancellation.
5. Detect writes outside the task's owner-file scope.
6. Require artifact-gated cleanup.
7. Keep push and pull-request creation outside Workspace Manager ownership.

The PR added a versioned evidence schema, a synthetic fixture with all scenarios marked `not_run`, a standard-library validator, regression tests, documentation, and CI integration.

## Validation recorded by the PR

The PR body reports a passing GitHub Actions run [#497](https://github.com/Sohrabnazari/ai/actions/runs/46273331205), including the existing platform checks, the Workspace Manager validator, and six unit tests.

That result validates the checked-in conformance tooling and synthetic fixture. It does **not** demonstrate that a live Workspace Manager runtime was exercised. The PR explicitly stated that all seven runtime scenarios were specified but unexecuted, and that the separate AI Coding Hub/runtime repository owns the actual worktree manager.

## Architecture and ownership

- Reusable schemas, fixtures, validators, and templates belong in this distribution repository.
- The Workspace Manager runtime belongs in the separate AI Coding Hub/runtime implementation.
- Engineering OS remains the task/evidence authority.
- Workspace Manager must not silently push, create PRs, merge, release, or deploy.
- A runtime implementation must preserve dirty/failed/cancelled workspaces and only clean up after explicit artifact and ownership checks.

## Relationship to H0-02

This PR is adjacent to H0-02 because both address persistent Git workspaces and lifecycle safety. It is not a substitute for the H0-02 worker isolation proof. In particular, the seven scenarios do not establish container escape resistance, host-level egress enforcement, resource exhaustion resistance, or complete worker crash recovery.

Use the more complete H0-02 plan as the adoption checklist, and reuse PR #65's conformance concepts only after checking current canonical workspace contracts.

## Successor and references

- **Orchestrator foundation:** https://github.com/Sohrabnazari/ai/pull/53
- **H0-02 plan:** ../../../docs/h0-implementation-plans/h0-02-worker-isolation-and-workspaces.md
- **Archive index:** ../README.md

## Historical status boundary

This archive preserves the PR's design and validation claims. It does not assert that the runtime was implemented, that the seven scenarios passed against a real worker, or that H0-02 is accepted.
