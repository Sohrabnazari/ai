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
**5 of 6 subphases complete (83.3%).** Manifest/registry integration and automated CI/real-pack installation tests passed. Only owner review and release readiness remain. See [the subphase tracker](../packs/production-engineering/PHASES.md).

## Validation
- Provider manifest validation: passed.
- Pack manifest and source mapping validation: passed.
- Production-engineering temporary-target plan, dry-run, apply, status, and rollback: passed in GitHub Actions.
- [CI run](https://github.com/Sohrabnazari/ai/actions/runs/46270734532).
- Provider-specific live runtime smoke tests remain separate and are not claimed by this pack.
