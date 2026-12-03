# Backend stack profile

Fill this file from repository evidence before planning backend work. Do not copy candidate values into the profile as if they were adopted. Link to source files, ADRs, CI runs, and exact commands.

## Project and ownership
- Project/repository:
- Backend application(s):
- Product/domain:
- Product/technical/operations owners:
- Data classification and compliance constraints:
- Existing architecture and relevant ADRs:

## Language and runtime
- Language(s):
- Runtime family (Node.js / Bun / other) and exact version:
- Runtime support status / release channel and source:
- Runtime version evidence (.nvmrc, .node-version, bunfig, package.json, CI, Docker):
- Runtime-sensitive dependency compatibility evidence (tested versions, commands, environment):
- TypeScript/compiler version and strictness:
- Module system (ESM/CommonJS):
- Package manager and lockfile:
- Install/build/dev/start commands:

## Framework and API
- Framework and exact version:
- HTTP adapter (Express/Fastify/other):
- Application shape (single app / Nest monorepo / multiple deployables):
- Feature modules and ownership boundaries:
- Validation strategy:
- Authentication/session strategy:
- Authorization model:
- API style and OpenAPI/contract location:
- Request IDs, error format, pagination conventions:

## Persistence and data
- Database engine/version:
- Driver:
- ORM/query layer:
- Migration tool (single owner):
- Migration directory/config/history table:
- Migration command and deployment job:
- Migration runner runtime/version and documented minimum prerequisites:
- Migration authority is exclusive for this schema (Drizzle Kit / node-pg-migrate / other):
- Transaction/isolation assumptions:
- Backup/restore owner and retention:
- Schema compatibility/rollback policy:

## Redis and asynchronous work
- Redis client and version:
- Redis purposes (cache / session / rate limit / queue / lock):
- Key namespace and TTL policy:
- Cache invalidation strategy:
- Rate-limit storage and tracker identity:
- Queue/broker and retry/dead-letter policy:
- Idempotency and deduplication rules:

## Service communication
- Services actually deployed:
- HTTP/gRPC/ConnectRPC/message-broker contracts:
- RPC model (Hono typed HTTP client / gRPC-Protobuf / ConnectRPC / REST / messaging):
- Protobuf source and compatibility policy:
- TLS/mTLS mode:
- Certificate/secret source:
- Timeout/deadline/retry policy:
- Health-check protocol:

## Observability and operations
- Logger and structured log format:
- Correlation/request ID propagation:
- Sentry or other error tracking:
- Prometheus client and metrics endpoint:
- OpenTelemetry/tracing:
- Dashboard/alerting:
- Liveness endpoint:
- Readiness endpoint and required dependencies:
- Graceful shutdown timeout:
- Log/trace/metric retention and redaction:

## Testing and quality
- Unit test runner:
- Integration/E2E tools:
- PostgreSQL/Redis test strategy:
- Migration test strategy:
- Concurrency/idempotency test coverage:
- Lint/typecheck/build/test commands:
- Security/dependency scanning:
- CI workflow and latest verified run:

## Containers and deployment
- Docker base image and exact application runtime/version (Node.js / Bun / other):
- Alpine/musl and native dependency compatibility evidence:
- Multi-stage build:
- Runtime user:
- Health check:
- Exposed ports and private networks:
- Migration-before-rollout sequence:
- Secret injection:
- Deployment/rollback method:

## Evidence ledger

| Item | State (detected/declared/used/configured/tested/runtime-verified/candidate/unknown) | Evidence path/command | Version | Open questions |
|---|---|---|---|---|
| Node.js | | | | |
| Bun | | | | |
| Hono | | | | |
| TypeScript | | | | |
| NestJS | | | | |
| PostgreSQL | | | | |
| Drizzle | | | | |
| Migration tool and runner runtime | | | | |
| Redis | | | | |
| Rate limiting | | | | |
| Hono typed RPC / gRPC / ConnectRPC / TLS | | | | |
| Winston | | | | |
| Sentry | | | | |
| Prometheus | | | | |
| OpenTelemetry | | | | |
| Terminus | | | | |
| Docker | | | | |
| CI | | | | |

## Decisions and constraints
- Adopted technologies and reasons:
- Evaluated but rejected technologies and reasons:
- Compatibility constraints:
- Security/licensing risks:
- Human approvals required:
- Rollback and recovery notes:
- Last reviewed date:
