# C# Engineering Capability Matrix

Use only rows matching the discovered stack. Verification columns are candidates when configured: run the project's existing command, never invent one.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| Build and dependencies | *.sln/*.slnx, *.csproj, global.json, Directory.Build.props, Directory.Packages.props, nuget.config | SDK pinning, central package management, TFM per project, lock files, reproducible builds | Existing dotnet restore and dotnet build (Release) |
| Static analysis and style | .editorconfig, Roslyn analyzers, StyleCop, Nullable and TreatWarningsAsErrors settings | Rules already enforced, no blanket suppressions, nullable annotations | Existing dotnet format --verify-no-changes or analyzer build |
| ASP.NET Core | Program.cs, minimal APIs, controllers, appsettings*.json, middleware | DI lifetimes, options pattern, middleware order, model validation, problem details, health checks, exception handling | Existing integration tests with WebApplicationFactory |
| Async and concurrency | async/await, Task, Channels, BackgroundService, IHostedService | No sync-over-async, CancellationToken propagation, bounded concurrency, graceful shutdown | Existing concurrency and cancellation tests |
| Persistence | EF Core DbContext, Migrations folder, Dapper, SQL scripts | Tracking vs no-tracking, N+1 and Include use, transaction scope, concurrency tokens, migration safety, pool sizing | Existing repository tests against a disposable DB (Testcontainers), migration script review |
| API contracts | OpenAPI/Swagger, protobuf/gRPC, System.Text.Json config | Backward-compatible changes, nullable vs required fields, date/time and enum handling, error shape | Existing contract and serialization tests |
| Messaging | MassTransit, Azure Service Bus, RabbitMQ, Kafka clients | Idempotent consumers, retries/dead-letter, ordering, outbox | Disposable-broker integration tests for duplicate and poison messages |
| Testing | xUnit, NUnit, MSTest, Moq/NSubstitute, Testcontainers, coverlet | Deterministic tests, fakes at edges, no shared mutable state, no time or network dependence | Existing dotnet test with configured coverage thresholds |
| Security | ASP.NET Core Identity, JWT bearer, authorization policies, NuGet audit | AuthN/Z at endpoint level, CSRF/CORS, data protection keys, deserialization, secret handling, vulnerable packages | Existing security tests and dotnet list package --vulnerable when configured |
| Performance and observability | OpenTelemetry, ILogger config, BenchmarkDotNet, health endpoints | Structured logging, metrics and tracing, allocation hot paths, connection pools, log volume | Existing benchmarks and load tests when configured |
| Container and deployment | Dockerfile, dotnet publish profiles, k8s manifests, CI | Runtime vs SDK image, non-root user, health probes, graceful shutdown, trimmed/AOT publish only if already used | Existing image build and smoke-test commands |

## Rules by area

### Async
Keep async from the entry point down. Never block on a task in request or service code, and forward the cancellation token to every awaited I/O call.

### Dependency injection
Lifetimes are singleton, scoped and transient. A singleton must not hold a scoped dependency; use a factory or scope when a background service needs a `DbContext`.

### EF Core migrations
Generate and review migrations with the project's tooling; destructive changes ship in separate, backward-compatible steps. Never edit an applied migration.
