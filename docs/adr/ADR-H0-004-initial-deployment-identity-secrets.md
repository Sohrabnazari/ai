# ADR-H0-004: Initial deployment, identity, and secrets boundary

- **Status:** Proposed; owner approval required
- **Date:** 2026-11-29
- **Scope:** First Remote AI Hub deployment only
- **Depends on:** H0-03 host inventory, H0-01 provider evidence, H0-02 worker isolation evidence

## Context

The repository defines the Remote AI Hub as a separate runtime product. Its control plane owns users, projects, tasks, approvals, run metadata and audit records; workers execute code in a separate trust boundary. The existing H0 decision record is still a blank template, and no target server inventory, identity provider, backup configuration, or provider eligibility evidence has been supplied.

The owner has already confirmed three product-level constraints: **self-hosted deployment**, **semi-autonomous operation**, and **unified orchestration with separate project/data/permission boundaries**. These are constraints on the solution, not approval of this deployment proposal. The detailed topology, user model, ingress, identity, secrets, isolation, retention, and recovery recommendations below remain proposals. Host facts remain unknown. This ADR does not authorize H1 or any server mutation.

## Owner-confirmed product constraints

| Constraint | Confirmed value | Meaning |
|---|---|---|
| Deployment model | Self-hosted | Runtime is operated on infrastructure controlled by the owner |
| Autonomy | Semi-autonomous | Agents can perform scoped work, but consequential actions require human approval |
| Integration | Unified orchestration with separate boundaries | Shared orchestration model; project data, credentials, permissions, workspaces, and execution remain isolated |

These constraints are recorded separately in `registry/hub-deployment-profile.json`. The deployment profile itself remains proposed and `owner_approved=false` until the operational decisions below are reviewed.

## Decision proposal

| Area | Proposed initial choice | Why / guardrail |
|---|---|---|
| Deployment | One dedicated Linux host, Docker Compose, separately restartable services | Smallest operable topology; do not deploy the hub on a developer workstation by assumption |
| User model | Single-user first release | Avoid multi-tenant complexity until required |
| Ingress | Private VPN only; no public ingress | Reduce attack surface before identity and hardening evidence exist |
| Identity | OIDC using an existing IdP; provider selection is an owner input | No custom password system; if no IdP exists, defer remote exposure |
| Authorization | Project-scoped roles and action-bound approvals | Single-user does not remove project isolation or approval requirements |
| Secrets | Host-managed encrypted secret files, root-owned and outside Git, mounted only to the service that needs them through Compose secrets | Revisit an external secret manager before multi-host/multi-user operation |
| Worker credentials | No database, Docker socket, host-home, SSH, or cloud credentials in workers | Provider access must be task-scoped and separately brokered; do not copy interactive subscription sessions |
| Workload trust | Trusted private repositories only | Arbitrary public/untrusted repository execution is out of scope |
| Isolation | Non-root hardened containers with dropped capabilities, read-only rootfs, no-new-privileges, bounded resources, restricted mounts | This is not sufficient evidence for hostile multi-tenant isolation |
| Multi-tenant sandbox | Block until gVisor or Firecracker is evaluated and tested | Plain Docker isolation is not treated as a hostile-code boundary |
| Egress | Deny by default; explicit host-firewall or egress-proxy allowlist | Compose network configuration alone does not enforce outbound policy |
| Workspace/artifacts | Separate per-project encrypted local volumes and artifact storage | Requires host encryption and capacity confirmation; do not log prompt/source contents by default |
| Concurrency | One active worker until inventory and resource tests justify more | No host capacity has been measured |
| Retention/recovery | Owner-approved retention by data class, encrypted off-host backups, restore rehearsal | RPO/RTO and retention periods remain owner inputs; no values are invented |
| Provider eligibility | No provider is approved until H0-01 evidence passes | Documentation matrices are not runtime proof |

## Alternatives considered

- **Public HTTPS immediately:** rejected for the initial slice; adds public attack surface before OIDC and operational hardening are verified.
- **Custom username/password authentication:** rejected; use an established OIDC provider or defer exposure.
- **Multi-user from day one:** deferred until tenant boundaries and stronger worker isolation are proven.
- **Plain Docker for hostile multi-tenant code:** rejected; require a gVisor/Firecracker evaluation and adversarial evidence first.
- **Unrestricted worker egress:** rejected; require a reviewed allowlist enforced outside Compose.
- **Copying host provider login state into workers:** rejected; credentials/session material must not be copied or persisted in project workspaces.
- **Guessing retention, RPO/RTO, capacity, or provider eligibility:** rejected; require owner inputs and measured evidence.

## Threat assumptions and residual risks

- The first deployment is for one trusted operator and private repositories; compromise of that operator or host remains a high-impact risk.
- A container shares the host kernel. Non-root execution and capability dropping reduce exposure but do not prove host-escape resistance.
- VPN-only ingress reduces exposure but does not replace OIDC, authorization, TLS, patching, or audit controls.
- File-backed Compose secrets depend on host disk encryption, root permissions, backup hygiene and host compromise resistance.
- Egress policy can be bypassed if not enforced at the host/network boundary; DNS, IPv6 and proxy bypass must be tested.
- Provider CLI subscription/OAuth behavior and geographic/account eligibility remain unverified.
- No cost or resource estimate is supportable until host inventory and a representative workload benchmark exist.

## Consequences

- H1 remains blocked until the owner confirms the identity provider, server inventory, secret lifecycle, data retention, backup/RPO/RTO, and workload trust boundary.
- H0-01 and H0-02 remain independent evidence gates; this ADR does not mark either complete.
- The machine-readable proposal is `registry/hub-deployment-profile.json`, validated by `schemas/hub-deployment-profile.schema.json`.
- Any public ingress, multi-user mode, untrusted repositories, higher concurrency, or external secret manager requires a superseding ADR.

## Required owner confirmations

1. Confirm single-user scope and whether a VPN already exists.
2. Supply the dedicated server inventory; do not reuse workstation specs as server facts.
3. Name the existing OIDC provider or explicitly defer deployment.
4. Approve the host secret-storage approach or select a secret manager.
5. Set data retention, backup location, RPO/RTO, and encryption/key ownership.
6. Approve repository trust and egress allowlists.
7. Review H0-01/H0-02 evidence before authorizing H1.

## Approval

- Owner: pending
- Approved at: pending
- H1 authorized: **No**
