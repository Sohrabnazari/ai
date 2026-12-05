# Authentication and authorization engineering blueprint

## Contents

- [Problem and desired outcome](#1-problem-and-desired-outcome)
- [Terms and boundaries](#2-terms-and-boundaries)
- [Architecture and trust boundaries](#3-architecture-and-trust-boundaries)
- [Login and token lifecycle](#4-login-and-token-lifecycle)
- [Authorization model and policy composition](#5-authorization-model-and-policy-composition)
- [Redis and persistence ownership](#6-redis-and-persistence-ownership)
- [HTTP response semantics](#7-http-response-semantics)
- [Framework implementation adapters](#8-framework-implementation-adapters)
- [Agent implementation phases](#9-agent-implementation-phases)
- [Acceptance criteria](#10-acceptance-criteria)
- [Risks and rollback](#11-risks-and-rollback)
- [Reusable agent output](#12-reusable-agent-output)

**Status:** reusable design and implementation specification for future project agents. It is not an implemented auth service, a production-ready code sample, or a claim that any framework/runtime integration has been tested.

## 1. Problem and desired outcome

Authentication examples often combine login, token creation, role checks, resource ownership, and client-side storage in one route or JWT payload. This blurs trust boundaries and creates predictable failure modes: IDOR/BOLA, stale privileges, refresh-token replay, weak revocation, insecure browser storage, tenant escape, and incorrect HTTP responses.

The target outcome is a framework-appropriate, auditable identity and authorization system with explicit policy ownership, short-lived credentials, revocation semantics, consistent error behavior, and automated negative tests.

## 2. Terms and boundaries

| Concept | Responsibility | Does not replace |
|---|---|---|
| Authentication | Establishes a verified principal/session | Authorization |
| OAuth 2.0 | Delegated authorization for a client to access a resource | User authentication by itself |
| OpenID Connect | Identity layer on top of OAuth 2.0 | Application resource policies |
| Access token | Presents bounded authorization to a resource server | Current object/tenant policy checks |
| Refresh token | Obtains a new access token/session credential | API access credential |
| Scope | Capability delegated to a client/token | Roles, ownership, ACL or ABAC |
| RBAC | Maps roles to application permissions | Per-object ownership |
| ACL | Grants subject/action access to specific objects | Broad job-function model |
| ABAC | Evaluates subject/resource/action/environment attributes | Relationship graph |
| ReBAC | Evaluates relationships between subjects and resources | Identity proof |

A login/password flow that issues a first-party JWT is not automatically OAuth 2.0. If third-party clients need delegated access, implement a standards-based authorization server or use a mature provider rather than inventing an OAuth-like protocol.

## 3. Architecture and trust boundaries

A typical web system contains:
- **Client:** browser, mobile app, CLI, or service.
- **BFF/API gateway:** optional server-side boundary for browser sessions and API routing.
- **Identity/authentication component:** validates credentials or federated identity and creates sessions.
- **Authorization component:** evaluates scopes, roles, policies, resource ownership, and tenant context.
- **Resource services:** own domain data and enforce relevant object-level rules.
- **Database:** canonical users, credential hashes, role/permission definitions, grants, sessions/refresh-token family metadata, and audit records according to retention policy.
- **Redis:** ephemeral session lookup/cache, revocation markers, OTP challenges, rate limits, and rebuildable permission cache.
- **Key management:** signing keys and rotation metadata, isolated from source code and logs.

Keep auth as a module or bounded service until independent scaling, ownership, compliance, deployment, or threat isolation justifies a separate service. A gateway check does not remove the need for resource services to validate trusted identity context and object-level access.

## 4. Login and token lifecycle

### First-party username/password

1. Validate request shape and normalize the username consistently.
2. Apply IP and account-based throttling; avoid account enumeration through distinguishable responses.
3. Load the user by a unique normalized identifier and verify a modern password hash with a library/framework-supported API.
4. Check account state (disabled, locked, verified, password reset required) and any required MFA.
5. Create a session record with an opaque session ID or refresh-token family ID.
6. Issue a short-lived access credential with minimal claims, or use an opaque access token when central introspection/revocation is preferable.
7. Deliver browser credentials through Secure, HttpOnly cookies when using a BFF/session design. Define CSRF protections and SameSite behavior. Mobile clients use platform secure storage.

Never generate password hashes at request time as static demo fixtures, store plaintext passwords, or implement cryptographic primitives manually.

### Access-token claims

A JWT access token commonly needs:
- `iss`: trusted issuer;
- `sub`: stable principal identifier;
- `aud`: intended resource server/API;
- `exp`, `iat`, optionally `nbf`;
- `jti`: unique token identifier when revocation/audit needs it;
- `scope`: granted scope string/claim format agreed by issuer and resource server;
- optional `sid` or session-family reference.

Claim format is an interoperability contract. OAuth deployments commonly represent scopes as a space-delimited string; an internal JWT may use an array if all producers/consumers agree. Do not assume one format universally.

Do not put password hashes, secrets, refresh tokens, full user profiles, mutable resource ACLs, or large role/permission graphs into a token. Signed JWT contents are readable unless separately encrypted.

### JWT verification

- Pin an explicit algorithm allowlist; reject `none` and unexpected algorithms.
- Resolve keys only from configured/trusted key sources (for example, a pinned JWKS issuer); support controlled key rotation and `kid` validation.
- Validate signature, issuer, audience, expiry, not-before, token type/use, and required claims.
- Use a small clock-skew allowance only when justified.
- Reject malformed claim types and ambiguous subject/audience values.
- Never authorize from an unverified decode.
- Do not treat JWT as encrypted data.

### Refresh-token lifecycle

Recommended default:
- High-entropy opaque refresh token; store only a cryptographic hash server-side.
- Persist family/session ID, user ID, client/device context where appropriate, created/last-used/expiry/revocation timestamps, and rotation linkage.
- On refresh, atomically consume the presented token and issue exactly one replacement.
- If a consumed token is reused, revoke the token family/session and require reauthentication.
- Revoke on logout, password reset, account disablement, suspected compromise, or explicit administrative action.
- Define idle and absolute session lifetime, concurrent refresh behavior, and device/session management.
- Never accept a refresh token at normal resource endpoints.

Do not rely on a signed, self-contained refresh JWT alone if the system requires rotation, replay detection, per-device logout, or immediate revocation.

## 5. Authorization model and policy composition

Use a staged decision:

1. **Authenticate:** is there a valid principal and session/token?
2. **Validate audience/client:** was this credential issued for this API and client context?
3. **Scope gate:** is the requested API capability within the token's delegated grant?
4. **Application permission:** does the principal's role/permission set allow the action?
5. **Context/resource policy:** does tenant membership, ownership, ACL, ABAC, or ReBAC allow this exact operation?
6. **Domain invariant:** is the operation valid in the current business state?

The exact ordering may vary by architecture, but all applicable gates must be enforced before sensitive data is returned or mutated. Use deny-by-default and avoid returning data before authorization completes.

### Scope naming convention

Use `verb:resource` for stable capabilities, for example:

```text
read:user
write:user
delete:user
read:order
write:order
approve:order
refund:order
read:report
```

Rules:
- Use business capabilities, not raw HTTP verbs (`GET`, `POST`) or route strings.
- GET often maps to `read:resource`; POST/PUT/PATCH often map to `write:resource`; DELETE often maps to `delete:resource`. This is a convention, not a law.
- Non-CRUD actions use explicit capabilities such as `approve:order`, `refund:payment`, `publish:article`.
- A scope may cover multiple routes, but each route must declare the capability it requires.
- Avoid generic `admin` as the only authorization rule. Administrative privileges should be explicit and auditable.
- Wildcards require deliberate semantics and tests; never silently interpret `*` as universal access.
- A client can request scopes, but the authorization server issues only the scopes allowed by client registration, user consent, policy, and resource audience.

### RBAC + resource policy

A pragmatic baseline for many applications:
- DB owns roles, permissions, role-permission mappings, user-role assignments, tenant membership, and resource ownership.
- Roles are coarse job/function groupings such as `support-agent`, `finance-approver`, `workspace-admin`.
- Permission names describe application actions, not route names.
- Resource policies verify ownership, tenant boundary, state, and explicit grants.
- Use a policy/Gate abstraction so controllers do not duplicate rules.

Do not copy every role or permission into long-lived JWTs unless the system explicitly accepts stale authorization until token expiry. For sensitive systems, resolve current policy from the DB/cache or use short token lifetimes plus a reliable invalidation/revocation design.

### ACL, ABAC, ReBAC

- **ACL:** store subject/resource/action grants where per-object sharing is a first-class feature.
- **ABAC:** evaluate a small, documented policy using trusted attributes; never trust client-supplied department, tenant, ownership, clearance, or environment claims without verification.
- **ReBAC:** model relations such as user-member-of-team, team-owns-project, user-editor-of-document. Add graph engines only when relationship complexity justifies the operational cost.
- **Hybrid:** RBAC plus ownership/tenant checks is often enough; add ACL/ABAC/ReBAC for concrete requirements.

## 6. Redis and persistence ownership

| Data | Canonical owner | Redis use |
|---|---|---|
| User profile and password hash | Database/identity store | Optional short-lived profile cache; never credentials |
| Roles and permissions | Database/policy store | Rebuildable cache with version/invalidation |
| Resource ownership/ACL | Domain database/policy store | Optional cache; verify freshness for sensitive writes |
| Refresh-token hash/family state | Durable session store (DB or deliberate durable store) | Fast lookup/cache or ephemeral session implementation only when loss semantics are accepted |
| Access-token revocation by `jti` | Revocation/session authority | TTL marker until token expiry |
| OTP/challenge state | Auth flow store | Short TTL, attempt counter, atomic consume |
| Rate-limit counters | Rate-limit subsystem | Atomic increment/expiry or Lua/scripted operation |
| Login/session metadata | Session store/audit system | Short-lived operational cache |

Redis is not automatically the best or only refresh-token database. If Redis persistence/replication/backup is not sufficient for required session durability, store refresh-token hashes and rotation state in the primary database and use Redis only as an accelerator. Define what happens if Redis is unavailable: fail closed for security-sensitive revocation/rate-limit checks, or use an explicitly approved degraded mode with documented risk. Do not silently bypass checks.

Use namespaced keys, TTLs, bounded cardinality, atomic consume/rotate, and versioned cache keys. Avoid raw token values in key names where they may appear in diagnostics; use a keyed hash/HMAC or opaque ID.

## 7. HTTP response semantics

| Status | Meaning | Typical auth/API use |
|---|---|---|
| 200 | OK | Successful read/action with response |
| 201 | Created | Resource successfully created |
| 204 | No Content | Successful action without body |
| 400 | Bad Request | Malformed request, invalid syntax |
| 401 | Unauthorized | Missing, malformed, expired, invalid authentication |
| 403 | Forbidden | Authenticated principal lacks required permission |
| 404 | Not Found | Missing resource, or intentional existence concealment policy |
| 409 | Conflict | State conflict or replayed transition conflict |
| 422 | Unprocessable Content | Well-formed request failing semantic validation |
| 429 | Too Many Requests | Rate limit or throttling |
| 500/503 | Server/Service unavailable | Unexpected failure or dependency unavailable |

Do not return 403 for invalid credentials. Do not return 401 for a valid principal who simply lacks permission. Do not reveal whether a username exists during login. Use a consistent error envelope and avoid leaking policy internals or secrets.

## 8. Framework implementation adapters

| Stack | Preferred mechanisms | Avoid |
|---|---|---|
| Pure PHP | Composer libraries with active maintenance; PDO prepared statements; explicit middleware/bootstrap boundary; password_hash/password_verify | Hand-written production crypto/JWT, dynamic SQL, custom OAuth server |
| Laravel | Guards; Sanctum for first-party SPA/mobile/API tokens; Passport only for OAuth2 server needs; Gates/Policies; throttling | Passport by default for every API; role-only checks for object ownership |
| NestJS | Passport strategy; AuthGuard; Reflector metadata for declarative requirements; policy/authorization guard; service-level resource checks | Treating route decorators as enforcement without guard; blindly trusting role claims |
| Hono + Bun | Hono middleware; typed request context; schema validation; centralized policy functions; runtime-tested token/Redis clients | Assuming Express middleware or Node-only dependencies are Bun-compatible |
| Next.js 15 | Server-side session/BFF; Route Handler and Server Action checks; data-access authorization; secure cookies; CSRF protection | localStorage refresh tokens; relying only on middleware/redirects/client context |
| Microservices | issuer/audience validation; workload identity; explicit delegation; tenant context; service-specific authorization | trusting caller-supplied identity headers or forwarding broad user tokens |

Choose Laravel Sanctum vs Passport only after determining whether the system needs first-party SPA/mobile token/session support or a standards-based OAuth2 authorization server. JWT is not automatically required by either choice.

## 9. Agent implementation phases

### Phase A — discovery and threat model
- Inventory auth entry points, token/session mechanisms, data ownership, middleware/guards/policies, framework versions, deployment trust boundaries, and external identity providers.
- Document existing behavior and compatibility constraints.
- Create a threat model and data-flow diagram.
- Decide whether to extend existing auth or migrate; record why.

### Phase B — domain and contract design
- Define principal, client, tenant, resource, action, role, permission, scope, session, refresh-token family, and audit event contracts.
- Define token issuer/audience/claims/algorithms/key rotation.
- Define authorization policy composition and status/error contract.
- Define Redis/database ownership, TTL, atomicity, invalidation, and outage semantics.

### Phase C — implementation
- Implement credential validation and secure password hashing using maintained platform APIs.
- Add session/refresh lifecycle with rotation and revocation.
- Add JWT/opaque-token validation and strict claims checks.
- Add scope declaration plus RBAC and resource-level policy enforcement.
- Add client integration with secure storage/cookies and CSRF controls.
- Add rate limiting, audit events, and safe logging.

### Phase D — verification
- Add unit tests for token verification and policy decisions.
- Add integration tests for login, refresh, rotation, replay, logout, and permission changes.
- Add negative tests for IDOR/BOLA, tenant isolation, missing scopes, stale caches, and service identity spoofing.
- Run static analysis, dependency audit, lint, type checks, build, and full tests.
- Have an independent reviewer inspect auth boundaries and test coverage.

### Phase E — rollout and recovery
- Use feature flags or staged rollout where migration risk warrants it.
- Define signing-key rotation and rollback procedures before enabling new token format.
- Revoke compromised sessions and rotate keys under a documented incident process.
- Preserve compatibility during token/session migration; do not accept both weak and strong formats indefinitely.
- Monitor auth failures, refresh replay, throttling, policy denials, cache errors, and service dependency failures without logging credentials.

## 10. Acceptance criteria

A future implementation is accepted only when:
- [ ] Existing auth implementation and project constraints were inspected; no duplicate auth system was introduced.
- [ ] Authentication and authorization responsibilities are distinct and documented.
- [ ] Correct OAuth/OIDC/session model is selected for the actual clients.
- [ ] Token validation enforces signature/algorithm, issuer, audience, expiry, token type, and required claims.
- [ ] Access credentials are short-lived and contain minimal claims.
- [ ] Refresh rotation is atomic, replay-detecting, revocable, and tested under concurrency.
- [ ] Redis/database ownership, TTLs, cache invalidation, and outage behavior are documented.
- [ ] Scope vocabulary uses capabilities; scopes are not confused with roles or object-level policy.
- [ ] Server-side authorization covers endpoint, service, object, and tenant boundaries.
- [ ] 401/403/404/409/422/429 behavior is consistent and tested.
- [ ] Browser credentials use an approved secure storage/session design and CSRF protections.
- [ ] Audit/logging redacts credentials and sensitive claims.
- [ ] Negative tests cover privilege escalation, IDOR/BOLA, tenant escape, token replay, and stale permissions.
- [ ] Independent security review is complete; unresolved risks are reported.
- [ ] Rollback and key/session recovery steps are documented.

## 11. Risks and rollback

| Risk | Mitigation / rollback |
|---|---|
| Token format migration locks out users | Version tokens, support a bounded migration window, keep tested rollback path |
| Signing-key compromise | Rotate/revoke keys, invalidate affected sessions, audit issuer/key use |
| Refresh-token replay | Revoke token family and require reauthentication |
| Stale role/permission cache | Versioned invalidation; short TTL; bypass cache only through safe authoritative lookup |
| Redis outage | Follow documented fail-closed/degraded policy; never skip revocation or rate limiting silently |
| Tenant/resource authorization regression | Keep negative cross-tenant/foreign-owner tests; disable affected route/feature if policy cannot be proven |
| Framework/library incompatibility | Runtime compatibility spike before adoption; retain known-good dependency path |

## 12. Reusable agent output

Every auth-related task plan should include:
1. Existing-state inventory and evidence.
2. Trust-boundary and data-flow diagram.
3. Threat model and non-goals.
4. Selected auth/session/token model with alternatives rejected.
5. Authorization matrix: principal × action × resource × tenant × expected result.
6. Schema/API changes and data migration/rollback plan.
7. Framework-specific implementation tasks and file ownership.
8. Test matrix and exact commands.
9. Independent security review checklist.
10. Deployment/rotation/revocation/incident runbook.
11. Evidence report separating implemented, tested, independently reviewed, and deployed states.
