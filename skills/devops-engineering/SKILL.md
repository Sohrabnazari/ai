---
name: devops-engineering
description: Design, implement and verify CI/CD pipelines, containers, infrastructure as code, observability, release and rollback safety and secrets handling, driven by the target repository's own tooling and environments. Use after technology discovery when an approved task changes build and release pipelines, container images, infrastructure as code, deployment configuration, monitoring or secrets handling.
---

# DevOps Engineering

Use this skill **after technology discovery** when an approved task changes build and release pipelines, container images, infrastructure as code, deployment configuration, monitoring or secrets handling. It complements `backend-stack-engineering` and `python-engineering` (application packaging), `polyglot-application-engineering` (cross-language Docker and messaging) and `supervised-release-readiness` (release gates); it does not replace repository discovery.

## Required workflow

1. Read the project's README, runbooks, architecture and deployment notes and the approved scope.
2. Detect the toolchain from evidence, never from habit: `.github/workflows`, GitLab/Jenkins/CircleCI config, `Dockerfile`, Compose files, Terraform/OpenTofu/Pulumi/CloudFormation, Helm/Kustomize/Kubernetes manifests, Ansible, Makefile/justfile, observability config.
3. Select only the applicable sections of `references/capability-matrix.md`.
4. State target environments, blast radius, current deploy path, rollback path, required approvals and failure modes before changing anything.
5. Reuse the existing CI system, IaC tool and conventions. Do not switch providers, add orchestration platforms, change cloud resources or install tools solely because this skill mentions them.
6. Verify with the repository's own commands (workflow lint, image build, `terraform validate`/`plan`, manifest validation, tests). Record exact commands, versions and exit codes. Mark unavailable tools as not configured, never as passed.

## Guardrails

- Never apply infrastructure changes, deploy, rotate secrets, delete resources or run against production without explicit approval; produce a plan or dry run first and show the diff.
- Secrets come from the platform secret store or OIDC federation; never commit, print or echo credentials, tokens or `.env` contents, and never read secret values to fill a config.
- Pin third-party actions, base images and tool versions (by digest or exact version); review what a pipeline can reach before widening permissions. Use least-privilege tokens and scoped service identities.
- Containers: minimal pinned base, multi-stage builds, non-root user, no dev dependencies or secrets in the final image, health checks and graceful shutdown.
- IaC changes are reviewable and reversible: remote state with locking, no manual drift, no destructive changes (replace/destroy) without explicit sign-off, separate environments.
- Every release has a tested rollback or roll-forward path, a health gate and a defined owner; prefer progressive rollout (canary, blue/green) for risky changes, and make database migrations backward compatible with the previous version.
- Pipelines are deterministic and fast: cache by lockfile hash, fail on first real error, no flaky retries that hide failures, no `continue-on-error` on required gates.
- Observability: structured logs without personal data or secrets, golden-signal metrics, alerts tied to user impact with a runbook, traces across service boundaries.

## Completion report

Report detected evidence, design decisions, files changed, the exact verification commands and results, what was not run (and why), environments affected, security and operational risks, and the rollback procedure. A green lint or a successful image build is not proof that a deployment is safe.
