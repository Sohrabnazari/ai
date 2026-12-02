# External coding-agent and tool integration

Status: integration contract for the AI Development Platform. Provider runtime behavior must be verified against pinned versions and recorded capability fixtures.

## Integration objective

Connect existing projects and development tools without requiring users to replace their IDE, CLI, Git provider, CI system, or preferred coding agent.

The platform supports two execution entry paths:

1. **Internal dispatch:** the orchestrator starts an agent through a managed adapter.
2. **External registration:** a developer, IDE, CLI, remote agent, Git provider, or CI system registers an execution and submits permitted events.

Both paths use the same normalized task, execution, event, artifact, evidence, and audit contracts.

## Control modes

| Control mode | Initiation | Platform control | Expected behavior |
|---|---|---|---|
| Managed | Platform | Start, observe, cancel/resume when adapter supports it | Isolated platform-owned workspace and immutable run configuration |
| Observed | External tool/user | No process control | Ingest metadata/events; never claim cancel/resume capability |
| Attached | External tool/user or platform | Only capabilities explicitly negotiated | Attach to an existing session; supported controls are advertised per adapter |

The control mode is separate from operating mode and autonomy. Monitoring projects may only use observed or read-only attached sessions. Hybrid projects can combine all three.

## Integration types

- CLI process adapter: starts and monitors a locally or remotely available CLI.
- Local companion: authenticates a local repository and reports explicitly permitted session metadata.
- IDE extension: registers sessions and forwards user-approved events.
- Provider API adapter: connects to a remote agent API.
- Webhook adapter: receives provider, Git, issue-tracker, or CI events.
- Git adapter: synchronizes branches, commits, pull requests, checks, and review status.
- Custom adapter: implements the versioned capability and event contracts.

Do not assume that every coding tool exposes a stable public API or supports programmatic start, resume, cancel, streaming, or structured output. Unsupported features must be declared.

## Adapter contract

```typescript
type ControlMode = "managed" | "observed" | "attached";

interface IntegrationCapabilities {
  start: boolean;
  streamEvents: boolean;
  resume: boolean;
  cancel: boolean;
  structuredOutput: boolean;
  patchExport: boolean;
  usageReporting: boolean;
  permissionCallbacks: boolean;
  workspaceBinding: boolean;
}

interface ExecutionIntegration {
  readonly providerId: string;
  readonly adapterVersion: string;

  connect(config: ConnectionConfig): Promise<Connection>;
  disconnect(connectionId: string): Promise<void>;
  discoverCapabilities(connectionId: string): Promise<IntegrationCapabilities>;

  start?(input: ManagedExecutionInput): Promise<ExternalSession>;
  attach?(input: AttachSessionInput): Promise<ExternalSession>;
  ingest(event: ExternalExecutionEvent): Promise<IngestResult>;
  synchronize?(connectionId: string): Promise<SyncResult>;
  cancel?(externalSessionId: string): Promise<void>;
  resume?(externalSessionId: string): Promise<void>;
}
```

Methods are optional because observation-only integrations cannot safely implement process control. The registry validates advertised capabilities against implemented methods.

## Normalized execution record

Every internal or external session maps to a platform execution record with:

- Internal execution ID and optional external session ID.
- Project, task, workflow run, and parent execution references.
- Origin: platform, external, or local.
- Control mode: managed, observed, or attached.
- Provider, model, agent role, adapter version, and installation/connection.
- Operating mode and immutable autonomy policy snapshot.
- Repository remote, branch, base commit, and workspace reference when known.
- Started/ended timestamps, state, termination reason, and last event cursor.
- Artifact, evidence, usage, and audit references.

External session IDs are namespaced by integration connection to avoid collisions.

## Event envelope

```json
{
  "event_id": "evt_provider_123",
  "connection_id": "conn_123",
  "external_session_id": "session_456",
  "execution_id": "exec_internal_789",
  "event_type": "execution.progress",
  "occurred_at": "2026-11-29T12:00:00Z",
  "sequence": 42,
  "payload": {
    "status": "running",
    "message": "Running focused tests"
  }
}
```

Ingestion must be authenticated, idempotent, timestamp-aware, and replay-safe. Use a unique key on connection plus event ID, and retain provider sequence/cursor where available. Late or out-of-order events must not move a terminal execution backward. Event payloads are untrusted input and must be size-limited and redacted.

Recommended event types: session registered, queued, started, progress, tool requested, approval requested, artifact created, verification completed, review completed, failed, cancelled, and completed.

## Local companion CLI

A small companion CLI can connect local repositories and existing agent sessions. Proposed commands:

```bash
aidev project connect /path/to/repository
aidev integration status
aidev session attach --task TASK-123 --provider opencode
aidev session report
aidev session finish
```

The companion must:

1. Require explicit repository registration and user authentication.
2. Record repository identity, branch, and current commit when available.
3. Request only the filesystem and process access required for the selected integration.
4. Collect only user-authorized events and artifacts.
5. Never scan unrelated home directories or read secret files.
6. Avoid exposing provider credentials to the control plane.
7. Use short-lived scoped tokens and support revocation.
8. Clearly report when an external session cannot be controlled.

## Security requirements

- Authenticate webhooks with signatures, timestamp windows, and replay protection.
- Use scoped connection tokens and rotate/revoke them.
- Validate project membership and task binding on every event.
- Treat repository text, tool output, and agent events as untrusted content.
- Redact credentials and sensitive values before persistence.
- Enforce payload, log, artifact, and retention limits.
- Do not accept arbitrary shell commands through the integration API.
- Do not let an external event mark an Engineering OS task done without required verification, evidence, review, and approvals.
