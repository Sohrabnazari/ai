# AI-native data dashboards and decision systems

**Status:** implementation-ready architecture guidance; documentation only.  
**Source:** user-supplied subtitle transcript about Claude Dashboards and information-design practices.  
**Scope:** reusable dashboard engineering for the AI-native software engineering template.  
**Non-goal:** reproducing Claude Artifacts, installing Claude-specific dashboard tooling, or introducing a second data platform.

## 1. Executive summary

A dashboard is a decision-support application, not a collection of attractive charts. An AI agent must establish the intended decisions, data authority, metric definitions, visualization rules, freshness guarantees, and access policy before generating its UI.

The transcript's five pillars are:

1. **Why — purpose:** operational, strategic, or analytical decision support.
2. **Where — sources:** databases, warehouses, APIs, SaaS connectors, files, and approved custom adapters.
3. **What — metrics:** a small, governed set of metrics tied to the purpose.
4. **How — presentation:** hierarchy, suitable visual encodings, accessible design, and low chart junk.
5. **When — freshness:** explicit refresh, caching, latency, and stale-data behavior.

These pillars should become a reusable discovery and implementation workflow, not a vendor-specific feature dependency.

## 2. Repository and platform fit

The existing platform already assigns the relevant responsibilities:

| Concern | Canonical owner | Dashboard integration rule |
|---|---|---|
| Product intent and risk decisions | Human owner | Approves audience, purpose, sensitive-data use, and consequential actions |
| Task lifecycle, dependencies, acceptance and evidence | Engineering OS | Dashboard work is a normal initiative/task; no dashboard-specific task store |
| Approved knowledge and provenance | Global / Project Brain | Stores reviewed metric definitions, source notes and design decisions within scope |
| Roles and capability compatibility | Agent Intelligence | Supplies analyst, data engineer, frontend, backend, security and reviewer role profiles |
| Runs, tools, provider routing, budgets and audit | AI Coding Hub | Coordinates agent execution and connector/tool grants |
| Reusable skills, packs, schemas and installers | This repository | Distributes dashboard workflow guidance and optional templates |
| Target application | Application repository | Owns its source code, deployed dashboard, secrets, data contracts and operational configuration |

Related foundations to reuse:
- `docs/design-first-ai-native-engineering-playbook.md` for the interview and decision-first workflow.
- `docs/afk-agents-and-software-factory.md` for the read-only dashboard and future production-signal roadmap.
- `docs/ai-native-automation-and-agent-team-patterns.md` for specialist roles and orchestration boundaries.
- `docs/platform-data-model.md` and `docs/platform-roadmap.md` for canonical platform ownership.
- `docs/technology-capability-map.md` for stack-aware skill selection.
- Production Engineering's existing security, observability, testing and frontend/backend guidance.

This guide fills the gap between those foundations: how to engineer a trustworthy dashboard from source discovery through ongoing operation. It does not claim that a dashboard runtime, BI connector, warehouse integration or new skill is currently installed.

## 3. Dashboard purpose and audience

The discovery agent must classify the primary dashboard purpose before proposing metrics or charts.

| Type | Primary question | Typical users | Example |
|---|---|---|---|
| Operational | What needs attention now? | Operators and frontline teams | Open support tickets by urgency and waiting time |
| Strategic | Are we progressing toward our goals? | Owners and management | Actual revenue versus target by month |
| Analytical | What explains an outcome, and what should we investigate? | Analysts and decision-makers | Retention and churn cohort comparisons |

A dashboard may contain secondary views, but it must have one declared primary purpose. Do not mix unrelated operational queues, executive KPIs and exploratory analysis into one unstructured page.

### Required discovery questions

The agent should interview the owner one question at a time where decisions are ambiguous. It must not start implementation until it can record:

- The decision(s) this dashboard should improve.
- Primary audience, access level and expected actions.
- Dashboard type and scope (team, product, organization, tenant).
- Success criteria and non-goals.
- Critical response time and acceptable data delay.
- Sensitive data categories and retention constraints.
- Existing dashboards/reports to reuse or replace.
- Required export, sharing, accessibility and localization behavior.

Produce a short dashboard brief and obtain owner confirmation for material assumptions.

## 4. Data-source discovery and integration

### 4.1 Inventory before connecting

Build a source inventory containing:
- Source identifier, owner, business purpose and system of record.
- Data domain, tables/endpoints/files and available time range.
- Authentication method and least-privilege scope.
- Update cadence, expected latency, rate limits and availability.
- Data classification, residency, retention and sharing restrictions.
- API/connector version, pagination, deletion semantics and known gaps.
- Estimated operational cost and failure mode.

Discover relevant sources broadly, but do not automatically connect every available account or dataset. Discovery is read-only. Connection and permission grants require explicit owner action. Data minimization and source authorization override the idea of connecting everything and trimming later.

### 4.2 Source adapter strategy

Prefer, in order:
1. Supported official APIs or maintained connectors.
2. Approved database/warehouse read-only credentials or views.
3. Documented export or file ingestion.
4. A purpose-built adapter/CLI where the owner authorizes it and terms permit it.

A custom CLI or connector is an adapter, not permission to bypass authentication, access controls, contractual restrictions, rate limits or paywalls. Do not reverse engineer private APIs, scrape authenticated applications, evade controls, or reproduce a paid provider's proprietary derived dataset without explicit legal and owner approval. Validate any independently computed metric against an authorized reference before relying on it.

Each adapter must expose a narrow, typed contract and document:
- Inputs, outputs, schema/version and pagination.
- Authentication and required scopes.
- Timeouts, retries, rate limiting and idempotency.
- Error taxonomy and partial-result behavior.
- Provenance metadata and source timestamp.
- Data classification and allowed consumers.
- Health checks and contract tests.

Never put credentials, raw private records or sensitive connector payloads in the public template repository, prompts, logs, screenshots or fixtures.

### 4.3 Warehouse and database access

For warehouses such as Snowflake, BigQuery or Databricks, use read-only roles, approved views, query limits, cost controls and query timeouts. Avoid unrestricted production credentials. Prefer curated views or a semantic layer over allowing an agent to invent arbitrary joins across operational tables.

A direct database connection is not automatically safer or more correct than an API. Record ownership, freshness, semantics and access policy for each source.

## 5. Metric definitions and semantic governance

The agent must not infer a KPI from column names alone. The owner and relevant domain expert remain accountable for business meaning.

For every displayed metric, define:

| Field | Requirement |
|---|---|
| Stable ID and name | Unique, human-readable and versioned |
| Business question | Decision or outcome the metric informs |
| Formula | Explicit expression, not prose alone |
| Numerator / denominator | Where applicable, with zero/null handling |
| Grain and dimensions | Entity, time grain, filters and grouping |
| Inclusion / exclusion | Cohort, status, cancellation, test data and edge cases |
| Unit and format | Currency, percent, count, duration, precision |
| Time semantics | Event time, processing time, timezone and period boundaries |
| Source lineage | Source IDs, tables/fields, transformation and query/version |
| Owner and approval | Accountable domain owner and review status |
| Freshness expectation | Maximum acceptable age and stale threshold |
| Validation | Reconciliation query, fixture or invariant |

Use a governed semantic/metrics layer when multiple dashboards share definitions. Avoid copying formulas into separate frontend components. Changes to a material KPI formula require versioning, review and a visible effective date.

### Metric selection and hierarchy

Start from the dashboard purpose and select a small number of metrics that drive decisions. The transcript recommends placing roughly three to five headline values at the top; treat this as a heuristic, not a hard limit.

- Headline metrics: current value, target/threshold, comparison period and trend when meaningful.
- Supporting metrics: explain the headline or help decide the next action.
- Diagnostic detail: drill-down, table or expandable section for investigation.
- Avoid vanity metrics and metrics without an owner, definition or action.

Every number must be traceable to a definition and source. If lineage or reconciliation is unavailable, label the value as provisional or do not display it as authoritative.

## 6. Visualization and UX standards

Use the smallest visual vocabulary that makes the decision clear.

- Prefer simple, direct charts with readable labels, meaningful scales and explicit units.
- Use line charts for trends over time; bars for category comparisons; tables for exact values and detailed records.
- Use pie/donut charts only for a small number of mutually exclusive parts of a meaningful whole; otherwise prefer bars or tables.
- Avoid 3D charts, decorative gauges, speedometers, gradients and visual effects that obscure comparisons.
- Avoid chart junk, redundant legends, excessive gridlines, unexplained abbreviations and unnecessary animation.
- Put the primary decision and headline metrics first; use progressive disclosure for secondary detail.
- Show empty, loading, partial, error, stale and permission-denied states distinctly.
- Include accessible names, keyboard navigation, adequate contrast, non-color status cues and responsive behavior.
- Respect locale, timezone, currency and number formatting. RTL layouts must be tested when the target product supports Persian/Arabic.
- Reuse the target application's design system. Reference galleries may inspire exploration but are not implementation specifications.

Before building the final UI, the design agent should propose two or three low-cost layout directions using the actual dashboard brief, then obtain approval when the choice materially affects user workflows or brand standards.

## 7. Freshness, refresh and storage

Freshness is a product contract, not a timer chosen for convenience.

Define per source and metric:
- Expected source update interval.
- Ingestion/refresh schedule and timezone.
- Maximum acceptable data age.
- Cache TTL and invalidation behavior.
- Retry/backoff and failure alert policy.
- Last successful refresh and source watermark.
- Whether the view is live, cached, snapshot-based or mixed.

Use on-open refresh for personal or low-traffic views when suitable. Use scheduled refresh for shared team dashboards where users need consistent prepared data. Do not refresh more often than the source can change or the business decision requires. Refresh jobs must be idempotent, bounded, observable and cancellable.

The UI must show **last updated**, freshness status and partial-source failures. Never silently present stale data as current. A failed refresh must not erase the last known good snapshot unless policy requires deletion; display its age and stale state clearly.

Choose storage deliberately:
- Live query: viewer access and connector authorization are evaluated at request time.
- Shared snapshot/materialization: the service stores a bounded dataset for authorized readers.
- Hybrid: cache selected aggregates while keeping sensitive drill-downs behind source authorization.

Do not assume dashboard vendors' storage quotas, sharing defaults or refresh semantics apply to this platform. Define retention, encryption, residency, deletion, backup and access revocation for the actual runtime.

## 8. Security, privacy and sharing

Threat-model the dashboard as a data product. At minimum:

- Authenticate viewers and authorize every source, metric, row and drill-down.
- Enforce tenant and project isolation server-side; never rely on hidden UI controls.
- Use least-privilege, read-only source identities and short-lived credentials where supported.
- Keep secrets out of browser bundles, client-side artifacts, prompts, logs and Git.
- Classify PII, financial, health, employment and other regulated data before ingestion.
- Apply row/column-level controls, aggregation thresholds and export restrictions where required.
- Treat connector output and user comments as untrusted input.
- Audit data access, refresh operations, permission changes and exports without logging raw sensitive records.
- Define retention/deletion, data residency and incident response.
- Sharing must not silently grant a recipient access to the creator's personal connectors.
- A stored snapshot must have explicit owner, audience, expiry and revocation semantics.
- AI Q&A over a dashboard must use the same authorization and metric definitions as the visual UI.

Human approval is required before connecting sensitive sources, widening sharing, exporting restricted data, changing retention or enabling external AI processing.

## 9. AI-assisted dashboard interaction

An optional natural-language assistant may answer questions using the dashboard's approved semantic layer and authorized data. It must:

1. Resolve the question to known metric IDs and allowed dimensions.
2. Show the metric definition, filters, time range and source freshness used.
3. Return a query/trace reference or reproducible explanation where policy permits.
4. Distinguish observed facts, calculated values, estimates and hypotheses.
5. Say when the data cannot answer the question; do not fabricate missing values.
6. Apply viewer authorization before query execution and before returning results.
7. Avoid arbitrary SQL execution from natural-language input; use parameterized, allowlisted query plans.
8. Keep conversation data out of durable memory unless an approved retention policy explicitly allows it.

Generated narrative is explanatory, not an authority for financial, operational or personnel decisions. The dashboard should remain useful without the AI chat feature.

## 10. Agent workflow and responsibility

Use existing Agent Intelligence profiles and Engineering OS tasks. Do not create a permanent agent per chart or a second dashboard orchestrator.

| Role | Responsibility | Required output |
|---|---|---|
| Product/owner advisor | Clarify purpose, audience, decisions and risk | Approved dashboard brief |
| Data analyst | Identify metrics, cohorts and business semantics | Metric dictionary and validation examples |
| Data engineer | Assess sources, adapters, lineage and refresh | Source inventory and data contracts |
| Architect | Define boundaries, query path, storage and failure modes | ADR/architecture decision |
| UX/frontend engineer | Layout, visual encodings, accessibility and states | Reviewed dashboard UI |
| Backend engineer | Authorization, query API, caching and refresh endpoints | Tested service implementation |
| Security reviewer | Review permissions, privacy, tenancy and sharing | Threat review and findings |
| Independent verifier | Reconcile numbers and execute tests independently | Evidence-backed acceptance report |

The coordinator sequences discovery and decisions before parallel implementation. Parallel work is allowed only with disjoint file ownership and agreed contracts. The builder cannot approve its own work.

## 11. Implementation sequence for a future agent

### P0 — Inspect and decide
- Inspect the target repository, stack, design system, auth model, existing dashboards, data contracts and observability.
- Load only relevant skills from the capability map: technology-stack-discovery, application-platform-architecture, backend/frontend, security, testing, performance and relevant domain skills.
- Confirm dashboard brief, data classifications and owner approvals.
- Produce a gap report; do not install dependencies or connect accounts during discovery.

### P1 — Define contracts
- Create source inventory and adapter interface.
- Define metric dictionary, semantic layer contract and lineage metadata.
- Define freshness, storage, authorization and error-state contracts.
- Add an ADR for material architecture decisions.
- Add synthetic fixtures with no real customer data.

### P2 — Build one vertical slice
- Select one low-risk source and a small set of approved metrics.
- Implement read-only adapter, validated query path, authorization and visible freshness.
- Build one dashboard view using the existing design system.
- Add unit, contract, integration, accessibility and permission tests.

### P3 — Validate independently
- Reconcile dashboard values with source-of-truth queries or approved reports.
- Test missing, delayed, duplicated, partial and malformed source data.
- Test tenant isolation, revoked access, exports, stale snapshots and prompt injection through untrusted data.
- Run performance/load tests against an agreed workload and cost ceiling.
- Have an independent reviewer verify the implementation and evidence.

### P4 — Expand source and audience coverage
- Add connectors one at a time using the same contracts.
- Add scheduled refresh only after freshness requirements and cost are measured.
- Add role-specific views and sharing only after authorization tests.
- Consider AI Q&A only after metric semantics and access enforcement are proven.

### P5 — Operate and improve
- Monitor source health, refresh lag, query latency, error rate, data reconciliation drift, usage and cost.
- Review metric usefulness with dashboard users.
- Remove unused charts and metrics.
- Version metric changes and maintain a rollback path for adapter/schema changes.

## 12. Failure handling and rollback

- Source unavailable: preserve last known good data, mark stale, expose source failure and alert the owner.
- Schema drift: quarantine incompatible records, fail closed for affected metrics and request contract update.
- Reconciliation mismatch: mark affected values untrusted, disable consequential exports/actions and investigate.
- Permission failure: deny access; never fall back to a broader service identity.
- Refresh overload/cost spike: pause or reduce refresh frequency under an approved policy; do not silently increase spend.
- Bad metric release: restore the previous metric definition/version and identify affected snapshots.
- Data exposure: revoke affected access/credentials, preserve audit evidence and follow incident response.
- Failed deployment: roll back application/adapter version independently from data deletion; preserve data unless an approved deletion procedure requires otherwise.

## 13. Evaluation and acceptance criteria

A dashboard is accepted only when all applicable criteria have evidence:

- [ ] Owner-approved purpose, audience, decisions and non-goals.
- [ ] Every metric has an approved definition, owner, unit, time semantics and source lineage.
- [ ] Displayed values reconcile against an authoritative source within declared tolerance.
- [ ] Freshness status and last-updated time are visible; stale data cannot masquerade as current.
- [ ] Source adapters have schema/contract tests, timeout, retry, pagination and partial-failure behavior.
- [ ] Authentication, tenant isolation, row/column access, export and revocation tests pass.
- [ ] Accessibility, responsive layout, localization and design-system checks pass.
- [ ] Performance and query/refresh cost meet declared budgets.
- [ ] Logs and audit trails exclude credentials and raw sensitive data.
- [ ] Independent review and verifier evidence are recorded in the canonical task.
- [ ] Rollback and incident procedures are documented.

Measure outcomes rather than chart count:
- decision latency and task completion time;
- metric reconciliation error and freshness SLO attainment;
- dashboard adoption and useful-view frequency;
- query latency, source failures and refresh cost;
- access-denial correctness and data incidents;
- unused metric/chart ratio and user-reported decision usefulness.

## 14. Future implementation roadmap

| Phase | Deliverable | Status |
|---|---|---|
| D0 | This provider-neutral engineering guide | Documented in this PR |
| D1 | Reusable dashboard brief, source inventory, metric dictionary and ADR templates | Proposed |
| D2 | Optional dashboard capability pack with skill routing and schema validation | Proposed; only after catalog/installer audit |
| D3 | Generic read-only source adapter contract and synthetic conformance fixtures | Proposed |
| D4 | First target-application vertical slice using its existing stack and auth | Target-project implementation |
| D5 | Governed refresh, snapshot, lineage and reconciliation runtime | Future runtime work |
| D6 | Optional natural-language dashboard Q&A with semantic and authorization controls | Future runtime work |
| D7 | Operational monitoring, cost controls, user feedback and evaluation | Future runtime work |

Do not add a generic dashboard framework, warehouse, scheduler, connector registry, semantic database or AI chat service to this repository until a concrete pilot demonstrates a reusable need. Runtime services belong in their owning application/AI Hub repository; this repository distributes contracts and implementation guidance.

## 15. Third-party tooling and installation decision

The transcript demonstrates Claude Dashboards, Claude connectors, warehouse connections and AI-powered Artifacts. It does not provide a source repository, package name, version, license or independently testable installer for a reusable dashboard skill. Therefore:

- Do not install or vendor Claude Dashboard functionality into this template.
- Do not add a Claude-only dashboard skill as a mandatory dependency.
- Do not infer that a connector is available merely because a provider's UI exposes it.
- Re-evaluate official connectors and libraries per target project, checking license, maintenance, security, data residency, compatibility and cost.
- Prefer the target's existing charting, query, auth and design-system libraries over adding another stack.

This is a cross-cutting engineering capability, not a programming-language specialization. Language support should be routed by the target stack using the existing technology capability map; no language catalog changes are justified by this transcript alone.

## 16. Implementation-agent instruction

When asked to build a dashboard, follow this order:

**INSPECT → INTERVIEW → CLASSIFY DATA → DEFINE METRICS → DESIGN → IMPLEMENT ONE SLICE → RECONCILE → REVIEW → OPERATE.**

Do not generate charts before the brief and metric dictionary are approved. Do not connect accounts or expand sharing without explicit permission. Do not claim a metric is correct because the chart renders. Completion requires reproducible lineage, reconciliation, authorization tests, freshness evidence and independent review.

**Current status: documented only. No dashboard runtime, connector, skill installation, provider integration, or target application change has been performed by this PR.**
