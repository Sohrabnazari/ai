# Authentication and authorization engineering

This document is the repository entry point for the installable `authentication-authorization-engineering` skill.

- **Skill:** [`skills/authentication-authorization-engineering/SKILL.md`](../skills/authentication-authorization-engineering/SKILL.md)
- **Full blueprint:** [`skills/authentication-authorization-engineering/references/engineering-blueprint.md`](../skills/authentication-authorization-engineering/references/engineering-blueprint.md)
- **Technology discovery:** [technology capability catalog](frontend-engineering/technology-capability-catalog.md)
- **Shared security baseline:** [core security requirements](../core/instructions/security.md)
- **Related backend guidance:** [Production Engineering capability pack](production-engineering-pack.md)

## Scope

The skill provides reusable guidance for first-party authentication, OAuth 2.0/OIDC, JWT and opaque tokens, refresh-token lifecycle, Redis/session state, scopes, RBAC, ACL, ABAC, ReBAC, HTTP status semantics, browser session security, and service-to-service identity.

It includes framework adapters for pure PHP, Laravel, NestJS, Hono/Bun, Next.js 15, and microservices. Technology coverage is guidance, not proof that a dependency, runtime, or application integration has been tested.

## Install

```bash
npx skills add Sohrabnazari/ai --skill authentication-authorization-engineering -y -a claude-code
```

## Status

Reusable documentation and skill instructions only. No authentication service, token library, Redis integration, framework middleware, application code, or production deployment is implemented by this repository change.
