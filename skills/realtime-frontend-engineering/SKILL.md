---
name: realtime-frontend-engineering
description: Design, implement, review, and test browser real-time features including Server-Sent Events, EventSource lifecycle, React subscriptions, cross-tab messaging, authentication, reconnection, and transport selection. Use when a frontend feature needs server-pushed updates, SSE, browser EventSource, cross-route subscriptions or cross-tab event distribution.
---

# Real-time frontend engineering

Use this skill when a frontend feature needs server-pushed updates, SSE, browser EventSource, cross-route subscriptions, or cross-tab event distribution.

## Read first

1. Read the target project's README and architecture instructions.
2. Inspect its framework, routing, auth/session model, API client, state/cache layer, package manager, test scripts, deployment topology, and existing real-time code.
3. Read `docs/frontend-engineering/realtime-sse.md` from this kit for the complete design and verification contract.
4. Use `docs/frontend-engineering/technology-capability-catalog.md` to classify technologies based on project evidence. Do not assume a listed technology is installed or adopted.
5. Verify browser and framework API support against current documentation for the project's supported versions.

## Required decisions

Before implementation, determine:
- Is the requirement server-to-client only, or genuinely bidirectional?
- Is the connection scoped to a component, feature, SPA, tab, or multiple tabs?
- Is one connection per tab acceptable, or is cross-tab connection sharing a hard requirement?
- Can native EventSource use cookie-based auth, or are custom headers/POST required?
- Are replay, ordering, deduplication, and gap recovery required?
- Does the backend run one instance or multiple instances behind proxies/load balancers?

Do not select a shared-worker, leader-tab, or broker architecture without evidence that the simpler per-SPA/per-tab model is insufficient.

## Non-negotiable rules

- Prefer an app-scoped connection manager/provider for multiple routes in one SPA.
- A route transition in one SPA does not require cross-tab messaging. A full page navigation creates a new JavaScript realm.
- `BroadcastChannel` distributes messages but does not share an EventSource instance or elect a leader. Add explicit leader coordination if using one tab as the stream owner.
- Evaluate `SharedWorker` for a genuinely shared connection across tabs, after verifying browser support and lifecycle constraints.
- Do not propose native `EventSource` in a Service Worker as the default: the Service Worker global does not expose the window EventSource API and its lifecycle is not a durable process.
- Native EventSource does not support arbitrary Authorization headers, custom methods, or request bodies. Never leak bearer tokens in URLs; assess cookie auth or Fetch streaming.
- Close connections and remove listeners on disposal, logout, tenant/account switch, and owner teardown.
- Do not assume auto-reconnect provides durable delivery. Define event IDs, replay retention, deduplication, and gap recovery.
- Validate event payloads at the boundary and preserve tenant/user isolation.
- Reuse the existing backend broker and frontend state/cache abstractions; do not add infrastructure or dependencies without demonstrated need.

## Workflow

1. Inspect and record the current architecture and actual technology versions.
2. Compare SSE, WebSocket, polling, and Fetch streaming against the requirement.
3. Write a concise design decision and acceptance criteria before editing.
4. Implement a small vertical slice with explicit connection ownership.
5. Add lifecycle, authentication, reconnect, duplicate/gap, and user-visible behavior tests.
6. Validate backend framing, authorization, disconnect cleanup, heartbeat, proxy behavior, and multi-instance fan-out where relevant.
7. Run actual project lint, type-check, tests, build, and required E2E checks.
8. Request independent review focused on leaks, race conditions, stale auth, cross-user delivery, and reconnect correctness.
9. Report commands, results, browser/deployment coverage, limitations, and rollback plan.

Never report a specification, mocked test, or locally passing unit test as production implementation or deployment verification.
