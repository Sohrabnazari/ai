# Detailed history — PR #124

## Original objective

PR #124 implemented an offline evidence-bundle validator for the H0 provider and worker gates. It reused the H0 schema rather than introducing a second one. The tool validated operator-supplied records and artifacts; it did not run providers, launch workers, inspect credentials, or contact external services.

## Main behavior

- Accept explicit JSON evidence files or a directory containing per-scenario records.
- Require exit status, evidence reference, observed version, OS, and architecture for a record marked `passed`.
- Require worker evidence to include container runtime version, immutable `name@sha256:<digest>` image identity, local artifact reference, and matching artifact hash.
- Aggregate provider and worker gates only when the evidence belongs to the same exact provider/runtime version and environment; worker evidence must also use the same image digest.
- Reject duplicate scenario records for the same runtime identity.
- Scan records and referenced artifacts for common secret patterns, personal identifiers, and private home paths.
- Enforce artifact path containment, symlink safety, and SHA-256 integrity.
- Provide validation and redacted report commands, plus strict provider/worker gate flags.

## Gate definitions

The PR described the H0-01 minimum provider gate as read-only exploration, bounded file edit, denied action, structured output, cancellation, timeout, and credential isolation.

The H0-02 worker gate included non-root identity, no Docker socket, no host home, workspace boundary, read-only base, resource limits, network egress, worktree lifecycle, artifact capture, and crash recovery.

It explicitly warned that a passing report is not container-escape certification or production approval.

## Validation recorded

The PR reported 19 offline regression tests and CI integration against synthetic `not_run` examples. Its latest recorded workflow attempt (#1788) ended in `startup_failure` before a job was created, so no test step ran in that attempt.

No provider CLI was invoked, no worker container was launched, no real account was inspected, and no server was modified. The validator's implementation progress must not be confused with live H0 evidence.

## Why it was closed

PR #124 was closed as superseded after PR #86 advanced. The same six-file validator implementation was rebased onto the current PR #86 head in PR #132, which the closure note described as six commits ahead with no base divergence.

Use PR #132 as the canonical continuation. Do not revive PR #124 independently.

## Current implementation path

1. Inspect the current H0 schema and validator successor PR #132.
2. Preserve one-record-per-scenario evidence and strict provenance.
3. Bind all gate records to one runtime identity and worker image digest.
4. Keep `not_run`, `blocked`, and `not_supported` distinct from `passed`.
5. Retain redaction, path containment, symlink, duplicate, and hash checks.
6. Run synthetic unit/CI tests for validator correctness.
7. Separately collect fresh, redacted live provider/worker evidence on a disposable environment.
8. Require independent review before changing H0 readiness state.

## References

- Original PR: https://github.com/Sohrabnazari/ai/pull/124
- Canonical successor: https://github.com/Sohrabnazari/ai/pull/132
- H0 protocol: https://github.com/Sohrabnazari/ai/pull/24
- Worker smoke probe: https://github.com/Sohrabnazari/ai/pull/86
- H0-01 plan: ../../../docs/h0-implementation-plans/h0-01-provider-cli-execution.md
- H0-02 plan: ../../../docs/h0-implementation-plans/h0-02-worker-isolation-and-workspaces.md
