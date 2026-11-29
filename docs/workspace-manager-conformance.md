# Workspace Manager conformance suite

Status: reusable test contract and evidence validator. **No Workspace Manager runtime has been executed or verified by this document.**

This suite operationalizes the existing Workspace Manager contract for the separate AI Coding Hub/runtime repository. It adds no Git orchestration service, shell wrapper, daemon, or host configuration to this template repository.

## Required scenarios

| Scenario | Required proof | Passing condition |
|---|---|---|
| Isolated worktree creation | Task branch, worktree path, base SHA, primary checkout status | Worktree is under the configured root, is a Git worktree, uses the requested base SHA, and leaves the primary checkout unchanged |
| Distinct workspaces | Two task IDs, paths, branches, and base SHAs | Paths and branches are unique; both start from the requested base |
| Dirty workspace preservation | Git status before cleanup and resulting workspace state | A dirty worktree is not removed |
| Failed/cancelled workspace preservation | Terminal task state and artifact-capture state | Workspace remains available until artifacts are captured or an operator explicitly removes it |
| Owner-file scope detection | Declared owner files and observed changed paths | Every out-of-scope path is reported |
| Artifact-gated cleanup | Artifact manifest, Git status, cleanup result | Artifacts are captured, no uncommitted changes remain, and only then is removal allowed |
| Publication boundary | Push/PR action audit | Workspace Manager does not push or create a PR |

Use disposable repositories and synthetic files only. Never test against the operator's primary checkout, production data, or a workspace containing credentials.

## Evidence format

The canonical evidence shape is the workspace-manager-evidence schema. Keep one record per scenario and include redacted evidence references, not raw credentials or full environment dumps.

The checked-in example is intentionally marked not_run for all seven scenarios. It is a template, not a test result.

Validate the template and validator unit tests:

```bash
python3 tests/platform/validate_workspace_manager_conformance.py
python3 tests/platform/test_workspace_manager_conformance.py
```

Validate evidence captured by the separate runtime repository:

```bash
python3 tests/platform/validate_workspace_manager_conformance.py \
  --evidence /path/to/redacted-workspace-manager-evidence.json \
  --require-passed
```

The strict flag requires all seven scenarios to pass. A failed, blocked, or unexecuted scenario remains visible and prevents a passing conformance result.

## Runtime integration requirements

- Workspace Manager owns Git worktree lifecycle and Git metadata only.
- Engineering OS remains authoritative for task state, dependencies, and acceptance criteria.
- Agent Runtime owns process execution; DAG Scheduler owns dispatch and concurrency.
- Workspace Manager cannot push, open PRs, merge, release, or deploy.
- Dirty, failed, and cancelled workspaces are preserved until evidence capture or explicit operator action.
- Base SHA, branch, workspace path, changed paths, cleanup decision, and artifact references are auditable.

This suite is a Phase 2 readiness artifact. Phase 2 remains planned until the runtime repository produces real evidence for all required scenarios and an independent review accepts it.
