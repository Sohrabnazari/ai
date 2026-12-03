# Java and Kotlin Engineering Capability Matrix

Use only rows matching the discovered stack. Verification columns are candidates when configured: run the project's existing command, never invent one.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| Build and dependencies | pom.xml, build.gradle(.kts), settings.gradle, libs.versions.toml, wrapper | JDK toolchain, BOMs and version catalogs, multi-module boundaries, plugin versions, reproducible builds | Existing ./gradlew build or ./mvnw verify |
| Static analysis and style | detekt, ktlint, spotless, checkstyle, spotbugs, errorprone config | Rules already enforced, no blanket suppressions, nullability annotations | Existing lint/format tasks |
| Spring Boot | spring-boot starters, application.yml/properties, @SpringBootApplication | Constructor injection, configuration properties, profiles, transaction boundaries, validation, actuator exposure, exception handling | Existing tests (@SpringBootTest slices), context-load test |
| Ktor and other Kotlin servers | ktor plugins, routing, Koin/Kodein | Plugin install order, serialization, structured concurrency per request, error handling | Existing testApplication tests |
| Coroutines and concurrency | kotlinx.coroutines, Flow, Executors, CompletableFuture, virtual threads | Dispatchers, blocking calls, cancellation, structured scopes, backpressure, thread-safety, pinning with virtual threads | Existing coroutine tests (runTest), stress tests |
| Persistence | JPA/Hibernate, jOOQ, Exposed, R2DBC, Flyway/Liquibase | Entity vs DTO, lazy loading and N+1, transaction scope, optimistic locking, migration safety, pool sizing | Existing repository tests with Testcontainers or disposable DB, migration validation |
| API contracts | OpenAPI specs, protobuf/gRPC, Jackson/kotlinx.serialization config | Backward-compatible changes, nullable vs required fields, date/time and enum handling, error shape | Existing contract and serialization tests |
| Messaging | Kafka, RabbitMQ, Spring Cloud Stream, JMS clients | Acknowledgement mode, idempotent consumers, retries/DLQ, ordering, offsets, outbox | Disposable-broker integration tests for duplicate and poison messages |
| Testing | JUnit 5, Kotest, MockK, Mockito, Testcontainers, ArchUnit | Deterministic tests, fakes at edges, slice tests vs full context, no shared mutable state | Existing test tasks and coverage thresholds (JaCoCo) |
| Security | Spring Security, OAuth2/JWT config, dependency scanning | AuthN/Z at method and route level, CSRF/CORS, deserialization, secret handling, dependency CVEs | Existing security tests and OWASP/dependency-check tasks |
| Performance and observability | Micrometer, JFR configs, logging config, GC flags | Heap and GC settings, connection pools, metrics and tracing, log volume | Existing benchmarks (JMH) and load tests when configured |
| Container and deployment | Dockerfile, Jib, buildpacks, k8s manifests, CI | JRE vs JDK image, container memory awareness, non-root, health probes, graceful shutdown, layered jars | Existing image build and smoke-test commands |

## Rules by area

### Kotlin and Java interop
Annotate Java boundaries with nullability; use `@JvmStatic`, `@JvmOverloads` only when Java callers need them. Do not mix blocking JDBC into coroutine code without a bounded IO dispatcher.

### Spring transactions
Keep transactions at the service layer, short, and free of remote calls. `@Transactional` on self-invoked or private methods does not apply; verify proxy boundaries.

### Concurrency
Choose one model (coroutines, reactive, virtual threads, thread pools) per service. Bound pools, set timeouts, make shutdown graceful.
