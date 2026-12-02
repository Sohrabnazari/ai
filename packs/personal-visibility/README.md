# Personal Visibility Agency

Reusable, human-governed workflows for professional profile audits, evidence-based content, community discovery, and measured iteration. This capability pack is not a deployed social-media service and contains no personal account data.

## Roles

Brand Strategist; Content Researcher; Content Creator; Editor and Fact Checker; Community Researcher; Distribution and Analytics Analyst.

Role files are specifications, not running agents. The host runtime must instantiate them and provide authorized tools. The optional OpenCompany runtime mapping in runtime/opencompany-adapter.md defines an execution adapter; it is not a required dependency or system of record.

## Operating schedule
See SCHEDULE.md for the recommended solo-professional cadence, local-time requirements, budgets, dependencies, pause behavior, and read-only limits. These are schedule contracts, not active jobs.

## Workflows

- Profile audit: read-only baseline, evidence-linked findings, prioritized improvements.
- Strategy: positioning, audience, content pillars, voice, and success metrics.
- Weekly content cycle: research, brief, draft, review, approval, scheduling, measurement.
- Community engagement: discover relevant public conversations and prepare replies for human review.
- Performance review: compare equivalent reporting windows and propose experiments using workflows/performance-review.md.

## Learning and reporting
- policies/learning-and-corrections.md defines append-only corrections, precedence, review, and protected guardrails.
- templates/voice-profile.md stores user-confirmed voice traits and representative writing evidence.
- templates/correction-record.md records dated, reviewable changes.
- templates/weekly-report.md provides platform-separated metrics, uncertainty, decisions, and experiments.

Performance observations may suggest changes; they never silently rewrite the user's voice guide or safety policy.

## Publishing adapter boundary

Employee orchestration and social publishing are separate concerns. See `docs/personal-visibility-integration-evaluation.md` for the source-linked comparison. The pack defines no mandatory provider. A future private runtime may implement the adapter contract in `schemas/social-publishing-adapter.schema.json` and must obtain an exact-payload approval matching `schemas/social-action-approval.schema.json` before any write.

## Install

    python3 installer/manage.py plan /path/to/project personal-visibility
    python3 installer/manage.py install /path/to/project personal-visibility --apply

The installer stages files under .ai/vendor/packs/personal-visibility/. It does not install OpenCompany, connect accounts, or publish content.

## Optional employee runtime

OpenCompany may execute research, planning, draft and review assignments through runtime/opencompany-adapter.md. It is optional and is not installed by this pack. BrainSystem owns canonical identity and memory; Engineering OS owns tasks, schedules and approvals. Direct social publishing is disabled in the initial integration.

## Safety

Human approval is required for all external writes. No mass engagement, unsolicited bulk DMs, fake interactions, impersonation, or platform-policy evasion. Never invent personal experiences, credentials, metrics, endorsements, or outcomes. Keep credentials, private account identifiers, drafts, analytics exports, and contact notes in private/project storage. Use official APIs or explicitly authorized integrations; platform permissions vary.
