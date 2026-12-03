---
name: java-kotlin-engineering
description: Design, implement and verify JVM services in Java and Kotlin: Gradle/Maven builds, Spring Boot and Ktor, coroutines and virtual threads, JPA/Hibernate, testing, security and deployment, driven by the target repository's own tooling.
---

# Java and Kotlin Engineering

Use this skill **after technology discovery** when an approved task changes Java or Kotlin code on the JVM (services, libraries, batch jobs). Android UI work is mobile and not covered here. It complements `polyglot-application-engineering` and `backend-stack-engineering`; it does not replace repository discovery.

## Required workflow

1. Read the project's README, architecture notes and approved scope.
2. Detect the toolchain from evidence: `pom.xml`, `build.gradle(.kts)`, `settings.gradle`, version catalogs, `gradle.properties`, wrapper files, `.java-version`/toolchains, `application.yml`, CI config.
3. Select only the applicable sections of `references/capability-matrix.md`.
4. State JDK version, Kotlin version, framework and version, module boundaries, data contracts and failure modes before changing code.
5. Reuse existing conventions. Do not change JDK, framework major versions, build plugins or add dependencies solely because this skill mentions them; use the wrapper (`./gradlew`, `./mvnw`).
6. Verify with the repository's own commands. Record exact commands, versions and exit codes. Mark unavailable tools as not configured, never as passed.

## Guardrails

- Match the language level the project compiles with; do not use APIs newer than the configured JDK.
- Kotlin: respect null-safety, avoid `!!`, keep platform types at Java boundaries explicit, and do not call blocking code in coroutines on the wrong dispatcher; propagate cancellation and use structured concurrency.
- Java: prefer immutability and records where the language level allows; do not swallow `InterruptedException`.
- Spring: constructor injection, explicit transaction boundaries, no business logic in controllers, validated DTOs at the boundary, no entity exposure in APIs; mind lazy loading and N+1.
- Schema changes go through the project's migration tool (Flyway/Liquibase) and must be backward compatible with the running version.
- Never log secrets or personal data; secrets come from the environment or a secret manager.
- Do not read or commit credentials or production data.

## Completion report

Report evidence, design decisions, files changed, exact verification commands/results, version compatibility questions, risks and rollback. A successful compile is not proof of readiness.
