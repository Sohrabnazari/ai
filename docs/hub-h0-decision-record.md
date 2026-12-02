# H0 infrastructure and deployment decision record

Status: template. Server-specific values are intentionally blank until inspected.

## Server inventory

| Field | Observed value | State | Evidence |
|---|---|---|---|
| Provider / region | | unknown | |
| OS image / version | | unknown | |
| Kernel | | unknown | |
| CPU / architecture | | unknown | |
| RAM | | unknown | |
| Disk devices / filesystem | | unknown | |
| Free storage / utilization | | unknown | |
| Existing services/workloads | | unknown | |
| Container runtime/version | | unknown | |
| Firewall / exposed ports | | unknown | |
| SSH access path | | unknown | |
| VPN / private network | | unknown | |
| Domain / DNS / TLS | | unknown | |
| Backup / restore | | unknown | |
| Monitoring / alerting | | unknown | |

Allowed states: `verified`, `assumed`, `unknown`, `not_applicable`. Assumptions must be verified before they become deployment inputs.

## Operating requirements

| Decision | Options to evaluate | Decision | Evidence / rationale |
|---|---|---|---|
| User model | Single-user / multi-user | | |
| Exposure | VPN-only / public HTTPS + OIDC | | |
| Identity | Existing IdP / OIDC provider / defer | | |
| Secret store | Host/cloud secret manager / other | | |
| Workload trust | Trusted private repos / untrusted code / multi-tenant | | |
| Isolation | Hardened containers / gVisor / Firecracker | | |
| Egress | None / explicit allowlist / other approved policy | | |
| Workspace storage | Encrypted local volume / other | | |
| Artifact storage | Local adapter / S3-compatible | | |
| Retention/deletion | Explicit per data class | | |
| Concurrency | Simultaneous workers | | |
| Resource envelope | CPU/RAM/disk per worker and host reserve | | |
| Recovery | RPO / RTO / checkpoint policy | | |

## Provider account and execution constraints

| Provider | Eligibility verified | Execution mode | Billing owner type | Supported geographic controls | Evidence |
|---|---|---|---|---|---|
| Claude Code | | API / headless CLI / interactive CLI | | | |
| Codex CLI | | API / headless CLI / interactive CLI | | | |
| Cursor Agent | | API / headless CLI / interactive CLI | | | |
| Gemini CLI | | API / headless CLI / interactive CLI | | | |
| Grok Build | | API / headless CLI / interactive CLI | | | |

Do not store API keys, OAuth tokens, account IDs, private billing details, or credentials in this record.

## Architecture decision records

### ADR-H0-001 — Initial deployment boundary
- Status: proposed
- Context:
- Options:
- Decision:
- Consequences:
- Evidence:
- Revisit trigger:

### ADR-H0-002 — First provider execution mode
- Status: proposed
- Context:
- Options:
- Decision:
- Consequences:
- Evidence:
- Revisit trigger:

### ADR-H0-003 — Worker isolation level
- Status: proposed
- Context:
- Options:
- Decision:
- Consequences:
- Evidence:
- Revisit trigger:

## Approval

- Prepared by:
- Reviewed by:
- Approved at:
- H1 implementation authorized: no / yes
- Authorized scope:
