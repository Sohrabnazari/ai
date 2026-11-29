# Backend architecture fundamentals

This guide explains the smallest useful set of architecture concepts for a maintainable TypeScript backend. It is written for engineers who know application development but are new to Clean Architecture and Domain-Driven Design (DDD).

The goal is not to maximize layers or classes. The goal is to keep HTTP handling, application workflows, business rules, and technical integrations from becoming one coupled block.

## 1. The four responsibilities

A feature module can use four folders:

```text
reservations/
  presentation/       # HTTP / Hono
  application/        # use cases and ports
  domain/             # business concepts and invariants
  infrastructure/     # database and external adapters
```

Typical request flow:

```text
HTTP request
  -> Hono route + input validation
  -> application use case
  -> domain behavior
  -> application port (repository interface)
  -> infrastructure adapter (ORM / SQL)
  -> database
```

The dependency rule is more important than the folder names: business policy must not import Hono, HTTP types, Prisma, Drizzle, or database clients. Infrastructure implements contracts needed by the application.

| Area | Owns | Must not own |
|---|---|---|
| Presentation | HTTP paths, status codes, request parsing, response serialization | Reservation policy or SQL |
| Application | A user-visible/system action, orchestration, authorization coordination, ports, transaction boundary | Hono request objects or ORM query syntax |
| Domain | Entities, value objects, invariants, valid state transitions, domain errors | HTTP, database clients, framework decorators |
| Infrastructure | Repository implementations, ORM mapping, external APIs, transaction implementation | Decisions about whether a business action is allowed |

A repository interface can live in the application layer as an output port. A domain-focused project may place a domain repository contract beside its aggregate. Either is acceptable if the dependency points inward and the contract speaks the language of the business rather than the ORM.

## 2. Patterns to learn first

| Pattern / concept | What it means | Example in a reservation system | Priority |
|---|---|---|---|
| Layered / Clean Architecture | Separate responsibilities and keep dependencies pointing inward | Hono route calls a use case; domain does not import Hono | Essential |
| Use Case / Application Service | One explicit operation the system performs | `CreateReservation`, `CancelReservation`, `CheckAvailability` | Essential |
| Repository | A port for loading and saving domain-relevant data | `ReservationRepository.findById()` | Essential |
| Dependency Injection (DI) | Supply dependencies from the outside rather than constructing concrete infrastructure inside business logic | Inject a repository into `CreateReservation` | Essential |
| Dependency Inversion (DIP) | High-level policy depends on an abstraction, not a database/framework detail | Use case depends on `ReservationRepository`, not Prisma | Essential |
| Entity | An object with identity and lifecycle | Reservation with a stable ID and changing status | Essential when invariants exist |
| Value Object | An immutable value defined by its data and rules, not an ID | `ReservationPeriod(startAt, endAt)` | Useful |
| Domain Service | A domain operation that does not naturally belong to one entity/value object | A pricing policy involving multiple domain concepts | As needed |
| Aggregate | A consistency boundary whose invariants are changed together | Reservation aggregate; resource-level booking constraints may require a separate consistency strategy | Learn later |
| Unit of Work / transaction port | A boundary for committing several related writes atomically | Reserve a slot and write its audit record in one transaction | When multi-write workflows need it |

### Use case

A use case represents one application action. It coordinates work; it should not become a second home for every business rule.

```ts
type CreateReservationInput = {
  resourceId: string;
  userId: string;
  startAt: Date;
  endAt: Date;
};

class CreateReservation {
  constructor(
    private readonly reservations: ReservationRepository,
    private readonly availability: AvailabilityPort,
  ) {}

  async execute(input: CreateReservationInput) {
    const period = ReservationPeriod.create(input.startAt, input.endAt);

    const available = await this.availability.isAvailable(
      input.resourceId,
      period,
    );

    if (!available) throw new ReservationConflictError();

    const reservation = Reservation.create({
      id: crypto.randomUUID(),
      resourceId: input.resourceId,
      userId: input.userId,
      period,
    });

    await this.reservations.save(reservation);
    return reservation;
  }
}
```

This is illustrative, not production-ready. The availability check and save must be protected by an appropriate transaction, lock, or database constraint so concurrent requests cannot both book the same slot.

### Entity and value object

```ts
class ReservationPeriod {
  private constructor(
    readonly startAtMs: number,
    readonly endAtMs: number,
  ) {}

  static create(startAt: Date, endAt: Date) {
    const startAtMs = startAt.getTime();
    const endAtMs = endAt.getTime();

    if (!Number.isFinite(startAtMs) || !Number.isFinite(endAtMs)) {
      throw new InvalidReservationPeriodError();
    }
    if (startAtMs >= endAtMs) throw new InvalidReservationPeriodError();
    return new ReservationPeriod(startAtMs, endAtMs);
  }

  get startAt(): Date {
    return new Date(this.startAtMs);
  }

  get endAt(): Date {
    return new Date(this.endAtMs);
  }

  overlaps(other: ReservationPeriod): boolean {
    // Half-open intervals: [start, end). Adjacent bookings do not overlap.
    return this.startAtMs < other.endAtMs && this.endAtMs > other.startAtMs;
  }
}

class Reservation {
  private constructor(
    readonly id: string,
    readonly resourceId: string,
    readonly userId: string,
    readonly period: ReservationPeriod,
    private currentStatus: "pending" | "confirmed" | "cancelled" | "completed",
  ) {}

  cancel() {
    if (this.currentStatus === "cancelled") {
      throw new InvalidReservationTransitionError();
    }
    if (this.currentStatus === "completed") {
      throw new InvalidReservationTransitionError();
    }
    this.currentStatus = "cancelled";
  }
}
```

The allowed statuses and cancellation rules above are examples only. The legacy Express source and actual business requirements must determine the real state machine.

## 3. Repository and dependency injection

The application defines the capability it needs:

```ts
interface ReservationRepository {
  findById(id: string): Promise<Reservation | null>;
  save(reservation: Reservation): Promise<void>;
}
```

Infrastructure implements it:

```ts
class DrizzleReservationRepository implements ReservationRepository {
  // Drizzle queries and persistence mapping stay here.
}
```

The composition root wires concrete implementations:

```ts
const reservationRepository = new DrizzleReservationRepository(db);
const createReservation = new CreateReservation(
  reservationRepository,
  availabilityAdapter,
);
```

This is constructor injection. A DI container is optional; do not add one just to satisfy the pattern. Tests can inject an in-memory fake repository without opening a database connection.

## 4. Hono versus NestJS

Both frameworks can use this architecture. Neither automatically gives you correct domain boundaries.

| Capability | Hono on Node.js | NestJS |
|---|---|---|
| HTTP layer | Hono routes and middleware | Controllers, guards, pipes, interceptors |
| Modules | Ordinary TypeScript feature composition | Built-in `@Module()` |
| Dependency injection | Usually constructor/factory wiring at the composition root | Built-in provider/container system |
| Use cases | You define them | You define them, often as injectable providers |
| Repository interfaces | You define them | You define them |
| Domain model / DDD | Your design choice | Your design choice |
| Architectural enforcement | Lightweight; conventions and tests | More framework conventions, but boundaries are still your responsibility |

Nest can reduce wiring work through modules and DI. It does not automatically create use cases, repositories, entities, value objects, or Clean Architecture. Hono is smaller and requires more explicit composition. Choose based on the project's runtime, team, existing code, and operational needs—not because one framework supposedly implements DDD for you.

## 5. Clean Architecture, DDD, and SOLID

These terms overlap but answer different questions:

- **Clean Architecture**: where responsibilities live and which direction dependencies point.
- **DDD**: how to model a business domain when its rules and language are non-trivial.
- **SOLID**: design principles that help keep units of code understandable and changeable.

Learn these SOLID principles first:

- **SRP — Single Responsibility Principle:** a route translates HTTP; a use case coordinates one action; a repository persists data.
- **DIP — Dependency Inversion Principle:** application policy depends on ports, not a concrete ORM.
- **ISP — Interface Segregation Principle:** prefer focused ports over a giant repository interface with dozens of unrelated methods.

OCP and LSP are useful, but do not turn every class into an abstraction. Introduce an interface when it protects a meaningful boundary or enables a useful test/substitution.

## 6. DDD vocabulary without the ceremony

- **Entity:** identity and lifecycle.
- **Value Object:** immutable value with validation/behavior.
- **Aggregate:** consistency boundary; external code changes it through controlled operations.
- **Repository:** collection-like persistence port for an aggregate.
- **Domain Service:** domain rule that does not belong naturally to one entity/value object.
- **Domain Event:** a fact that has happened in the domain, useful when other parts of the system need to react.
- **Bounded Context:** an explicit boundary where a model and its language have a consistent meaning.

Start with entities, value objects, and clear use cases only where they solve a real problem. Do not introduce CQRS, event sourcing, a mediator, microservices, or a generic base repository by default.

## 7. Testing boundaries

- Domain unit tests: invariants, time ranges, and allowed state transitions.
- Use-case unit tests: inject fake ports and test orchestration and authorization outcomes.
- Repository integration tests: verify ORM mapping, queries, transactions, and constraints against the selected database.
- HTTP tests: exercise the Hono app without opening a production port.
- Contract tests: ensure OpenAPI schemas and actual responses agree.
- Regression tests: preserve every supported behavior discovered in the legacy Express application.

## 8. Practical review checklist

- Does the route contain business decisions or direct ORM calls?
- Does the use case describe one recognizable action?
- Are business invariants enforced even when a caller bypasses HTTP?
- Do application/domain files import Hono or the ORM?
- Can a use case be tested with fake ports?
- Is the transaction/concurrency guarantee real, not just an application-level pre-check?
- Did we add a pattern because it solves a current problem, or only because a diagram had a box for it?
