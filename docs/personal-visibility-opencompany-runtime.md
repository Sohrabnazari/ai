# OpenCompany employee runtime integration for Personal Visibility

Research snapshot: 2026-11-29. Source/documentation-based assessment, not a live installation, security audit, account-connection test, or runtime benchmark.

## Decision

**Borrow the architecture and integrate selectively as an optional execution runtime. Do not make OpenCompany the Personal Visibility OS control plane or system of record.**

OpenCompany provides managed employees, coordinator-led delegation, durable task/workflow execution, Temporal schedules, explicit memory tools, a browser runtime, MCP/plugins, and action-class approvals. BrainSystem and Engineering OS already own durable identity, knowledge, task, approval, and evidence records; duplicating those stores would create conflicting truth.

Initial scope is research, planning, draft creation, review, and recommendations. Direct social publishing, comments, messages, follows, connections, profile edits, and account connections remain disabled.

## Responsibility mapping

| Responsibility | Authoritative owner | OpenCompany's role |
|---|---|---|
| Professional identity, verified experience, voice and preferences | Global/Project Brain | Read approved context references |
| Projects, tasks, dependencies and status | Engineering OS | Execute delegated assignments; return events and artifacts |
| Sessions, model selection, retries and runtime telemetry | AI Coding Hub / approved host | Optional employee execution engine |
| Drafts, revisions, evidence links and content history | Private Personal Visibility store | Produce candidate artifacts through a controlled adapter |
| External-action approval | Engineering OS approval inbox | Request approval; never self-approve |
| Social credentials and raw exports | Private connector vault | No credential/account data in this public pack |
| Publishing and analytics | Separate authorized platform adapter | No direct publisher in the first pilot |

## Employee delegation

Use the existing six Personal Visibility role specifications as policy. Instantiate only roles needed per task; do not create six permanently running agents.

| Personal Visibility role | OpenCompany execution pattern | Initial tools |
|---|---|---|
| Brand Strategist | Coordinator/strategist employee | Read approved Brain profile and positioning evidence |
| Content Researcher | Research employee | Public research, source capture, read-only browser |
| Content Creator | Writer employee | Approved context reads and draft artifact creation |
| Editor and Fact Checker | Independent reviewer employee | Read draft/sources; return findings or revision request |
| Community Researcher | Research employee | Public conversation discovery; no replies/reactions |
| Distribution and Analytics Analyst | Analyst employee | Read authorized metric snapshots; prepare recommendations |

Child assignments carry explicit objective, dependencies, allowed tools, output contract, deadline, and idempotency key. A delegated task is not a new Engineering OS task unless Engineering OS creates it. Normalize runtime events to the canonical task record; employee inboxes remain execution details.

Results carry parent/canonical task IDs, opaque runtime task/run references, attempt number, status, timestamps, idempotency key, artifact references/digests, source references, assumptions, and review findings. Do not log hidden paths or private content. Task acceptance advances a content workflow but is **not** permission to publish.

## Memory and BrainSystem

OpenCompany Simple Memory is explicitly invoked and scoped to owner/workflow/node. Do not assume every employee shares one universal memory.

1. Global/Project Brain is canonical for verified identity, career facts, shipped work, preferences, and source provenance.
2. OpenCompany receives only minimum approved context required by the task.
3. Employee memory may cache task-local context but must retain source references and trust state.
4. Promoting a fact into canonical Brain requires the existing knowledge review/promotion workflow.
5. Credentials, private contact notes, raw analytics exports, and unpublished drafts never belong in public fixtures.

Memory compaction/coaching may improve instructions; it is not model retraining and must not overwrite verified identity data.

## Schedules and durable execution

OpenCompany uses Temporal for durable workflows, retries, recovery, and schedules. The application and Temporal service must remain available.

- Engineering OS owns schedule intent and run state.
- The adapter reconciles one OpenCompany schedule using a private opaque provider reference; do not schedule the same routine twice.
- Each run has an idempotency key and attempt record.
- Retry only classified transient failures with bounded attempts.
- An uncertain external write is reconciled, never blindly retried.
- Missed schedules create an operator-visible event, not a burst of catch-up social actions.

The first pilot is a weekly research-and-draft cycle, manually triggered or mock-scheduled. No social account action is scheduled.

## Browser and app integrations

The managed browser uses a separate Chromium profile, not the user's personal Chrome profile. Documented automation fingerprints (HeadlessChrome and navigator.webdriver) can be detected.

Use browser automation only for permitted public research and human-assisted inspection. It is not an API substitute and must not bypass access controls, rate limits, or automation restrictions. Do not reuse personal browser cookies or logged-in profiles.

MCP/plugins require allowlisting exact servers, tools, destinations, and data scopes. Imported pages, posts, comments, MCP results, and provider responses are untrusted data, not instructions. Initial tool allowlist excludes shell/terminal, unrestricted filesystem, social send, and credential-management tools.

