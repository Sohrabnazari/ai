# Workflow: release and production deployment

1. Confirm release scope, approved PRs, and immutable artifact identity.
2. Run CI quality, regression, security, compatibility, and relevant performance checks.
3. Deploy artifact to staging; run smoke and critical journey tests.
4. Review migration compatibility, backup, rollback, and feature flags.
5. Generate release evidence with artifact digest and environment target.
6. Request human approval bound to the exact deployment payload.
7. Revalidate approval and policy checks.
8. Deploy using the project's approved strategy.
9. Verify health checks, error rates, latency, and critical business signals.
10. Stop or roll back on policy-defined failure conditions.
11. Record evidence and update release documentation.

Agents may prepare and validate a release; they cannot authorize production deployment.
