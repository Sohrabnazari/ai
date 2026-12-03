# H0 reusable project implementation plans

These plans define how a newly onboarded project can implement and verify the Remote AI Hub H0 capabilities. They are **implementation specifications**, not claims that provider execution, worker isolation, or deployment has already been implemented or tested.

They are intended to be copied or referenced when this toolkit is added to a new project. Project-specific values must be discovered from that checkout; do not copy assumptions, credentials, hostnames, network ranges, provider entitlements, or deployment choices from another project.

## Plans

| Plan | Issue | Purpose | Required outcome |
|---|---|---|---|
| [H0-01 Provider CLI execution](./h0-01-provider-cli-execution.md) | [#15](https://github.com/Sohrabnazari/ai/issues/15) | Define reproducible, bounded provider CLI adapters and normalized evidence | A provider-neutral adapter contract and validated evidence for each enabled provider |
| [H0-02 Isolated worker and Git workspace lifecycle](./h0-02-worker-isolation-and-workspaces.md) | [#16](https://github.com/Sohrabnazari/ai/issues/16) | Define worker isolation, adversarial tests, task worktrees, cancellation and recovery | Evidence-backed worker boundary and recoverable workspace lifecycle |
| [H0-03 Deployment, identity and secrets](./h0-03-deployment-identity-and-secrets.md) | [#17](https://github.com/Sohrabnazari/ai/issues/17) | Define a repeatable deployment decision and provisioning process | An approved deployment profile and tested operational runbooks |

Current status and next actions for each issue: [H0 remaining work](../h0-remaining-work.md).

## How to use these plans in a new project

1. Install the relevant toolkit packs using the repository installer. Read [Architecture](../../ARCHITECTURE.md) first; this repository is a distribution source, not the target project's runtime.
2. Create a project-owned implementation plan from the applicable H0 document. Preserve the acceptance criteria and evidence requirements; fill project-specific discovery sections from the target checkout.
3. Identify the actual runtime repositories and services. Provider execution belongs to the AI Coding Hub runtime; worker isolation belongs to the worker runtime; deployment choices belong to the deployment environment. Do not implement runtime services inside this template repository merely because the plan is stored here.
4. Record each project's decisions, pinned versions, image digests, evidence references and unresolved risks in that project's private or approved documentation. Never commit credentials, raw environment dumps, personal account snapshots, or unredacted host inventory.
5. Implement in small, reviewable changes. Keep the project-specific plan open until its acceptance criteria are met with real evidence.
6. Validate evidence using the existing H0 protocol and evidence validator where those tools are present. Synthetic fixtures validate tooling; they do not count as live provider or worker evidence.

## Shared implementation rules

- **Fail closed:** unknown, stale, missing, contradictory or unverifiable evidence never enables execution or deployment.
- **Least privilege:** provider and worker processes receive only the permissions and data needed for one authorized task.
- **Human approval:** consequential actions, external publication, destructive operations, billing changes and deployment changes require explicit approval.
- **Reproducibility:** pin CLI versions, worker image digests, test fixtures and scenario definitions. Record the exact tested versions.
- **Evidence before enablement:** a configured adapter is not a proven adapter; a passing Docker smoke test is not a container escape assessment; a proposed ADR is not an approved deployment.
- **No secrets in evidence:** record authentication mode and credential-source type only, never tokens, secret values, private keys, cookies or raw process environments.
- **Project boundaries:** keep each project's data, repository credentials, workspaces, network policy and authorization isolated.
- **No silent policy changes:** changes to provider eligibility, billing, identity, retention, network exposure or autonomy require review and an auditable decision.

## Completion semantics

Use these states consistently in each adopting project:

- `planned`: the plan exists; implementation has not started.
- `in_progress`: code or configuration is being implemented.
- `implemented_unverified`: code exists, but required live evidence is missing.
- `verified`: acceptance scenarios passed with current, reviewable evidence.
- `blocked`: a dependency, owner decision, environment or safety gate prevents progress.
- `accepted`: an authorized owner reviewed the evidence and approved the capability for its stated scope.

Do not equate documentation coverage, unit-test success, or synthetic fixtures with `verified` or `accepted`.

## Existing H0 foundations to reuse

The repository already has prior H0 protocol, preflight, probe and evidence-validation work in review. Audit the current branch/PR state before implementing equivalents:

- [Issue #15 — provider CLI execution](https://github.com/Sohrabnazari/ai/issues/15)
- [Issue #16 — worker isolation and workspace lifecycle](https://github.com/Sohrabnazari/ai/issues/16)
- [Issue #17 — deployment, identity and secrets](https://github.com/Sohrabnazari/ai/issues/17)
- [PR #24 — H0 protocol and evidence schema](https://github.com/Sohrabnazari/ai/pull/24)
- [PR #61 — Claude Code preflight harness](https://github.com/Sohrabnazari/ai/pull/61)
- [PR #72 — redacted host inventory collector](https://github.com/Sohrabnazari/ai/pull/72)
- [PR #84 — H0-03 deployment ADR proposal](https://github.com/Sohrabnazari/ai/pull/84)
- [PR #85 — Claude/Grok subscription preflight](https://github.com/Sohrabnazari/ai/pull/85)
- [PR #86 — Docker worker isolation smoke probe](https://github.com/Sohrabnazari/ai/pull/86)
- [PR #132 — H0 evidence bundle validator](https://github.com/Sohrabnazari/ai/pull/132)

These links are audit references, not assertions that the PRs are merged or that their proposed checks have passed in a live environment.


## Closed pull request history

The [closed H0-related PR archive](../pr/README.md) preserves the rationale, design details, validation boundaries, and successor links for superseded or closed work. Consult it before reviving an older branch or reimplementing a previously attempted slice.
