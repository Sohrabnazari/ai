# Phase 8: Production Engineering capability pack

Phase 8 turns the reserved `packs/production-engineering/` directory into a reusable capability pack for target repositories. It does not implement the Remote AI Hub server.

## Operating decisions
- Future hub deployment: self-hosted.
- Autonomy: semi-autonomous; human approval for protected and consequential actions.
- Integration: shared orchestration foundation with the AI Agency, but separate organizations, project data, permissions, and execution boundaries.
- Installation: safe installer under `.ai/vendor/packs/production-engineering/`.
- Provider/model routing: host runtime responsibility; role names are provider-neutral.

## Included
20 specialist roles across eight departments, seven workflows, five policy documents, role/task/release evidence contracts, and project/task/runbook/incident/release templates.

## Phase 8 progress
Three of six subphases are complete (50%). Installer/registry implementation is in progress; automated validation and release review remain pending. See [the subphase tracker](../packs/production-engineering/PHASES.md).

## Exclusions
No runtime server, dashboard, API, database, queue, worker image, secrets, infrastructure provisioning, monitoring installation, provider login, or production deployment implementation.

## Validation
Run `python3 tests/packs/validate.py` and `python3 -m unittest discover -s tests/installer -v`. Provider runtime claims require separate provider-specific smoke tests. Test installation against a temporary target before release.