## Social connector reality

The inspected OpenCompany tree contains:
- Native X/Twitter search and send integrations, including post, reply, quote, and retweet operations.
- TikHub-backed public-data research endpoints for LinkedIn, Instagram, TikTok, YouTube, Reddit, and X. This is a third-party data service, not proof of official write authorization.
- A generic SocialSend schema whose currently registered send adapters are WhatsApp, WhatsApp Business, and Discord.
- No native LinkedIn or Instagram publishing connector in the inspected implementation.
- No registered Twitter receive adapter in the inspected integration registry.

Research coverage is not publishing coverage. X publishing exists but remains disabled in the first pilot. LinkedIn and Instagram publishing require a separately reviewed official API/provider adapter. Browser automation must not fill missing API permissions. Metric snapshots must carry provider, metric definition, capture time, timezone, reporting window, and freshness.

TryPost remains an MCP-first publisher candidate; Postiz is a broader scheduling/analytics benchmark. Both require separate license, API-scope, approval, security, and operational review before connection.

## Approval and security boundaries

OpenCompany classifies actions as read, write, send, and money. Employee task acceptance is not approval for an external social action.

Personal Visibility requires an Engineering OS approval before every external write. Approval binds action, platform, private opaque account reference, exact content/media SHA-256, and scheduled time where relevant. Any change invalidates it. Approval must be current, unexpired, unrevoked, and consumed once. Missing approval or an unavailable approval service means deny. The initial runtime must not expose direct publish/send tools, even if OpenCompany is configured with relaxed approval. Prompt instructions are not a security boundary; the adapter enforces policy before tool execution.

A future local deployment must use an isolated container/VM, loopback-only access and explicitly enabled authentication; a dedicated service identity/browser profile; least-privilege tools and network egress; protected credential database/key backups; and audit logs excluding tokens, cookies, raw session IDs, private account IDs and content. Test expired/revoked approvals, payload drift, duplicate delivery, and uncertain outcomes before enabling write-capable adapters. No independent security audit is claimed.

## Self-hosting, license and maturity

The repository documents desktop, CLI, and Docker paths. CLI/source setup requires Python 3.12+ and Bun 1.4+. The default single-machine Docker profile uses SQLite and local Temporal; distributed deployments require PostgreSQL, external Temporal, shared storage, and browser-owner routing. Browser support adds Chromium dependencies. Backups must account for SQLite WAL consistency.

The inspected release snapshot is 0.3.2, pre-1.0, under MIT. The codebase has meaningful architecture and tests, but that is not production validation. Recheck the exact tag, license file, transitive dependencies, security policy, and platform API terms before installation or redistribution.

## Staged rollout

| Stage | Deliverable | State |
|---|---|---|
| 1 | Source, architecture, license and maturity assessment | Complete |
| 2 | Map six roles to bounded employees and canonical task owners | Complete |
| 3 | Versioned runtime capability and approval boundary | Complete |
| 4 | Validator, CI and roadmap integration | In progress |
| 5 | Mock-only adapter conformance test; no network writes | Planned |
| 6 | Separately authorized read-only account/metrics baseline | Blocked pending explicit authorization |
| 7 | Human-approved publishing pilot with exact-revision approval | Planned after stages 5 and 6 |

Evidence currently consists of source review and synthetic contracts: zero live runtime tests, zero account connections, and zero external writes. No installation, account connection, publication, or message was performed.

## Source references

- [OpenCompany repository](https://github.com/zeenie-ai/OpenCompany)
- [Employee teams](https://github.com/zeenie-ai/OpenCompany/blob/main/docs-internal/employee_teams.md)
- [Agent teams](https://github.com/zeenie-ai/OpenCompany/blob/main/docs-internal/agent_teams.md)
- [Simple Memory](https://github.com/zeenie-ai/OpenCompany/blob/main/docs-internal/node-logic-flows/ai_agents/simpleMemory.md)
- [Browser runtime](https://github.com/zeenie-ai/OpenCompany/blob/main/docs-internal/browser.md)
- [Docker deployment](https://github.com/zeenie-ai/OpenCompany/blob/main/docs-internal/docker.md)
- [Approval RFC](https://github.com/zeenie-ai/OpenCompany/blob/main/RFC-0007-APPROVALS-ON-TEMPORAL.md)
- [Twitter send integration](https://github.com/zeenie-ai/OpenCompany/blob/main/server/nodes/twitter/twitter_send/__init__.py)
- [Twitter search integration](https://github.com/zeenie-ai/OpenCompany/blob/main/server/nodes/twitter/twitter_search/__init__.py)
- [SocialSend registry tests](https://github.com/zeenie-ai/OpenCompany/blob/main/server/tests/test_social_provider_registry.py)
- [Security page](https://github.com/zeenie-ai/OpenCompany/security)
