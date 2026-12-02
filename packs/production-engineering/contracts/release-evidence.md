# Release evidence contract

A release bundle includes project, release ID, target environment, source revision, immutable artifact digest, included PRs, required CI checks with run references and exit codes, security scan summary, staging results, migration compatibility and rollback/forward-fix plan, backup/recovery verification, rollout strategy and stop conditions, human approver and exact approved payload, deployment result, post-deploy verification, and rollback/incident reference.

Missing checks are `not_run`, never inferred as passing. Evidence must not contain credentials, secrets, or production personal data.
