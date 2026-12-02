# Provider execution-mode matrix

Status: documentation-based preflight for H0. This is not a runtime smoke-test report. Re-run the commands and capability checks against the exact pinned CLI versions and credentials before enabling a provider in the hub.

## Summary

| Provider | Non-interactive entrypoint | Machine-readable output | Session continuity | Permission/sandbox controls | Initial adapter assessment |
|---|---|---|---|---|---|
| Claude Code | claude -p | JSON and stream-JSON | Continue/resume supported | Permission modes, allowed tools, prompt handling | Suitable CLI adapter candidate; validate Agent SDK vs subprocess boundary and permission callback behavior |
| Codex CLI | codex exec | JSONL event stream | Session/thread identifiers and resume flows | read-only/workspace-write/danger-full-access sandbox; on-request/never approval | Strong structured event contract; candidate for first adapter |
| Cursor Agent | agent -p | JSON output format | Resume by thread ID; list sessions | Headless mode rejects actions requiring approval unless force is used; sandbox controls | Suitable CLI candidate; approval handoff semantics need a live test |
| Gemini CLI | gemini -p | JSON and streaming JSON | Session support; verify exact resume contract | approval-mode default/auto_edit/yolo/plan; sandbox available but disabled by default | Suitable CLI candidate; sandbox must be explicitly enabled |
| Grok Build | grok -p | JSON, streaming-json, streaming-messages-json | Explicit session ID and resume/continue | tool allow/deny lists, permission mode, sandbox profiles | Strong headless surface; candidate for adapter spike |

## Per-provider notes

### Claude Code

- Headless invocation: claude -p.
- Supports text, JSON, and stream-JSON output; supports structured output through JSON Schema.
- Permission modes and tool allowlists are available. Unattended permission prompts can be denied explicitly; an Agent SDK host or permission tool can participate in approval handling.
- Use the Agent SDK when the hub needs first-class callbacks and structured message events. A plain subprocess adapter is simpler but must parse and persist the stream.
- Official references: https://code.claude.com/docs/en/headless.md and https://code.claude.com/docs/en/cli-reference.

### Codex CLI

- Non-interactive invocation: codex exec.
- JSONL exposes lifecycle, item, tool execution, and agent-message events.
- Sandbox modes include read-only and workspace-write; approval policy can be on-request or never. Full-access mode is a high-risk exception and must not be the default.
- Project configuration and project MCP servers are only loaded for trusted projects; trust handling is part of workspace provisioning.
- Official references: https://developers.openai.com/codex/cli and https://developers.openai.com/codex/noninteractive.

### Cursor Agent

- Non-interactive invocation: agent -p / --print.
- Supports JSON or text output and worktree/session operations.
- Headless mode edits workspace files and runs allowed commands without prompting; actions that would require approval are rejected unless force is passed. Do not use force as a substitute for hub approval.
- CLI authentication supports interactive login or CURSOR_API_KEY.
- Official references: https://cursor.com/docs/cli/overview and https://cursor.com/docs/cli/using.

### Gemini CLI

- Non-interactive invocation: gemini -p / --prompt.
- Supports JSON and streaming JSON output with session metadata, tool events, and usage statistics.
- Approval modes include default, auto_edit, yolo, and plan. Sandboxing is disabled by default and must be explicitly enabled in worker execution.
- Headless authentication supports API key or Vertex AI paths; user Google login is a distinct credential flow.
- Official references: https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/headless.md and https://github.com/google-gemini/gemini-cli/blob/main/docs/reference/configuration.md.

### Grok Build

- Non-interactive invocation: grok -p.
- Supports JSON and streaming JSON output, explicit session IDs, resume/continue, and structured usage/cost data.
- Headless-only tool allowlists/denylists and sandbox profiles are useful for worker policy enforcement. Never enable --yolo by default.
- Device-code login supports remote machines; CI/script authentication can use an API key. Confirm credential terms and lifecycle before production.
- Official references: https://docs.x.ai/build/overview, https://docs.x.ai/build/cli/headless-scripting, and https://docs.x.ai/build/cli/reference.

## Important architecture consequence

A common adapter interface is feasible, but a common execution mechanism is not guaranteed. The hub should normalize task input, lifecycle events, artifacts, usage, and cancellation while preserving provider-specific capabilities and limitations.

Do not assume that the model gateway can transparently proxy a provider CLI's subscription/OAuth session. Keep API-backed model routing and provider-native CLI execution as separate credential and transport modes.

## H0 runtime validation checklist

For every provider/version, use a disposable repository and record:

1. Exact CLI version, OS, install source, and authentication mode.
2. A read-only exploration run with structured output.
3. A bounded workspace-write run that changes one fixture file.
4. A denied command/action proving that policy restrictions are effective.
5. Cancellation, timeout, non-zero exit, malformed output, and interrupted-run behavior.
6. Session ID capture and resume behavior.
7. Usage/cost fields and whether subagent usage is included.
8. Credential location and proof that credentials do not enter task logs, environment dumps, artifacts, or project files.
9. Network behavior and whether provider tools can bypass the worker's egress policy.
10. Evidence links and the exact command/flags used.

A provider is not production-ready merely because it has a headless flag. The adapter must prove policy enforcement, structured event handling, bounded execution, cancellation, credential isolation, and recoverability.
