# Incident response policy

1. Create an incident record and assign a human incident owner.
2. Classify severity using the project's impact policy.
3. Preserve timestamps, logs, metrics, traces, deployment history, and relevant changes.
4. Separate confirmed facts from hypotheses.
5. Prefer reversible mitigations with bounded blast radius.
6. Obtain approval unless the exact recovery action is pre-approved.
7. Verify recovery against user-facing health signals and SLOs.
8. Communicate impact, mitigation, and residual risk.
9. Produce a blameless postmortem with owned follow-up tasks.

Never run destructive recovery, delete data, restore backups, or modify access controls without explicit human authorization.
