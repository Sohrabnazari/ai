# H0 infrastructure and deployment decision record

Status: product constraints confirmed; deployment proposal not approved. Server-specific values remain unknown until the target host is inspected.

## Owner-confirmed product constraints

The owner has confirmed the following project-level choices. They do not approve a specific host, ingress, identity provider, secret store, worker isolation level, or production deployment.

| Area | Confirmed choice | Implementation boundary |
|---|---|---|
| Deployment model | Self-hosted | Runtime runs on owner-controlled infrastructure |
| Autonomy | Semi-autonomous | Human approval remains required for consequential actions |
| Integration | Unified orchestration with separate boundaries | One orchestration model; project data, credentials, permissions, workspaces, and execution remain isolated |

The machine-readable profile records these under `owner_constraints`; `approval.owner_approved` and `approval.h1_authorized` deliberately remain `false`.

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

## Proposed operating baseline (owner approval required)

The recommendations below are not verified facts or authorization to deploy. They are captured in [ADR-H0-004](adr/ADR-H0-004-initial-deployment-identity-secrets.md) and the machine-readable [deployment profile](../registry/hub-deployment-profile.json).

| Decision | Proposed recommendation | State | Owner input |
|---|---|---|---|
| User model | Single-user initial release | proposed | Confirm whether additional users are required |
| Exposure | VPN-only; no public ingress | proposed | Confirm VPN availability |
| Identity | Existing OIDC IdP; no provider selected | owner input required | Name the IdP or defer deployment |
| Secret store | Root-owned host secret files on encrypted storage, mounted only to required services | proposed | Approve host secret handling or select a manager |
| Workload trust | Trusted private repositories only | proposed | Confirm accepted repository trust level |
| Isolation | Hardened non-root containers for trusted code; no hostile multi-tenant claim | proposed | Review H0-02 evidence |
| Egress | Deny by default with host-enforced allowlist | proposed | Approve Git/package/provider endpoints |
| Workspace | Per-project encrypted local volumes | owner input required | Confirm host encryption and capacity |
| Artifacts | Separate encrypted local artifact storage | owner input required | Confirm backup and access model |
| Retention/deletion | Explicit per data class; no default period | owner input required | Set retention and deletion policy |
| Concurrency | One active worker until capacity is measured | owner input required | Confirm after inventory/benchmark |
| Resource envelope | Set after server inventory and workload benchmark | owner input required | Supply host capacity |
| Recovery | Encrypted off-host backup; RPO/RTO pending | owner input required | Set and test RPO/RTO |

## Owner decision worksheet (complete after review)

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
- Status: superseded by proposed ADR-H0-004
- Context: Initial deployment topology, trust boundary, and exposure are consolidated in ADR-H0-004.
- Decision: No approved deployment boundary yet.
- Revisit trigger: Owner review and target-host inventory.

### ADR-H0-002 — First provider execution mode
- Status: proposed
- Context:
- Options:
- Decision:
- Consequences:
- Evidence:
- Revisit trigger:

### ADR-H0-003 — Worker isolation level
- Status: proposed; owner approval and H0-02 evidence required
- Context: Plain Docker isolation is not a hostile multi-tenant boundary.
- Decision: Hardened non-root containers for trusted repositories only; block multi-tenant/untrusted workloads pending gVisor or Firecracker evaluation.
- Consequences: First release is deliberately single-user and trusted-repository only.
- Evidence: No worker isolation experiment has passed.
- Revisit trigger: H0-02 adversarial evidence and owner review.

### ADR-H0-004 — Initial deployment, identity, and secrets boundary
- Status: proposed; owner approval required
- Decision: See [the complete ADR](adr/ADR-H0-004-initial-deployment-identity-secrets.md) and [machine-readable profile](../registry/hub-deployment-profile.json).
- Evidence: Architecture-based proposal only; no target host, identity provider, provider account, or secret manager was inspected.
- Revisit trigger: Owner supplies server inventory and confirms identity, secret, retention, recovery, and workload trust choices.

## Approval

- Prepared by:
- Reviewed by:
- Approved at:
- H1 implementation authorized: **no** (must remain no until H0 evidence and owner approval)
- Authorized scope:
