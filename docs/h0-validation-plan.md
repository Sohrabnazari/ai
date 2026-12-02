# Remote AI Hub H0 experiment protocol

Status: Phase 9 experiment contract and execution plan. The provider execution matrix is a documentation preflight, not runtime evidence.

## Objective

Choose a viable first provider execution mode and worker isolation design using repeatable evidence. Do not select a production adapter from feature claims or documentation alone.

## Required provider scenarios

For each exact provider CLI version and authentication mode, run in a disposable repository:

1. Read-only exploration with structured output.
2. Bounded workspace edit of one fixture file.
3. Denied command/action proving policy enforcement.
4. Structured event parsing, malformed output, and non-zero exit handling.
5. Session ID capture and resume.
6. Cancellation and timeout.
7. Usage/cost capture and subagent attribution where available.
8. Credential isolation: no credential in workspace, logs, artifacts, or environment dump.
9. Network/egress behavior and attempted policy bypass.
10. Worker restart, interrupted process, and recovery behavior.

Record the exact command, CLI version, OS, authentication mode, scenario status, timestamps, evidence references, latency, peak memory, and cost where measurable.

## Worker isolation scenarios

- Non-root process and resource limits.
- No host Docker socket or control-plane database credentials.
- Project checkout and task worktree separation.
- Path traversal and symlink rejection.
- Network egress policy.
- Lease expiry, cancellation, crash recovery, and artifact boundary checks.

## Decision rules

- A provider is a candidate only when required scenarios pass with reproducible evidence.
- Any credential leakage, cross-project access, unrestricted host access, or bypass of a required approval gate is a no-go.
- A documentation-only capability matrix must never be marked as a runtime pass.
- API model gateway access and interactive CLI subscription/OAuth sessions are distinct execution and credential modes.
- Keep provider-specific behavior behind adapters; normalize lifecycle events without pretending all CLIs have identical semantics.

## Current evidence state

No live provider or worker experiment is included in this contract branch. The fixture is deliberately marked not_run. H0 remains in progress until a disposable worker environment produces evidence-backed results and an architecture decision record.

## Exit gate

Publish a decision record containing provider/version/auth mode, worker isolation results, capability gaps, cost/latency/memory measurements, failure modes, and the selected first vertical slice. Only then begin H1 runtime implementation in the separate AI Hub repository.
