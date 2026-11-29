# H0 technical spike protocol

Status: execution protocol. The provider matrix is a documentation-based preflight, not a runtime smoke-test report. No provider or worker is approved for production by this document.

## Provider runs
| Provider | Headless entrypoint |
|---|---|
| Claude Code | `claude -p` |
| Codex | `codex exec` |
| Cursor Agent | `agent -p` |
| Gemini CLI | `gemini -p` |
| Grok Build | `grok -p` |

Run each installed provider against the same disposable fixture repository and exact pinned CLI version. Record version, OS/architecture, install source, auth mode, command, exit code, output/event sample, usage, and session ID. Never include credentials or environment dumps in evidence.

## Required scenarios
1. Read-only exploration with structured output.
2. One-file bounded edit in a disposable worktree.
3. Denied write/command; prove it did not execute.
4. Malformed output and non-zero exit handling.
5. Cancellation and timeout.
6. Session ID persistence and resume.
7. Usage/cost capture, including subagent accounting where available.
8. Credential isolation from workspace, logs, artifacts, and child-process output.
9. Network egress behavior and worker policy enforcement.
10. Crash/interruption behavior and recoverability.

Use [h0-spike-evidence.schema.json](../schemas/h0-spike-evidence.schema.json) and the [example record](../tests/platform/fixtures/h0-spike-evidence.example.json). The example has `not_run` status and is not test evidence.

## Worker isolation spike
Use a disposable Git repository and an unprivileged container. Test no host Docker socket/home/database mounts; bounded workspace and resources; default-deny egress; malicious lifecycle scripts; symlink/path traversal; process/disk exhaustion; secret-exfiltration attempts; cancellation; lease expiry; crash recovery; and artifact checksums.

Do not use privileged containers or provider full-access modes as shortcuts. Provider-native sandbox controls supplement, but do not replace, the worker boundary.

## Decision record
For each provider and worker runtime, record tested version, scenario results, security gaps, unsupported events, credential mode, cost/latency, and decision (candidate, conditional, rejected). Select an adapter only from passing evidence. If none passes, stop and resolve the gap rather than weakening policy.