# H0 technical spike protocol

The provider execution matrix is documentation-based preflight, not a runtime smoke-test report. No provider or worker is production-approved.

| Provider | Headless entrypoint |
|---|---|
| Claude Code | `claude -p` |
| Codex | `codex exec` |
| Cursor Agent | `agent -p` |
| Gemini CLI | `gemini -p` |
| Grok Build | `grok -p` |

Run each installed provider against the same disposable Git fixture and exact pinned CLI version. Record version, OS/architecture, install source, auth mode, command, exit code, output/event sample, usage, and session ID. Never include credentials or environment dumps.

Required scenarios: read-only structured exploration; one-file bounded edit; denied write/command; malformed output and non-zero exit; cancellation/timeout; session resume; usage/cost capture; credential isolation; network egress; crash/interruption recovery.

Use [evidence schema](../schemas/h0-spike-evidence.schema.json) and [example record](../tests/platform/fixtures/h0-spike-evidence.example.json). The example is `not_run`, not test evidence.

Worker tests must cover no host Docker socket/home/database mounts, unprivileged execution, bounded CPU/memory/process/disk/time, default-deny egress, malicious scripts, symlink traversal, secret exfiltration attempts, cancellation, lease expiry, crash recovery, and artifact checksums. Do not use privileged containers or provider full-access modes as shortcuts.

Choose an adapter only from passing evidence. If no candidate passes, stop and resolve the gap rather than weakening policy.