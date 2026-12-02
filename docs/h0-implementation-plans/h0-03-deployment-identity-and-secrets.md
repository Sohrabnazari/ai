# H0-03 — Deployment, identity and secrets implementation plan

**Related issue:** [#17](https://github.com/Sohrabnazari/ai/issues/17)  
**Status:** Decision and implementation plan; operational choices remain unapproved until an owner records them.  
**Owner boundary:** Deployment repository, infrastructure configuration and service operations.

## 1. Objective

Provide a repeatable, secure deployment decision process for a self-hosted Remote AI Hub. The plan must capture owner decisions, discover target-host facts, provision the selected architecture, and verify identity, network, secrets, backup and recovery controls before the Hub is allowed to orchestrate real work.

This plan preserves the already recorded product constraints:

- Self-hosted deployment.
- Semi-autonomous operation with human approval for consequential actions.
- Unified orchestration with separate project, data and permission boundaries.

These constraints do not, by themselves, select a VPN, identity provider, secrets manager, backup provider, retention period or resource budget.

## 2. Out of scope

- Assuming a specific cloud, VPS, operating system, VPN, identity provider or secret store.
- Committing live host inventory, private IPs, credentials, private keys, tokens or provider account snapshots.
- Exposing the Hub, worker control plane, database or admin interface directly to the public internet.
- Enabling H1 or real provider dispatch before H0-01 and H0-02 evidence is reviewed.
- Treating a proposed ADR or generated host inventory as owner approval.

## 3. Required decision record

Create a project-owned deployment decision record. Each decision must include selected option, rationale, owner, date, security impact, operational cost, recovery impact and review date.

| Decision | Required owner input | Safe default until approved |
|---|---|---|
| Deployment scope | Single-user/private or multi-user; trust boundaries | Single-user private deployment only |
| Network access | VPN/private network provider and allowed peers | No public ingress; deployment blocked |
| Identity | OIDC/identity provider, MFA, session policy, recovery admin | No remote user access until selected |
| Secrets | Secret manager, encryption/key ownership, rotation and audit | No long-lived secrets in repo, image or task workspace |
| Host OS/runtime | Supported OS, kernel, container runtime and patch policy | Unsupported host blocks worker execution |
| Data stores | Database/object storage and encryption-at-rest | No production data until selected |
| Backups | Backup target, encryption, frequency and restore owner | No production data until restore is tested |
| Retention | Run logs, prompts, artifacts, audit events, backups | Minimize collection; do not invent retention periods |
| Recovery | RPO, RTO, restore order and incident owner | No production readiness claim without tested restore |
| Resource envelope | CPU, RAM, disk, concurrency, worker limits | Conservative caps; no unbounded workers |
| Budget | Monthly infrastructure/provider budget and alert thresholds | Billing/scale-up actions require approval |
| Provider policy | Providers, models, account/billing mode and allowed task classes | Dispatch disabled pending H0-01 evidence |

## 4. Target-host discovery

Run the existing redacted host inventory collector on the intended host only after confirming authorization and scope. Treat its output as observations, not verified facts.

Manually verify and record:

- OS distribution/version, kernel, architecture and patch status.
- CPU model/count, RAM, swap, disk capacity/free space and filesystem types.
- Container runtime/version, daemon configuration and rootless capability.
- Firewall, routing, DNS, IPv4/IPv6, VPN and public exposure.
- Existing services/ports and reverse proxy/TLS termination.
- Storage encryption, backup destination and restore access.
- Time synchronization, monitoring, log collection and alerting.
- Host administrator access and recovery path.

Redact public IPs, internal hostnames, usernames, hardware serials and other identifying details from any shared evidence unless they are strictly necessary and approved. Never collect environment variables, home-directory contents, SSH material or secret files.

## 5. Reference logical topology

Use this as a logical boundary, not as a mandate for a specific product:

```text
Authorized operator
      |
      | VPN / private access + MFA
      v
Authenticated ingress
      |
      v
Hub control plane ---- durable metadata store
      |                 encrypted artifact store
      |
      +---- provider adapter boundary
      |
      +---- worker scheduler
                 |
                 v
          isolated task workers
          (one task/worktree boundary)
```

Required separation:

- Operator access is distinct from provider authentication.
- Control-plane identity is distinct from worker identity.
- Each project has its own authorization and data boundary.
- Workers receive scoped task capabilities, not general Hub/admin credentials.
- Secrets are retrieved just in time through a broker or secret manager; they are not baked into images or copied into worktrees.
- Artifact and audit storage is separate from ephemeral worker storage.
- Administrative access is logged and protected by MFA.

## 6. Identity and authorization model

Implement explicit roles and permission checks in the runtime:

- **Owner/admin:** manages deployment, identities, policy and emergency controls.
- **Operator:** creates/approves tasks within granted project scope.
- **Reviewer/approver:** approves consequential actions and release/merge decisions.
- **Service identity:** narrowly scoped machine-to-machine identity for Hub services.
- **Worker identity:** ephemeral, per-run identity restricted to its task and workspace.

Requirements:

- MFA for interactive privileged access.
- Short-lived sessions/tokens and revocation support.
- Project-scoped authorization on every task, artifact and workspace request.
- Deny-by-default authorization; no trust based only on network location.
- Explicit approval binding for consequential actions to task ID, exact action and relevant revision/hash.
- Audit events for authentication, authorization failures, approval, secret access, policy changes and administrative actions.
- Break-glass access must be time-bound, logged and reviewed after use.

## 7. Secrets management

- Select and document one supported secret store or broker before production credentials are introduced.
- Store secret references and metadata in configuration, not secret values.
- Encrypt secrets at rest and in transit; document key ownership and recovery.
- Use separate credentials per provider, project and environment where supported.
- Prefer short-lived, least-privilege credentials; define rotation, expiry and revocation.
- Never expose secrets to untrusted worker tasks by default.
- Redact secrets from logs, traces, crash dumps, artifacts and support bundles.
- Keep development, staging and production secrets separate.
- Test credential revocation and secret-store outage behavior.
- Do not fall back to plaintext files or environment dumps when the secret service is unavailable.

## 8. Deployment and operations sequence

1. Review and approve the decision record; unresolved mandatory choices block deployment.
2. Capture redacted target-host inventory and manually verify observations.
3. Confirm supported OS/kernel/runtime and host patch posture.
4. Provision private network access, firewall and authenticated ingress; verify no unintended public exposure.
5. Provision identity, MFA, roles and project-scoped authorization.
6. Provision secret storage, encryption keys, rotation and audit.
7. Deploy control-plane services with pinned images, non-root identities, health checks and resource limits.
8. Provision metadata/artifact stores, encryption, backup and retention policy.
9. Connect worker runtime only after H0-02 acceptance; keep provider dispatch disabled until H0-01 acceptance.
10. Configure monitoring, audit, alerts, incident response and budget controls.
11. Run security checks, backup restore, credential revocation, service restart and disaster-recovery exercises.
12. Obtain owner sign-off for the exact deployment profile and allowed task classes.

## 9. Verification scenarios

| ID | Scenario | Expected result |
|---|---|---|
| D01 | Public exposure scan | Only explicitly approved ingress is reachable |
| D02 | VPN/private access | Unapproved peers cannot reach Hub or admin endpoints |
| D03 | MFA and session revocation | Privileged access requires MFA; revoked sessions stop working |
| D04 | Project authorization | Cross-project task, artifact and workspace access is denied |
| D05 | Service/worker identity | Service and worker identities cannot perform admin operations |
| D06 | Secret access | Only authorized service/task obtains the scoped secret; access is audited |
| D07 | Secret rotation/revocation | Old credential stops working and no plaintext is exposed |
| D08 | Audit coverage | Authentication, approvals, policy changes and secret access are traceable |
| D09 | Backup restore | Restore meets owner-approved RPO/RTO and integrity checks |
| D10 | Retention/deletion | Data expires/deletes according to the approved policy and evidence is retained appropriately |
| D11 | Resource/budget limits | Quotas and alerts trigger before the approved ceiling is exceeded |
| D12 | Service restart/recovery | Control plane recovers without duplicate or unauthorized task execution |
| D13 | Provider dispatch gate | Dispatch remains disabled unless H0-01 and H0-02 are accepted |
| D14 | Approval binding | Changed action or revision invalidates the prior approval |

## 10. Acceptance criteria

- [ ] The three product constraints are retained and the remaining decisions have named owners and explicit approvals.
- [ ] Redacted host inventory is collected and manually verified on the intended target host.
- [ ] No unapproved public ingress exists; private access and MFA are tested.
- [ ] Identity roles, project isolation and service/worker identities are implemented and tested.
- [ ] Secret storage, encryption, rotation, revocation and audit are verified.
- [ ] Backup restore has been exercised against approved RPO/RTO.
- [ ] Retention, resource limits, monitoring, incident response and budget alerts are configured.
- [ ] D01–D14 have reviewable evidence or explicit owner-approved exceptions.
- [ ] Provider dispatch and worker admission remain gated by accepted H0-01/H0-02 evidence.
- [ ] Owner signs off the exact deployment profile, residual risks and permitted task classes.

## 11. Rollout gates

- **Gate A — decisions:** no provisioning beyond a disposable test environment until mandatory decisions are approved.
- **Gate B — private foundation:** no real user/project data until private ingress, identity, secret storage and audit are verified.
- **Gate C — worker integration:** no worker execution until H0-02 is accepted for the intended task trust level.
- **Gate D — provider integration:** no real provider dispatch until H0-01 is accepted for each selected provider and billing mode.
- **Gate E — production acceptance:** no production designation until restore, revocation, monitoring, resource and incident exercises pass.

**H0-03 is complete only when the deployment profile is approved, provisioned and verified. A filled template or proposed ADR alone is not completion.**
