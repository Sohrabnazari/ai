---
name: csharp-engineering
description: "Design, implement and verify C#/.NET services and libraries: SDK-style builds, ASP.NET Core, EF Core, async/await, testing, security and deployment, driven by the target repository's own tooling. Use after technology discovery when an approved task changes C#/.NET code such as web APIs, workers, libraries or CLIs."
---

# C# Engineering

Use this skill **after technology discovery** when an approved task changes C#/.NET code (web APIs, workers, libraries, CLIs). Unity, Xamarin/MAUI and other client UI work are not covered here. It complements `polyglot-application-engineering` and `backend-stack-engineering`; it does not replace repository discovery.

## Required workflow

1. Read the project's README, architecture notes and approved scope.
2. Detect the toolchain from evidence: `*.sln`/`*.slnx`, `*.csproj`, `global.json`, `Directory.Build.props`, `Directory.Packages.props`, `nuget.config`, `.editorconfig`, `appsettings*.json`, `launchSettings.json`, CI config.
3. Select only the applicable sections of `references/capability-matrix.md`.
4. State the target framework (TFM) and SDK version, ASP.NET Core and EF Core versions, project boundaries, data contracts and failure modes before changing code.
5. Reuse existing conventions. Do not change the SDK, target framework, nullable or analyzer settings, or add packages, solely because this skill mentions them.
6. Verify with the repository's own commands (`dotnet build`, `dotnet test`, configured analyzers). Record exact commands, versions and exit codes. Mark unavailable tools as not configured, never as passed.

## Guardrails

- Match the language version and TFM the project compiles with; do not use APIs newer than the configured SDK.
- Respect nullable reference types; do not add `!` or `#pragma warning disable` to silence warnings without a reason.
- Async all the way: no `.Result`/`.Wait()` on tasks, no `async void` outside event handlers, pass and honour `CancellationToken`, avoid `Task.Run` to fake async in request paths.
- ASP.NET Core: constructor injection with correct lifetimes (no scoped service captured by a singleton), validated request models at the boundary, no entity exposure in APIs, problem-details error shape, no business logic in controllers or endpoint lambdas.
- EF Core: schema changes go through migrations that stay backward compatible with the running version; avoid N+1 and unbounded queries; no raw SQL built from strings, use parameters.
- Never log secrets or personal data; secrets come from environment variables, user-secrets in development or a secret manager, never committed `appsettings`.
- Do not read or commit credentials or production data.

## Completion report

Report evidence, design decisions, files changed, exact verification commands/results, version compatibility questions, risks and rollback. A successful build is not proof of readiness.
