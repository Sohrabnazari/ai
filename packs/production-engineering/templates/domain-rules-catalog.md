# Domain rules catalog

Use this template to document business rules discovered in source code, tests, product documentation, or owner decisions. Never label an assumption as an existing rule.

## Evidence labels

- **Confirmed:** directly supported by source code, a test, an API contract, or an explicit owner decision.
- **Inferred:** likely behavior, but evidence is incomplete.
- **Unknown:** not yet investigated.
- **Proposed:** a new rule awaiting explicit product/owner approval.

## Domain glossary

| Term | Meaning in this system | Evidence / owner |
|---|---|---|
| Reservation | | |
| Resource | | |
| Availability | | |
| Customer / owner | | |
| Staff / administrator | | |

## Candidate reservation rules

These are prompts to verify, not defaults to implement.

| ID | Rule to investigate | Evidence | Status |
|---|---|---|---|
| RES-01 | Start time must precede end time | | Unknown |
| RES-02 | Define interval boundary semantics (for example, half-open `[start, end)`) | | Unknown |
| RES-03 | Define which statuses block availability | | Unknown |
| RES-04 | Define who can view, create, cancel, or reschedule | | Unknown |
| RES-05 | Define legal state transitions | | Unknown |
| RES-06 | Define resource capacity, buffers, and recurring booking behavior | | Unknown |
| RES-07 | Define timezone and daylight-saving behavior | | Unknown |
| RES-08 | Define concurrent booking protection and transaction guarantees | | Unknown |
| RES-09 | Define payment, notification, and audit side effects | | Unknown |

## State transition matrix

| From | To | Actor / condition | Allowed? | Evidence |
|---|---|---|---|---|
| | | | | |

## Invariants and consistency

- Invariant:
- Enforced in domain:
- Enforced atomically in database/transaction:
- Concurrency test:
- Failure/error code:

## Domain model candidates

- Entities:
- Value objects:
- Aggregates / consistency boundaries:
- Domain services (only if behavior does not naturally belong to an entity/value object):
- Domain events (only if a real consumer needs them):

## Ownership and authorization

| Operation | Customer/owner | Staff | Administrator | Evidence |
|---|---|---|---|---|
| Create | | | | |
| Read | | | | |
| List | | | | |
| Cancel | | | | |
| Reschedule | | | | |

## Change log

| Date | Rule ID | Change | Evidence / approval |
|---|---|---|---|
