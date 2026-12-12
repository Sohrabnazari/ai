---
name: supervised-release-readiness
description: Assess release readiness and rollback without performing release operations. Use before a release, tag or deployment, or when asked whether a branch is ready to ship.
---
# Supervised release readiness
1. Inspect branch, base, Git status, full diff, and release scope.
2. Verify required checks from actual output and CI status.
3. Inspect configuration, migrations, compatibility, secrets, and operational dependencies.
4. Confirm documentation and evidence are current.
5. Identify rollback steps and data-loss risks.
6. List missing approvals and unresolved blockers.
7. Produce a release-readiness report.
Never merge, tag, publish, push, deploy, or access production systems.
