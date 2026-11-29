# Personal Visibility Agency

Reusable, human-governed workflows for professional profile audits, evidence-based content, community discovery, and measured iteration. This capability pack is not a deployed social-media service and contains no personal account data.

## Roles

Brand Strategist; Content Researcher; Content Creator; Editor and Fact Checker; Community Researcher; Distribution and Analytics Analyst.

Role files are specifications, not running agents. The host runtime must instantiate them and provide authorized tools.

## Workflows

- Profile audit: read-only baseline, evidence-linked findings, prioritized improvements.
- Strategy: positioning, audience, content pillars, voice, and success metrics.
- Weekly content cycle: research, brief, draft, review, approval, scheduling, measurement.
- Community engagement: discover relevant public conversations and prepare replies for human review.
- Performance review: compare equivalent reporting windows and propose experiments.

## Publishing adapter boundary

Employee orchestration and social publishing are separate concerns. See `docs/personal-visibility-integration-evaluation.md` for the source-linked comparison. The pack defines no mandatory provider. A future private runtime may implement the adapter contract in `schemas/social-publishing-adapter.schema.json` and must obtain an exact-payload approval matching `schemas/social-action-approval.schema.json` before any write.

## Account entitlements and growth planning

V10 adds an evidence-first account entitlement workflow. It records plan tier, granted scopes, individual platform capabilities, and usage limits separately. A Premium/Business/Enterprise label never implies a feature or API permission. Unknown stays unknown.

See docs/personal-visibility-entitlement-aware-growth.md and schemas/social-account-entitlement.schema.json. The repository fixture is synthetic and deliberately unconnected; real account data belongs in private storage.

## Install

    python3 installer/manage.py plan /path/to/project personal-visibility
    python3 installer/manage.py install /path/to/project personal-visibility --apply

The installer stages files under .ai/vendor/packs/personal-visibility/. It does not connect accounts or publish content.

## Safety

Human approval is required for all external writes. No mass engagement, unsolicited bulk DMs, fake interactions, impersonation, or platform-policy evasion. Never invent personal experiences, credentials, metrics, endorsements, or outcomes. Keep credentials, private account identifiers, drafts, analytics exports, and contact notes in private/project storage. Use official APIs or explicitly authorized integrations; platform permissions vary.
