# Real-time frontend engineering: Server-Sent Events

**Status:** reusable engineering specification; no application runtime implementation is included.  
**Audience:** frontend, backend, QA, architecture, and AI implementation agents.  
**Primary use:** applications that need server-to-browser event delivery over HTTP.

## 1. Purpose and scope

Provide a reliable, framework-aware approach to Server-Sent Events (SSE), the browser \`EventSource\` API, and sharing event delivery across application routes or browser tabs.

SSE is a one-way server-to-client transport. It is suitable for notifications, job progress, status changes, dashboards, and event feeds when the browser does not need a persistent bidirectional channel. Use ordinary HTTP requests for client commands and mutations.

This guide covers:
- JavaScript and TypeScript browser clients.
- React integration, route transitions, and application-level connection ownership.
- Cross-tab distribution with \`BroadcastChannel\`, leader coordination, and \`SharedWorker\`.
- Backend stream lifecycle, authorization, fan-out, and infrastructure behavior.
- Reliability, security, accessibility, testing, and operational evidence.

It does not prescribe a specific backend framework, global state library, message broker, or folder structure.

## 2. Decide whether SSE is the right transport

| Requirement | Preferred starting point |
|---|---|
| Server pushes updates; client sends commands through normal HTTP | SSE |
| Both sides need frequent, low-latency messages | Evaluate WebSocket |
| Updates can be delayed and periodic requests are acceptable | Polling or long polling |
| Browser needs a streaming response to a POST or custom request headers | Evaluate Fetch streaming rather than native \`EventSource\` |
| Server pushes a small number of notifications | SSE or existing push infrastructure, based on deployment constraints |

Before implementation, record expected event rate, payload size, number of concurrent clients, delivery guarantees, ordering needs, authorization model, proxy path, and whether multiple tabs must share one connection.

SSE is not a durable message queue. Reconnection can resume from an event ID only if the server retains/replays the relevant events and implements that behavior.

## 3. Browser protocol and API contract

The endpoint must return:
- \`Content-Type: text/event-stream\`
- \`Cache-Control: no-cache\` (and deployment-specific anti-buffering behavior where required)
- An appropriate CORS policy when cross-origin.
- A long-lived response that flushes event frames promptly.

A frame is UTF-8 text with fields such as \`event\`, \`data\`, \`id\`, and \`retry\`, terminated by a blank line. Multiple \`data:\` lines form one data payload separated by newlines. Comments (a line beginning with \`:\`) can be used as heartbeats.

Example:
\`\`\`text
id: 1042
event: order.updated
data: {"orderId":"A-17","status":"ready"}

: heartbeat

\`\`\`

Use stable, documented event names and versioned payload contracts. Validate parsed payloads at the boundary (for example with the project's Zod or equivalent schema layer). Treat malformed, unknown, duplicate, delayed, and out-of-order events explicitly.

Native \`EventSource\`:
- Uses HTTP GET and the browser-managed event-stream parser.
- Reconnects automatically after eligible connection failures; the server can influence retry delay with \`retry:\`.
- Sends \`Last-Event-ID\` on reconnect when an event ID was received.
- Exposes \`readyState\`, \`onopen\`, \`onmessage\`, \`onerror\`, and named events through \`addEventListener\`.
- Does not expose a general request-header option, arbitrary HTTP method, request body, or response status/body inspection.
- Must be closed with \`close()\` when its owner is disposed.

Do not assume that automatic reconnect means events are never lost. Define server replay, deduplication, ordering, and gap recovery requirements separately.

## 4. React and single-page application ownership

For multiple components and routes inside one SPA, the default is one connection manager owned above the route boundary (for example an application provider or a feature-level service). Consumers subscribe to typed events or a stable external store. Do not create an \`EventSource\` in every page component.

A minimal browser-only example:

\`\`\`ts
type OrderUpdated = { orderId: string; status: string };

export function createOrderEventStream(url: string) {
  const source = new EventSource(url, { withCredentials: true });

  return {
    source,
    subscribe(listener: (event: OrderUpdated) => void) {
      const handler = (event: MessageEvent<string>) => {
        try {
          listener(JSON.parse(event.data) as OrderUpdated);
        } catch {
          // Report a schema/parse failure through the app's telemetry boundary.
        }
      };

      source.addEventListener("order.updated", handler);
      return () => source.removeEventListener("order.updated", handler);
    },
    close() {
      source.close();
    },
  };
}
\`\`\`

This is an illustrative boundary, not a production-ready singleton. Production code must validate payloads, surface errors, define owner lifetime, and avoid exposing mutable transport details to every component.

React implementation rules:
1. Create the connection at the narrowest stable owner that covers all consumers.
2. Make setup and cleanup symmetrical. React Strict Mode may mount, clean up, and mount effects again in development; the code must tolerate this.
3. Keep event handlers and subscriptions detachable. Remove listeners and close the stream when the owner is permanently disposed.
4. Avoid module-global singletons by default in SSR applications: a server process can serve many users. Create browser-only instances after hydration or scope them to a client application runtime.
5. If multiple consumers need a consistent snapshot, use a provider/store with a defined subscription contract (for example \`useSyncExternalStore\`) rather than duplicating transport state.
6. Do not copy every event into a global store automatically. Keep only the state needed by consumers and preserve event ordering/identity.
7. Keep server state/cache ownership clear. Apply events to the existing query/cache layer only when cache invalidation or incremental updates are justified by the domain contract.

A route transition within the same SPA preserves the app-level owner. A full document navigation, refresh, or separately loaded page creates a new JavaScript realm and does not share the previous page's in-memory \`EventSource\`.

## 5. Sharing across browser tabs and pages

Choose based on the actual scope:

### Same SPA, different routes
Use one application-scoped connection manager/provider. This is the simplest and preferred case.

### Independent tabs: one connection per tab is acceptable
Create one connection per tab and let the backend fan out efficiently. This is often the safest design because each tab has independent lifecycle and authorization.

### Independent tabs: exactly one shared connection is required
Evaluate a \`SharedWorker\` as the connection owner. The worker can own one stream and distribute messages to connected tabs through \`MessagePort\` objects. Verify browser support, deployment constraints, worker module/CSP rules, authentication, reconnect behavior, and worker lifecycle in the target environment before adopting it.

### BroadcastChannel
\`BroadcastChannel\` is a message transport between same-origin browsing contexts; it does not share a JavaScript object and does not elect a single connection owner.

A leader-tab pattern can use one tab to own \`EventSource\` and publish validated messages over a \`BroadcastChannel\`. It requires an explicit leader-election/lease mechanism, stale-leader recovery, duplicate suppression, tab visibility policy, and cleanup. The Web Locks API may be suitable where supported; otherwise choose and test a deliberate fallback. Never assume that simply opening a channel prevents each tab from creating its own SSE connection.

### Service Worker warning
Do not recommend placing native \`EventSource\` inside a Service Worker as the default solution. The standard Service Worker global does not provide the window \`EventSource\` interface, and service workers are event-driven with browser-controlled lifetimes rather than durable always-on processes. A service worker can participate in other fetch/message designs, but that is a different architecture and must be justified and tested separately.

## 6. Authentication, CORS, and security

- Prefer same-site secure, HttpOnly cookies when compatible with the application's session model. Set \`withCredentials: true\` only when cross-origin credentialed requests are required.
- Native \`EventSource\` cannot attach an arbitrary bearer \`Authorization\` header. Do not put long-lived access tokens in query strings: URLs can leak through logs, history, telemetry, and proxies.
- If bearer headers or POST are mandatory, assess Fetch streaming with an explicit parser and cancellation/retry implementation, or change the auth contract. Do not silently weaken authentication.
- For credentialed cross-origin streams, use an explicit allowed origin and \`Access-Control-Allow-Credentials: true\`; wildcard origins are not valid with credentials.
- Authorize every stream at connection time and enforce tenant/user scope on every emitted event. Do not broadcast sensitive events to all connected clients.
- Validate event payloads, constrain size/rate, avoid HTML injection, and never treat event data as executable instructions.
- Protect against resource exhaustion with connection limits, idle timeouts, backpressure strategy, and per-user/tenant quotas.
- Do not log tokens, session cookies, or sensitive payloads.

## 7. Backend and infrastructure requirements

The backend must:
- Authenticate and authorize before registering a client connection.
- Track each connection and remove it on disconnect, cancellation, timeout, or write failure.
- Send correctly framed events and flush them without unintended buffering.
- Use heartbeats appropriate to the proxy/load-balancer idle timeout.
- Handle backpressure and slow clients without unbounded memory growth.
- Support graceful shutdown and bounded drain behavior.
- Scale fan-out across instances using the application's existing broker/pub-sub mechanism when required; an in-memory client set only reaches clients connected to that process.
- Define event IDs and replay retention if reconnect recovery is a requirement.
- Keep the stream endpoint out of response compression/buffering paths when those interfere with timely delivery; verify actual proxy/CDN behavior.
- Expose connection counts, active duration, reconnects, write failures, dropped clients, lag, and replay/gap metrics without sensitive payloads.

Do not add Redis, Kafka, NATS, or another broker solely because SSE is used. First establish whether the current deployment has multiple instances and whether cross-instance fan-out is required.

## 8. Reliability and lifecycle

Define and test:
- Initial connection failure and browser reconnect.
- Server restart and rolling deployment.
- Network interruption and offline/online transitions.
- Duplicate and replayed events.
- Event ID gaps and stale cursors.
- Authentication expiry and authorization revocation.
- Tab close, route change, app logout, and account switch.
- Slow consumers and server backpressure.
- Proxy/load-balancer idle timeout and graceful server shutdown.

On logout or account/tenant switch, close the old stream and clear user-scoped subscriptions/state before opening a stream for the new identity. A reconnect must not continue using stale authorization context.

## 9. Testing strategy

Use the target project's existing test stack. Avoid introducing a new framework just for SSE.

Minimum coverage:
- Unit tests for frame/payload parsing, schema validation, event routing, deduplication, and gap handling.
- Hook/provider tests for one owner across multiple consumers, listener cleanup, Strict Mode behavior, and route transitions.
- Mocked \`EventSource\` tests for open, named events, errors, reconnect state, and close.
- Cross-tab tests for leader loss, duplicate messages, stale leases, and follower resubscription if a shared-tab design is chosen.
- Backend integration tests for headers, framing, authorization, disconnect cleanup, heartbeat, replay, and multi-instance fan-out where applicable.
- End-to-end tests for the important user journey while the stream reconnects or the server restarts.
- Load tests for expected concurrent connections and slow clients before production rollout.

Use deterministic event fixtures and fake timers only where the test framework supports them. Do not rely on arbitrary sleeps when an observable connection/event condition can be awaited.

## 10. Agent implementation workflow

The implementation agent must:

1. Inspect the application README, architecture, route model, auth/session design, API client, state/cache layer, package scripts, tests, deployment topology, reverse proxy, and existing real-time features.
2. Confirm the requirement: one connection per component, per SPA, per tab, or shared across tabs. Ask only if this changes the architecture and cannot be inferred.
3. Compare SSE with WebSocket, polling, and Fetch streaming using the actual constraints.
4. Write a short design decision covering ownership, event contract, authentication, reconnect/replay, cross-tab strategy, server fan-out, and failure behavior.
5. Assign frontend/backend/test files to non-overlapping work units if parallel agents are used.
6. Implement the smallest compatible slice, reusing existing abstractions and dependencies.
7. Add contract, lifecycle, security, and behavior tests.
8. Run the repository's actual lint, type-check, test, build, and relevant end-to-end commands.
9. Request an independent read-only review of resource leaks, cross-user leakage, race conditions, duplicate delivery, reconnect gaps, and unsupported browser assumptions.
10. Report measured evidence and unresolved limitations. Do not claim production readiness based only on a mocked frontend test.

### Acceptance criteria

- [ ] Transport choice is justified against requirements.
- [ ] Connection ownership matches route/tab scope and is documented.
- [ ] No unintended duplicate streams are created within the intended owner scope.
- [ ] Every listener and connection has deterministic cleanup.
- [ ] Authentication and tenant isolation are enforced.
- [ ] Event schemas, IDs, ordering, and replay expectations are explicit.
- [ ] Reconnect, duplicate, gap, logout, and server-restart cases are handled.
- [ ] Backend disconnect, heartbeat, backpressure, and multi-instance behavior are verified where applicable.
- [ ] Tests cover lifecycle and user-visible behavior.
- [ ] Browser support and deployment proxy behavior are verified for the target environment.
- [ ] Independent review and actual validation results are recorded.

## 11. Implementation phases and evidence

| Phase | Deliverable | Exit evidence |
|---|---|---|
| R0 — Discovery | Current stack, auth, routing, deployment and requirement inventory | Repository evidence and open questions |
| R1 — Design | Transport and ownership decision; event schema; reconnect/security contract | Reviewed design and acceptance criteria |
| R2 — Vertical slice | One authenticated event flow | Frontend/backend integration test |
| R3 — Lifecycle | Shared owner, cleanup, reconnect, replay/gap behavior | Deterministic lifecycle tests |
| R4 — Scale and operations | Proxy, multi-instance fan-out, backpressure, metrics | Deployment/load evidence |
| R5 — Rollout | Feature flag, bounded rollout, rollback plan | Observed production metrics and rollback rehearsal |

Keep documentation/specification completion separate from runtime implementation, tests, verification, and deployment. No phase is complete without its stated evidence.

## 12. Rollback and failure handling

- Keep the feature behind an application-appropriate feature flag where rollout risk warrants it.
- On stream failure, preserve a safe stale/loading state and offer a bounded fallback (for example refetch or polling) only if the product contract allows it.
- Do not silently treat stale data as current.
- Disable the stream path without removing the existing API read path until the new path is verified.
- Revert frontend and backend changes together when the event contract is incompatible.
- Preserve diagnostic metadata while redacting identity credentials and payload secrets.
