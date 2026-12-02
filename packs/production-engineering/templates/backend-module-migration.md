# Backend module migration record

Copy this file into the target project's migration documentation for each Express module. Do not fill unknown fields by guessing.

## Module identity

- Module / feature:
- Legacy source paths:
- Target feature path:
- Owner:
- Status: inventory | planned | implementing | validating | migrated | blocked
- Base commit:
- Related tickets / PRs:

## 1. Legacy inventory

| Concern | Source path / symbol | Findings |
|---|---|---|
| Routes and HTTP methods | | |
| Controllers / handlers | | |
| Services / helpers | | |
| Models / schemas | | |
| Middleware / guards | | |
| Database queries / transactions | | |
| External services / events | | |
| Tests / fixtures | | |

## 2. Existing behavior contract

For each route or operation, record:

- Method and path:
- Authentication:
- Authorization / ownership:
- Path, query, and body validation:
- Success status and response shape:
- Error status and response shape:
- Side effects:
- Pagination/filter/sort behavior:
- Compatibility constraints:
- Regression test or reproducible evidence:

## 3. Business rules

Separate facts from hypotheses.

| Rule ID | Rule | Evidence in legacy source / test | Confidence | Confirmed by owner? |
|---|---|---|---|---|
| BR-01 | | | confirmed / inferred / unknown | yes / no |

Record state transitions, time semantics, money/rounding rules, tenant boundaries, and concurrency assumptions where relevant.

## 4. Target design

- Feature boundary:
- Domain entities:
- Value objects:
- Invariants / policies:
- Use cases:
- Application ports:
- Infrastructure adapters:
- Hono routes:
- OpenAPI operations:
- Authorization policy:
- Transaction boundary:
- Database constraints / locking:
- ADRs required:

## 5. Dependency direction check

- [ ] Domain imports no HTTP framework or ORM.
- [ ] Application imports no Hono/Express request/response types.
- [ ] Use cases depend on ports, not concrete repositories.
- [ ] Infrastructure implements the ports.
- [ ] Routes translate HTTP and call use cases.
- [ ] Composition root wires concrete dependencies.

## 6. Test plan and evidence

| Test layer | Scenarios | Command | Result / evidence |
|---|---|---|---|
| Domain unit | | | |
| Use-case unit | | | |
| Repository integration | | | |
| Hono HTTP | | | |
| OpenAPI / contract | | | |
| Legacy regression | | | |
| Concurrency / transaction | | | |

## 7. Migration and rollback

- Compatibility strategy (parallel route, adapter, cutover, etc.):
- Data migration required:
- Backfill required:
- Rollback trigger:
- Rollback procedure:
- Observability / metrics:
- Risks and mitigations:

## 8. Acceptance

- [ ] Existing supported behavior captured.
- [ ] Business rules confirmed or explicitly left unknown.
- [ ] Acceptance criteria pass.
- [ ] Required tests pass with recorded exit codes.
- [ ] Independent review completed.
- [ ] OpenAPI and business docs updated.
- [ ] Rollback/cutover plan reviewed.
- [ ] Module marked migrated by the project owner.

## Remaining unknowns

List unanswered questions and the person or source needed to resolve each one.
