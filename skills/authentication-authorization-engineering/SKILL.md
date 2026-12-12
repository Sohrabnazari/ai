---
name: authentication-authorization-engineering
description: Design, implement, review, and verify secure authentication and authorization across web applications, APIs, and microservices. Use when a task involves login, OAuth/OIDC, sessions, JWTs, refresh tokens, RBAC/ABAC/ReBAC, API authorization or frontend auth integration.
---
# Authentication and authorization engineering

Use this skill when a task involves login, identity, OAuth/OIDC, sessions, JWTs, refresh tokens, Redis auth state, scopes, RBAC, ACL, ABAC, ReBAC, API authorization, or frontend auth integration.

## Required workflow

1. Inspect the target repository's instructions, architecture/ADRs, routes, identity model, persistence, middleware/guards/policies, frontend session handling, tests, and deployed runtime. Identify existing auth packages and avoid replacing them without evidence.
2. Classify the system: first-party login, delegated OAuth, federated login (OIDC), service-to-service identity, or a combination. Do not call OAuth 2.0 by itself an authentication protocol; use OpenID Connect when identity/login is required.
3. Map trust boundaries and actors: browser/mobile client, BFF/API gateway, authorization server, resource server, internal services, database, Redis, and external identity providers.
4. Write an authorization model before implementation: principal, resource, action, tenant boundary, policy source, token audience, scopes, roles, ownership/relationship checks, and deny behavior.
5. Reuse existing framework-native mechanisms. Select the smallest model that expresses the business rules; do not add a policy engine or microservice without a demonstrated need.
6. Produce a threat model and implementation plan. Identify token theft/replay, CSRF, XSS, brute force, credential stuffing, privilege escalation, IDOR/BOLA, confused deputy, tenant escape, key compromise, and cache-staleness risks.
7. Implement incrementally with tests first where practical. Keep identity verification separate from authorization decisions.
8. Run project-defined formatting, static analysis, tests, build, dependency/security checks, and targeted authorization matrix tests. Obtain an independent read-only security review.
9. Report exact files, commands, exit codes, token/session lifetimes, policy behavior, residual risks, and rollback. Never claim security based only on a passing test.

## Mandatory design rules

- Authentication establishes a principal; authorization evaluates whether that principal may perform an action on a resource in the current context.
- OAuth 2.0 is delegated authorization. Use OIDC for standardized user identity and login claims.
- Prefer Authorization Code + PKCE for browser/mobile public clients. Do not introduce implicit or resource-owner-password grants.
- Prefer server-managed sessions or a Backend-for-Frontend with Secure, HttpOnly, appropriately SameSite cookies for browser applications. Do not store long-lived refresh tokens in localStorage.
- JWT is a token format, not an authentication architecture. Opaque tokens are valid alternatives. Choose based on revocation, interoperability, and operational needs.
- Verify tokens with an explicit algorithm allowlist and trusted keys; validate signature, issuer, audience, expiry, not-before, token type/use, and required claims. Never trust a decoded-but-unverified JWT.
- Keep access tokens short-lived. Refresh tokens must be high entropy, stored as hashes at rest, rotated on use, single-use, revocable, and protected against replay. Reuse detection should revoke the affected token family/session.
- Put only minimal, non-sensitive claims in access tokens. Do not embed secrets, passwords, full profiles, mutable authorization graphs, or large permission lists.
- Treat token scopes as delegated API capabilities, not as a substitute for internal roles, resource policies, ownership, tenant isolation, or business rules.
- Use capability names such as `read:user`, `write:user`, `delete:user`, `read:order`, and `approve:order`. Scopes describe actions/capabilities, not HTTP methods or URLs. GET/POST/PUT/PATCH/DELETE are transport mappings, not the permission vocabulary.
- Enforce authorization server-side at every relevant entry point and again at resource/service boundaries where trust changes. UI hiding is usability only.
- Default deny. Fail closed when identity, tenant, policy, or required authorization evidence is missing or stale.
- Return 401 for missing/invalid/expired authentication; 403 for an authenticated principal lacking permission. Use 404 instead of 403 only when the established product policy intentionally conceals resource existence. Use 400/422 for invalid input, 409 for state conflicts, 429 for rate limits, and 5xx for server failures.
- Redis is ephemeral coordination/cache state, not the canonical user/role/permission database. Store only what the chosen design needs: hashed refresh-token/session records, revocation markers, short-lived OTP/challenge state, rate-limit counters, and rebuildable permission caches. Set TTLs, atomic operations, key namespaces, outage behavior, and invalidation rules.
- Never store passwords or raw refresh tokens in Redis. Never assume Redis is durable or that losing it is harmless without defining the session/revocation consequence.
- Separate human user identity from service identities. Use workload identity or client credentials with narrowly scoped audiences/capabilities for service-to-service calls; do not forward end-user tokens indiscriminately.
- Do not log credentials, bearer tokens, cookies, authorization codes, OTPs, or sensitive claims.

## Authorization model selection

- Scopes: delegated client/token capabilities at an API boundary.
- RBAC: stable job/function permissions grouped into roles.
- ACL: explicit per-resource subject/action grants.
- ABAC: decisions based on subject, resource, action, and environment attributes.
- ReBAC: decisions derived from relationships such as membership, ownership, parent-child or sharing.
- Hybrid: commonly RBAC for broad capabilities plus resource policy/ACL or relationship checks for object-level access. Use ABAC only where attribute rules are material; use ReBAC for relationship-heavy collaboration systems.

Do not conflate a user's role with a token's OAuth scope. A role can grant a set of application permissions; an OAuth client still receives only the scopes it was granted. Evaluate resource ownership and tenant membership at request time when they can change or are object-specific.

## Framework selection guide

- Pure PHP: use maintained, standards-compliant JWT/OIDC libraries and PDO with prepared statements. “Pure PHP” should mean no application framework, not hand-written cryptography or a custom JWT implementation for production.
- Laravel: prefer Laravel authentication guards, Sanctum for first-party SPA/mobile/API token needs, Passport when a full OAuth2 authorization server is actually required, Gates/Policies for authorization, and framework rate limiting. Choose based on the actual client and trust model.
- NestJS: use Passport/guards for authentication, decorators only to declare route metadata, guards/policies for enforcement, and service-level resource checks. Do not let controller metadata become the sole authorization boundary.
- Hono on Bun: use Hono middleware for authentication and shared context, explicit authorization helpers/policies, validated request schemas, and runtime-verified libraries. Do not assume Node-specific packages work under Bun without a compatibility check.
- Next.js 15: prefer a BFF/server-side session boundary where practical. Protect Server Components, Route Handlers, Server Actions, and data access independently; middleware/proxy redirects are not sufficient authorization. Keep secrets and refresh credentials server-side; use CSRF defenses for cookie-authenticated state changes.
- Microservices: validate issuer/audience per service or at a trusted gateway with explicit downstream identity propagation. Define service identity, user delegation, tenant context, deadlines, and failure behavior. Do not trust arbitrary identity headers from clients.

## Required verification matrix

At minimum test:
- missing, malformed, expired, not-yet-valid, wrong-signature, wrong-issuer, wrong-audience, wrong-token-type tokens;
- valid identity with missing scope, wrong role, denied policy, foreign resource owner, and cross-tenant resource identifier;
- revoked session/refresh token, refresh replay, concurrent refresh, logout, logout-all, password reset, disabled user, and role/permission changes;
- CSRF, CORS, cookie flags, XSS exposure assumptions, login throttling, account enumeration, and brute-force controls;
- Redis unavailable, stale permission cache, cache invalidation, TTL expiry, and atomic rate-limit concurrency;
- service-to-service audience mismatch and spoofed identity headers;
- correct HTTP status codes and absence of token/secret leakage in logs and errors.

Tests must include positive and negative cases. A test that merely checks a route is hidden in the UI is not an authorization test.

## Reference

Read [the bundled authentication and authorization blueprint](references/engineering-blueprint.md) for architecture, data ownership, token lifecycle, scope conventions, HTTP semantics, implementation phases, acceptance criteria, and rollback guidance.
