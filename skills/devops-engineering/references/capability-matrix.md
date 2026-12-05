# DevOps Engineering Capability Matrix

Use only rows matching the discovered stack. Verification columns list candidates "when configured": run the project's existing command, never invent one.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| CI pipelines | .github/workflows, .gitlab-ci.yml, Jenkinsfile, CircleCI/Buildkite config | Trigger scope, least-privilege tokens, pinned actions, caching by lockfile, job isolation, required checks, fork-PR safety | Existing workflow lint (actionlint), local run of the `run:` steps, dry-run of the pipeline when supported |
| CD and release | Deploy workflows, release scripts, environments, approvals | Environment promotion, manual approval gates, immutable artifacts, versioning, change records, deploy windows | Existing release checks; verify gates and rollback steps by reading config, not by deploying |
| Containers | Dockerfile, .dockerignore, Compose, buildx/bake config | Slim pinned base, multi-stage, non-root, layer caching, no secrets in layers, health check, signal handling, image scanning | Existing image build, hadolint, image scan and container smoke test |
| Orchestration | Kubernetes manifests, Helm charts, Kustomize overlays, Nomad/ECS defs | Resource requests/limits, probes, rollout strategy, PodDisruptionBudget, network policy, config vs secret separation | Existing helm lint/template, kubeconform/kubectl `--dry-run=client` when configured |
| Infrastructure as code | Terraform/OpenTofu, Pulumi, CloudFormation, Ansible | Remote locked state, module versions, drift, plan review, destructive-change detection, environment separation, tagging | Existing fmt/validate and `plan` (never `apply` without approval); policy checks (tflint, checkov) when configured |
| Secrets and identity | Secret manager config, OIDC trust, CI secrets, SOPS/sealed-secrets | No plaintext secrets, rotation, scoped service accounts, OIDC over long-lived keys, audit trail, secret scanning | Existing secret scanners (gitleaks, trufflehog) when configured; never print values |
| Observability | Logging/metrics/tracing config, OpenTelemetry, Prometheus/Grafana, Sentry | Structured logs, no PII, golden signals, SLOs and alerts with runbooks, trace propagation, cardinality control | Existing config validation (promtool, otel collector check); confirm alerts reference a runbook |
| Release and rollback safety | Deploy strategy, feature flags, migrations, health gates | Canary/blue-green, automatic rollback on health failure, backward-compatible migrations, flag cleanup, incident procedure | Staged rollout config review, rollback rehearsal in a non-production environment when available |
| Reliability and operations | Runbooks, backup config, autoscaling, on-call docs | Backups with tested restore, capacity limits, graceful degradation, disaster-recovery objectives, incident ownership | Existing backup/restore tests when configured; otherwise record as not verified |
| Supply chain | Lockfiles, SBOM, dependabot/renovate, signing config | Pinned and verified dependencies, provenance, SBOM generation, signed artifacts, vulnerability triage | Existing audit/scan commands, SBOM and signature verification when configured |

## Rules by area

### Pipelines
Required gates must fail the build. Do not add `continue-on-error`, retry-until-green or skipped tests to make a pipeline pass. Give workflows the minimum `permissions` they need and never expose secrets to untrusted pull-request code.

### Infrastructure changes
Always show the plan or diff first. Treat any replace/destroy, IAM or network change as high blast radius needing explicit approval. Never fix drift by hand in the console without recording it in code.

### Releases
Define before deploying: the health signal, the rollback trigger, who decides, and how data migrations stay compatible with the previous version. A rollback that has never been exercised is an assumption, so say so.

### Secrets
If a secret appears in a diff, log or history, stop, report it, and recommend rotation; do not copy it elsewhere. Prefer short-lived credentials via OIDC over stored keys.
