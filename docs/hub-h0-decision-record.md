# H0 infrastructure and deployment decision record

Status: proposal prepared; not approved. Server-specific values remain unknown until the target host is inspected.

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

## Proposed operating baseline (owner approval required)\n\nThe recommendations below are not verified facts or authorization to deploy. They are captured in [ADR-H0-004](adr/ADR-H0-004-initial-deployment-identity-secrets.md) and the machine-readable [deployment profile](../registry/hub-deployment-profile.json).\n\n| Decision | Proposed recommendation | State | Owner input |\n|---|---|---|---|\n| User model | Single-user initial release | proposed | Confirm whether additional users are required |\n| Exposure | VPN-only; no public ingress | proposed | Confirm VPN availability |\n| Identity | Existing OIDC IdP; no provider selected | owner input required | Name the IdP or defer deployment |\n| Secret store | Root-owned host secret files on encrypted storage, mounted only to required services | proposed | Approve host secret handling or select a manager |\n| Workload trust | Trusted private repositories only | proposed | Confirm accepted repository trust level |\n| Isolation | Hardened non-root containers for trusted code; no hostile multi-tenant claim | proposed | Review H0-02 evidence |\n| Egress | Deny by default with host-enforced allowlist | proposed | Approve Git/package/provider endpoints |\n| Workspace | Per-project encrypted local volumes | owner input required | Confirm host encryption and capacity |\n| Artifacts | Separate encrypted local artifact storage | owner input required | Confirm backup and access model |\n| Retention/deletion | Explicit per data class; no default period | owner input required | Set retention and deletion policy |\n| Concurrency | One active worker until capacity is measured | owner input required | Confirm after inventory/benchmark |\n| Resource envelope | Set after server inventory and workload benchmark | owner input required | Supply host capacity |\n| Recovery | Encrypted off-host backup; RPO/RTO pending | owner input required | Set and test RPO/RTO |\n\n## Operating requirements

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

### ADR-H0-004 — Initial deployment, identity, and secrets boundary\n- Status: proposed; owner approval required\n- Decision: See [the complete ADR](adr/ADR-H0-004-initial-deployment-identity-secrets.md) and [machine-readable profile](../registry/hub-deployment-profile.json).\n- Evidence: Architecture-based proposal only; no target host, identity provider, provider account, or secret manager was inspected.\n- Revisit trigger: Owner supplies server inventory and confirms identity, secret, retention, recovery, and workload trust choices.\n\n## Approval

- Prepared by:
- Reviewed by:
- Approved at:
- H1 implementation authorized: **no** (must remain no until H0 evidence and owner approval)
- Authorized scope:
