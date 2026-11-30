# Detailed history — PR #65

## Original objective

PR #65 defined a reusable conformance package for the Workspace Manager component in the AI-assisted development orchestrator. Its stated ownership boundary was deliberate: the template repository would hold contracts, schemas, fixtures, validators, and documentation; the actual Git worktree manager would run in the separate AI Coding Hub/runtime repository.

## Deliverables described by the PR

- `schemas/workspace-manager-evidence.schema.json`: versioned evidence contract for seven scenarios.
- `tests/platform/fixtures/workspace-manager-conformance.example.json`: synthetic records with all scenarios marked `not_run`.
- `tests/platform/validate_workspace_manager_conformance.py`: standard-library evidence validator with a strict all-passed mode.
- `tests/platform/test_workspace_manager_conformance.py`: regression coverage for missing/duplicate scenarios, missing evidence, false pass claims, and dirty-workspace deletion.
- `docs/workspace-manager-conformance.md`: operator guide and scenario requirements.
- README, orchestrator plan, changelog, and CI integration.

## Scenario contract

1. Create a worktree beneath the configured workspace root at the requested base SHA.
2. Ensure two tasks receive distinct paths and branches.
3. Preserve dirty workspaces.
4. Preserve workspaces after failure or cancellation.
5. Detect writes outside the task's owner-file scope.
6. Gate cleanup on captured artifacts and explicit lifecycle conditions.
7. Prevent the Workspace Manager from pushing or creating pull requests.

## Validation and limits

The PR body reports GitHub Actions run #497 as passed, including six unit tests and the conformance validator. The fixture intentionally remained `not_run`. Therefore, this result supports the validator and test harness, not the behavior of a live Workspace Manager.

The PR also explicitly stated that no runtime tests, remote server inspection, host configuration changes, or provider/worker experiments were performed. It did not introduce a worker process, scheduler, database, queue, or installer.

## Relationship to H0-02

The work is relevant to the persistent Git workspace portion of H0-02, but it is not a substitute for worker isolation evidence. A task worktree lifecycle suite does not establish container escape resistance, host-level network/egress enforcement, resource-exhaustion containment, or worker crash recovery.

When adopting this in a new project, reconcile the seven scenario ideas with the current H0-02 plan and the canonical H0 evidence protocol. Avoid creating a second workspace state machine or duplicate evidence schema.

## Current implementation path

1. Locate the actual Workspace Manager runtime repository.
2. Map the runtime's workspace lifecycle to the seven scenarios.
3. Add missing adversarial cases from the H0-02 plan.
4. Run tests on a disposable host with a pinned runtime/image identity.
5. Preserve dirty, failed, and cancelled workspaces; require explicit artifact checks before cleanup.
6. Keep push/PR/merge/deploy permissions outside the workspace manager.
7. Archive redacted evidence and obtain independent review before marking the capability verified.

## References

- Original PR: https://github.com/Sohrabnazari/ai/pull/65
- Orchestrator foundation: https://github.com/Sohrabnazari/ai/pull/53
- Current H0-02 plan: ../../../docs/h0-implementation-plans/h0-02-worker-isolation-and-workspaces.md
- H0 archive index: ../README.md
