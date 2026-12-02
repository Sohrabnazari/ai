# Release and deployment policy

## Prerequisites
Approved PR and immutable artifact digest; required CI/security gates; staging and smoke tests; migration compatibility and rollback/forward-fix plan; verified backup/recovery; release notes, owner, and monitoring plan.

## Approval
Human approval is required before protected-branch merge, production deployment, production migration, infrastructure destruction, and actions outside explicitly pre-approved bounded policy. Approval references the exact artifact digest, target, migration set, and action. Material changes invalidate approval.

## Safety
Promote the same immutable artifact validated in staging. Prefer backward-compatible migrations. Use health checks and bounded rollouts. Stop on failed health checks or SLO guardrails. Record artifact, approver, timestamps, and evidence.
