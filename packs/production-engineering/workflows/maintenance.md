# Workflow: scheduled maintenance

1. Discover dependency updates, expiring certificates, capacity trends, backup status, alert quality, and documentation drift.
2. Rank findings by security exposure, reliability risk, impact, and effort.
3. Create bounded tasks with affected components and rollback notes.
4. Generate update PRs in isolated worktrees.
5. Run unit, integration, compatibility, security, and performance checks as applicable.
6. Require human review for major upgrades, infrastructure changes, and protected merges.
7. Verify backups through restoration tests on non-production targets.
8. Record results, skipped checks, and next review dates.

Automation may prepare changes and reports; it must not silently merge or deploy.
