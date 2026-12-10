---
paths:
  - "hub/**"
---

# Hub server rules

- Stack is fixed by user decision: Node 22.12+, strict TypeScript 7, Fastify 5, PostgreSQL 16 via `pg`, Zod 4, Jest 30 with `@swc/jest`, Biome 2, pnpm 10 via `corepack pnpm@10.28.0`. Do not add dependencies or swap tools without asking.
- Contracts come from the kit (`registry/*.json`, vendored under `hub/src/contracts/`). Never redefine them in TypeScript; run `node scripts/check-contracts.mjs` after touching them.
- Migrations are ordered and checksummed. Add a new migration; never edit a shipped one.
- Every write is audited in the same transaction. Status only changes through state-machine actions.
- Credentials never travel in job envelopes or environment variables that steps inherit. Tokens are read from files.
- Production start stays refused until an OIDC authenticator exists (waits on H0-03). Do not add a bypass.
- Before a PR: `corepack pnpm@10.28.0 run lint`, `run type-check`, `exec tsc -p tsconfig.test.json --noEmit`, `test`, `run build`. Update the tables in `hub/README.md` when behavior changes.
