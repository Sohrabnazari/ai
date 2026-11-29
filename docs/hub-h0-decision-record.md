# H0 infrastructure and deployment decision record

Status: template — all server-specific values are intentionally unfilled.

## Server inventory

| Field | Value | State | Evidence |
|---|---|---|---|
| Provider / account | | unknown | |
| Region / location | | unknown | |
| OS image / version | | unknown | |
| Kernel | | unknown | |
| CPU / architecture | | unknown | |
| RAM | | unknown | |
| Disk devices / filesystem | | unknown | |
| Available storage | | unknown | |
| Existing workloads/services | | unknown | |
| Container runtime/version | | unknown | |
| Firewall / public ports | | unknown | |
| SSH access path | | unknown | |
| Private network / VPN | | unknown | |
| Domain / DNS / TLS | | unknown | |
| Backup / restore | | unknown | |
| Monitoring / alerting | | unknown | |

Allowed state values: `verified`, `assumed`, `unknown`, `not_applicable`. An assumed value is not an implementation input until verified.

## Product and operating requirements

| Decision | Options to evaluate | Decision | Rationale / evidence |
|---|---|---|---|
| Initial user model | Single-user / multi-user | | |
| Exposure | VPN-only / public HTTPS + OIDC | | |
| Identity | Existing IdP / OIDC provider / defer | | |
| Secret store | Host secret manager / cloud secret manager / other | | |
| Worker trust model | Trusted private repos / untrusted code / multi-tenant | | |
| Worker isolation | Hardened containers / gVisor / Firecracker | | |
| Network egress | None / explicit allowlist / broader approved | | |
| Persistent storage | Local encrypted volume / object storage | | |
| Artifact retention | Defined retention and deletion policy | | |
| Expected concurrency | Number of simultaneous workers | | |
| Resource budget | CPU, RAM, disk per worker and host reserve | | |
| Recovery | RPO / RTO / checkpoint expectations | | |

## Provider account and execution constraints

| Provider | Account eligibility verified | Candidate execution mode | Billing owner | Geographic controls | Status / evidence |
|---|---|---|---|---|---|
| Claude Code | | API / headless CLI / interactive CLI | | | |
| Codex CLI | | API / headless CLI / interactive CLI | | | |
| Cursor Agent | | API / headless CLI / interactive CLI | | | |
| Gemini CLI | | API / headless CLI / interactive CLI | | | |
| Grok Build | | API / headless CLI / interactive CLI | | | |

Do not record credentials, tokens, account identifiers, or private billing details in this repository.

## Alternatives and decisions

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
- Scope of authorization:
