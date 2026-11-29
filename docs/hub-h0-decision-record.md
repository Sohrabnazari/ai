# H0 infrastructure and deployment decision record

Status: **partially decided**. The owner-approved product constraints are recorded below. Host-specific facts, provider eligibility, identity, secret-store implementation, and runtime security evidence remain unresolved. This record does not authorize deployment or H1.

Machine-readable snapshot: [`registry/h0-deployment-decisions.json`](../registry/h0-deployment-decisions.json), validated by `tests/platform/validate_h0_decisions.py`.

## Decision provenance

This record separates three kinds of information:

1. **Owner-approved constraints** — decisions explicitly selected for this project.
2. **Proposed defaults** — inherited from the earlier H0 discovery runbook; they remain proposals until reviewed.
3. **Unknowns** — facts that require host inspection, provider testing, or an explicit owner decision. Unknown values must not be guessed.

## Owner-approved product constraints

| Area | Decision | Boundary |
|---|---|---|
| Deployment | **Self-hosted** | The runtime is deployed on infrastructure controlled by the owner; this is not a hosted SaaS product |
| Autonomy | **Semi-autonomous** | Agents may explore, plan, implement within approved scope, and prepare reviewable changes; consequential actions remain approval-gated |
| Integration | **Unified orchestration with separate boundaries** | One orchestration model; separate project data, credentials, permissions, workspaces, and execution boundaries |
| Runtime repository | **Separate `ai-hub` repository** | This `ai` repository remains the reusable distribution plane for contracts, schemas, packs, and tools |

### Required human approval

The hub must pause before protected-path or scope expansion, secret access, external side effects, branch push, PR publication/update, merge, release, deployment, production data changes, destructive operations, infrastructure changes, or policy/security exceptions. Approval must bind to the exact action payload and expire if that payload changes.

Unified integration does not mean shared unrestricted access. Engineering OS remains the source of truth for tasks and approvals; the Hub owns execution attempts and provider sessions; workers own isolated execution; project repositories own their Project Brain and source code.

## Proposed operating defaults — not final approvals

| Decision | Current proposal | State / condition |
|---|---|---|
| Initial user model | Single-user first; defer multi-user | Proposed; confirm before H1 |
| Network exposure | Private VPN-only access; no public application ingress initially | Proposed; VPN provider not selected |
| VPN | Tailscale or WireGuard | Unresolved; test operational fit |
| Edge | Caddy with TLS if an HTTPS edge is needed | Proposed; configuration not deployed |
| Worker baseline | Docker/Compose, non-root, read-only base, dropped capabilities, no-new-privileges, bounded resources, no host socket/home | Prototype baseline only; H0-02 evidence required |
| Untrusted code | Do not accept hostile or multi-tenant workloads on plain Docker alone | Blocked pending threat model and stronger isolation assessment |
| Network egress | Default deny with explicit provider/package/Git allowlist | Proposed; DNS and IPv6 bypass tests required |
| Initial concurrency | At most two concurrent code-writing workers | Proposed from the existing discovery plan; validate against host capacity |
| Model gateway | LiteLLM behind a provider-neutral internal interface | Candidate only; CLI/subscription compatibility unverified |
| Secrets | Runtime-injected, task/provider-scoped secrets; never baked into images or copied into project workspaces | Requirement accepted; secret-store implementation unresolved |
| Persistence | Persistent per-project checkout separated from disposable task worktrees and containers | Required architecture; storage implementation/capacity unresolved |
| Backups | Encrypted backups and restore rehearsal before production use | Requirement accepted; schedule, RPO, and RTO unresolved |

## Server inventory

No host inventory has been collected or independently reviewed in this PR. Run `python3 tools/h0_inventory.py --output ./h0-inventory.json` on the intended host, then manually verify the result. The collector does not read credentials, verify provider authentication, inspect firewall rules, or prove Docker daemon health.

| Field | Observed value | State | Evidence |
|---|---|---|---|
| Provider / account / region | | unknown | |
| OS image / version / kernel | | unknown | |
| CPU / architecture / RAM | | unknown | |
| Disk devices / filesystem / free capacity | | unknown | |
| Existing services / workloads | | unknown | |
| Container runtime / daemon health | | unknown | |
| Firewall / exposed ports / SSH access | | unknown | |
| VPN / private network / DNS / TLS | | unknown | |
| Backup / restore / monitoring | | unknown | |

Allowed states: `verified`, `assumed`, `unknown`, `not_applicable`. An assumption is not a deployment input until verified. Do not commit raw host inventory output if it contains private infrastructure details; retain it in an approved private location and reference a redacted evidence identifier.

## Identity and secret management

These decisions remain open:

- Identity provider and whether OIDC is required for the first single-user deployment.
- Separate authentication paths for the browser/API, CLI, provider-native subscriptions, and service-to-service calls.
- Secret-store implementation and rotation/revocation lifecycle.
- Short-lived credential injection and whether a provider requires an interactive worker-local login.
- Audit requirements for secret access without recording secret values.

Non-negotiable controls:

- No credentials, tokens, cookies, account identifiers, or raw environment dumps in Git, task payloads, logs, artifacts, or project files.
- Workers receive only the credentials explicitly required for their task/provider.
- Workers never receive control-plane database credentials, host Docker access, or general-purpose host home/SSH/cloud credential mounts.
- Provider API billing and native CLI subscription sessions remain separate execution modes; no silent billing fallback.

## Provider account and execution constraints

| Provider | Eligibility | Execution mode | Billing / geographic constraints | Evidence |
|---|---|---|---|---|
| Claude Code | unknown | API / headless CLI / interactive CLI not selected | unknown | H0-01 required |
| Codex CLI | unknown | API / headless CLI / interactive CLI not selected | unknown | H0-01 required |
| Cursor Agent | unknown | API / headless CLI / interactive CLI not selected | unknown | H0-01 required |
| Gemini CLI | unknown | API / headless CLI / interactive CLI not selected | unknown | H0-01 required |
| Grok Build | unknown | API / headless CLI / interactive CLI not selected | unknown | H0-01 required |

Do not store API keys, OAuth tokens, account IDs, private billing details, or credentials in this record. The first provider is selected only after a pinned-version run passes the minimum adapter gate in [the H0 protocol](h0-spike-protocol.md).

## Architecture decision records

### ADR-H0-001 — Self-hosted product and repository boundary

- **Status:** Accepted for product direction; deployment topology remains proposed.
- **Context:** The owner selected self-hosting. The reusable template repository must not own server secrets, runtime databases, worker images, or deployment lifecycle.
- **Options:** Hosted SaaS; runtime inside the template repository; separate self-hosted runtime.
- **Decision:** Use a separate self-hosted `ai-hub` runtime repository consuming pinned releases/commits of `Sohrabnazari/ai`.
- **Consequences:** Runtime migrations, services, secrets, worker images, and deployment automation stay outside this repository. H0 must still verify host capacity, ingress, identity, and operations.
- **Evidence:** Owner-approved self-hosted choice; [platform implementation boundaries](platform-implementation-boundaries.md).
- **Revisit trigger:** A deliberate change to hosting ownership or repository lifecycle.

### ADR-H0-002 — Semi-autonomous operating model and unified integration

- **Status:** Accepted for product direction.
- **Context:** The system must coordinate the engineering team without granting unreviewed authority over consequential actions.
- **Options:** Manual-only; semi-autonomous; fully autonomous; independent per-plane orchestrators.
- **Decision:** Use one unified orchestration model with separate data/permission boundaries. Keep semi-autonomous execution and action-bound human approvals.
- **Consequences:** The Hub may prepare changes but cannot push, publish PRs, merge, release, deploy, mutate production data, or perform destructive/infrastructure actions without explicit approval.
- **Evidence:** Owner-approved autonomy and integration choices; [Remote AI Hub architecture](remote-ai-hub-architecture.md).
- **Revisit trigger:** Explicit owner approval of a narrower or broader autonomy policy.

### ADR-H0-003 — Initial deployment access and user model

- **Status:** Proposed; requires owner confirmation.
- **Context:** The first implementation should minimize exposed attack surface and avoid premature multi-tenant complexity.
- **Options:** Public HTTPS with OIDC from day one; private VPN-only single-user deployment; multi-user deployment.
- **Decision:** Propose single-user first with private VPN-only access. Tailscale versus WireGuard and the identity provider remain undecided. Do not expose public application endpoints until identity and threat-model decisions are reviewed.
- **Consequences:** Remote access and identity setup are H0 exit dependencies; this is not a deployed configuration.
- **Evidence:** Existing H0 discovery runbook; no live server verification.
- **Revisit trigger:** Confirmed multi-user requirement or inability to operate the private network reliably.

### ADR-H0-004 — Worker isolation baseline

- **Status:** Proposed for disposable prototype only; not production-approved.
- **Context:** Worker processes execute repository code and must be isolated from the control plane and host credentials.
- **Options:** Hardened Docker; rootless Docker; gVisor; Firecracker/microVM.
- **Decision:** Evaluate a hardened Docker baseline only on a disposable single-user host. Require non-root execution, no host socket/home mounts, read-only base, dropped capabilities, no-new-privileges, resource limits, and default-deny network. Evaluate gVisor or Firecracker before hostile or multi-tenant workloads.
- **Consequences:** A passing smoke probe is not a container-escape assessment. H0-02 remains open until all required worker scenarios and residual risks are reviewed.
- **Evidence:** H0 protocol and opt-in probe branch; live evidence not attached to this decision record.
- **Revisit trigger:** Any untrusted or multi-tenant workload, failed isolation test, or host/runtime change.

### ADR-H0-005 — Provider and model gateway selection

- **Status:** Open; evidence required.
- **Context:** Provider APIs, native CLI subscriptions, and interactive OAuth sessions have different capabilities and billing boundaries.
- **Options:** Provider-native CLI; API-backed adapter; internal gateway such as LiteLLM; combinations with explicit separation.
- **Decision:** Do not select a first provider or gateway until H0-01 tests exact CLI versions, authentication modes, permissions, structured events, cancellation, credential isolation, usage, and geographic eligibility. LiteLLM remains a candidate, not a chosen runtime dependency.
- **Consequences:** H1 may define provider-neutral interfaces, but H3 adapter selection remains blocked on evidence.
- **Evidence:** H0 provider matrix and scenario protocol; no live provider result attached.
- **Revisit trigger:** Completed provider evidence and owner review.

### ADR-H0-006 — Identity, secrets, retention, and recovery

- **Status:** Open; host and operational facts required.
- **Context:** These decisions depend on the real host, expected users, provider authentication modes, and data sensitivity.
- **Options:** OIDC/local single-user auth; host/cloud secret manager; local/object artifact storage; alternative retention and recovery targets.
- **Decision:** Preserve runtime-injected scoped secrets, private-by-default access, encrypted backups, and explicit deletion as requirements. Do not choose an IdP, secret store, retention period, RPO, or RTO without owner input and host inventory.
- **Consequences:** H1 deployment work remains blocked. No credential or personal data is added to this repository.
- **Evidence:** Current H0 decision template and host inventory collector; values remain unknown.
- **Revisit trigger:** Verified host inventory and explicit owner choices.

## H0 status and authorization

| Work package | Artifacts available | Live/owner evidence | State |
|---|---|---|---|
| H0-01 Provider execution | Scenario protocol, provider matrix, Claude preflight | No complete provider evidence set attached | Open |
| H0-02 Worker isolation | Scenario protocol and opt-in Docker smoke probe branch | Full adversarial, egress, worktree, recovery evidence not attached | Open |
| H0-03 Deployment decisions | Inventory collector, this decision record, machine-readable snapshot | Host inventory and remaining owner decisions pending | Partially decided |

- Owner-approved architecture constraints recorded: **4/4**.
- Operational/host-specific decisions still unresolved: **10**.
- H0 completed work packages: **0/3**.
- Remote AI Hub phases: **7 (H0–H6)**; completed phases: **0/7**.
- **H1 implementation authorized: no.**

The machine-readable validator intentionally fails if the approved constraints drift, host inventory is marked verified without evidence, required unknowns disappear, or H1 is marked authorized by documentation alone.
