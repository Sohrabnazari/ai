# Detailed history — PR #94

## Original objective

PR #94 attempted to make H0-03 deployment choices reviewable and machine-checkable. It replaced a blank ADR template with six decision records, added provenance labels and explicit unknowns, and connected a JSON snapshot, schema, validator, tests, and documentation.

The work was stacked on the PR #72 host inventory collector branch. It deliberately did not invent host facts or make infrastructure changes.

## Decision provenance

The PR separated four owner-confirmed constraints from proposed operational defaults.

Owner-confirmed constraints recorded by the PR:

1. Self-hosted deployment.
2. Semi-autonomous execution, with human approval for consequential actions.
3. Unified orchestration while keeping project data, permissions, credentials, and execution boundaries separate.
4. A separate `ai-hub` runtime repository consuming pinned versions of this distribution repository.

Proposed, not approved/deployed, defaults included single-user-first operation, private VPN access, Caddy/TLS, Docker as a prototype, two-worker concurrency, default-deny egress, and LiteLLM as a candidate.

The PR left target host/provider/region, operating system and hardware, VPN provider, identity provider, secret store, provider execution/billing/geographic eligibility, retention, backup/RPO/RTO, and budget unresolved.

## Validation recorded

The PR added a standard-library validator and a unittest suite. The latest recorded workflow attempt (#882) failed at GitHub Actions startup before a job was created. No test step ran in that attempt; the PR correctly treated CI validation as pending.

The validator was intended to prevent:
- Drift in owner-confirmed decisions.
- Marking host inventory verified without evidence.
- Removing required unknowns.
- Marking H1 authorized before H0 gates are satisfied.

## Why it was closed

The PR was closed as a duplicate of the more complete canonical H0-03 proposal in PR #84. The three owner-confirmed constraints from the draft were transferred into PR #84's ADR, machine-readable profile, schema, validator, tests, and decision record.

The old branch must not be treated as a second decision authority. PR #84 is the successor to inspect, and every adopting project still needs its own host discovery and owner approval.

## Current implementation path

1. Read PR #84 and the current deployment profile/schema before making changes.
2. Reconfirm which constraints remain approved for the target project.
3. Inventory the actual host and record source/time for every observation.
4. Select VPN, identity, and secret-store technologies explicitly.
5. Decide provider eligibility and billing only after provider evidence exists.
6. Set retention, backups, RPO/RTO, resource limits, and budget.
7. Test deployment, recovery, access revocation, and secret rotation.
8. Keep H1 blocked until H0-01 and H0-02 evidence is accepted.

## References

- Original PR: https://github.com/Sohrabnazari/ai/pull/94
- Canonical successor: https://github.com/Sohrabnazari/ai/pull/84
- Host inventory foundation: https://github.com/Sohrabnazari/ai/pull/72
- Current H0-03 plan: ../../../docs/h0-implementation-plans/h0-03-deployment-identity-and-secrets.md
