# PR #94 — H0-03: record deployment decisions and approval boundaries

- **Pull request:** https://github.com/Sohrabnazari/ai/pull/94
- **Repository:** `Sohrabnazari/ai`
- **Status at archive time:** Closed as duplicate; not the canonical H0-03 proposal.
- **Original branch:** `feat/h0-03-deployment-adr-2026-11-29`
- **Original base:** PR #72 host inventory collector branch.

## Summary

PR #94 converted a blank H0-03 deployment decision template into a traceable decision record. It added six decision records, provenance labels, owner-approved constraints, proposed defaults, explicit unknowns, a machine-readable JSON decision snapshot, a JSON Schema, a validator, regression tests, and documentation links.

It deliberately did not invent target-host details or configure infrastructure.

## Decisions and unknowns recorded

The PR recorded four owner-confirmed constraints:

1. Self-hosted deployment.
2. Semi-autonomous operation, with human approval for consequential actions.
3. Unified orchestration with separate project data, permissions, credentials, and execution boundaries.
4. A separate `ai-hub` runtime repository consuming pinned versions of this distribution repository.

It distinguished these from proposed defaults such as single-user-first operation, private VPN access, Caddy/TLS, Docker as a prototype, two-worker concurrency, default-deny egress, and LiteLLM as a candidate. These proposals were not represented as approved or deployed.

The PR kept host provider/region, OS and hardware, VPN, identity provider, secret store, provider eligibility/billing/geography, retention, backups/RPO/RTO, and budget unresolved.

## Validation recorded by the PR

The PR added `python3 tests/platform/validate_h0_decisions.py` and a unittest suite. Its latest workflow attempt (#882) ended in GitHub Actions `startup_failure` before a job was created. The PR explicitly did not claim a CI test pass.

The validator was intended to reject drift in owner-approved constraints, unsupported claims that host inventory was verified, removal of required unknowns, or premature H1 authorization.

## Closure reason and canonical successor

PR #94 was closed as a duplicate of the more complete canonical H0-03 proposal in PR #84. Its three owner-confirmed constraints were transferred into PR #84's ADR, machine-readable profile, schema, validator, tests, and decision record.

- **Canonical successor:** https://github.com/Sohrabnazari/ai/pull/84
- **Host inventory foundation:** https://github.com/Sohrabnazari/ai/pull/72
- **Reusable H0-03 plan:** ../../../docs/h0-implementation-plans/h0-03-deployment-identity-and-secrets.md

Do not treat PR #94 as an independent decision authority. Review PR #84 and obtain fresh owner decisions for project-specific operational choices.

## Implementation lessons

- Preserve decision provenance: owner-approved, proposed, discovered, and unknown are different states.
- Never infer a host, identity provider, secret store, network topology, budget, or retention policy.
- Separate architectural constraints from operational defaults.
- Keep H1 blocked until H0 provider and worker evidence has been reviewed.
- Do not claim CI success when the workflow failed before any job ran.

## Historical status boundary

PR #94 improved decision readiness but did not complete H0, prove provider/worker runtime behavior, inventory a live host, deploy the Hub, or authorize H1.
