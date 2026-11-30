# PR #124 — H0: add redacted evidence bundle validator and gate reporting

- **Pull request:** https://github.com/Sohrabnazari/ai/pull/124
- **Repository:** `Sohrabnazari/ai`
- **Status at archive time:** Closed as superseded.
- **Original branch:** `feat/h0-evidence-bundle-validator-2026-11-29`
- **Original base:** PR #86 worker isolation probe branch.

## Summary

PR #124 added an evidence-bundle validator and report command while reusing the existing H0 evidence schema. It did not launch provider CLIs, start worker containers, inspect credentials, or contact external services.

Its principal capabilities were:

- Accept explicit evidence JSON files or a directory of per-scenario records.
- Require provenance fields for records marked `passed`.
- Require worker evidence to identify the container runtime, immutable worker image digest, local artifact reference, and matching artifact hash.
- Aggregate H0-01 and H0-02 gates only when records share the same provider/runtime version and environment identity; worker evidence must also share the same pinned image digest.
- Detect duplicate scenarios, likely secrets and personal identifiers, unsafe artifact paths, symlinks, and hash mismatches.
- Produce redacted validation reports and support strict provider/worker gate flags.

## Gate semantics

The PR described the H0-01 provider minimum gate as read-only exploration, bounded file edit, denied action, structured output, cancellation, timeout, and credential isolation.

Its H0-02 worker gate included non-root identity, no Docker socket, no host home, workspace boundary, read-only base, resource limits, network egress, worktree lifecycle, artifact capture, and crash recovery.

A complete gate had to be evidenced against one exact provider/runtime version and environment. Worker records additionally had to share a pinned image digest. The PR explicitly warned that a passing report is not container-escape certification or production approval.

## Validation recorded by the PR

The PR reported 19 offline regression tests and CI validation against synthetic `not_run` fixtures. The latest workflow attempt [#1788](https://github.com/Sohrabnazari/ai/actions/runs/46281766191) ended in `startup_failure` before a job was created, so no test step ran in that attempt.

No provider CLI was invoked, no worker container was launched, no real account was inspected, and no server was modified. The PR therefore reported tooling implementation progress, not live H0 evidence.

## Closure reason and successor

PR #124 was closed as a duplicate after PR #86 advanced. The same six-file validator implementation was rebased onto the current PR #86 head in PR #132, described as six commits ahead with no base divergence.

- **Canonical successor:** https://github.com/Sohrabnazari/ai/pull/132
- **Protocol and schema:** https://github.com/Sohrabnazari/ai/pull/24
- **Worker smoke probe:** https://github.com/Sohrabnazari/ai/pull/86
- **H0-01 plan:** ../../../docs/h0-implementation-plans/h0-01-provider-cli-execution.md
- **H0-02 plan:** ../../../docs/h0-implementation-plans/h0-02-worker-isolation-and-workspaces.md

Review and use the successor rather than reviving PR #124 independently.

## Implementation lessons

1. Validate evidence; do not execute untrusted commands merely because they appear in an evidence record.
2. Bind all gate evidence to one exact runtime identity; do not combine passing records from different versions or images.
3. Treat artifact containment, symlink checks, hashes, redaction, and duplicate detection as first-class validation requirements.
4. Keep `not_run`, `blocked`, and `not_supported` distinct from `passed`.
5. Make reports explicit about the difference between tooling checks and live runtime verification.

## Historical status boundary

The PR's validator work is not evidence that H0-01 or H0-02 passed. Use the current canonical validator and require fresh, redacted, reviewable runtime evidence before changing any readiness state.
