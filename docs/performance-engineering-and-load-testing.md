# Performance engineering and HTTP load testing

**Status:** implementation-ready guidance; documentation and skill only  
**Scope:** reusable across backend languages, frameworks, deployment targets and AI providers  
**Primary users:** architect/advisor, backend engineer, platform engineer, QA/performance engineer, independent reviewer

## Purpose

Give AI agents a repeatable way to define, run, interpret and improve backend performance tests without confusing generator capacity, server capacity, successful application throughput or infrastructure limits.

This guide was motivated by a Laravel 12 / PHP 8.4 / PostgreSQL 17 application running in Docker Desktop + WSL2 and tested with Autocannon, `wrk` and k6. The procedures are framework-neutral; PHP/Laravel examples are reference implementations, not assumptions about every target project.

## Repository and runtime boundaries

- This repository owns reusable guidance, skill instructions, templates and synthetic fixtures.
- The target application owns its Dockerfile, Compose files, Nginx/PHP-FPM configuration, routes, test data and application-specific SLOs.
- The separate AI Coding Hub owns agent sessions, durable run state and execution orchestration; this guide does not add a benchmark service or runtime.
- Never copy application source, private host details, credentials, real customer data, or production telemetry into this public template repository.
- Benchmark production-like environments only with authorization, bounded duration, explicit budgets and a rollback/stop plan.

## Core concepts: do not conflate them

| Measure | Meaning | What it does not mean |
|---|---|---|
| Concurrent connections | Open client/server connections at a point in time | Requests per second |
| RPS / requests per second | Completed requests per second; report successful and total separately | A fixed target load unless the generator supports arrival-rate scheduling |
| Throughput | Bytes transferred per second | Application business throughput |
| Latency | Time from request start to completion; report percentiles | CPU time alone |
| VUs / workers / threads | Generator execution capacity | Server worker count |
| Error rate | Failed transport, timeout, and unacceptable HTTP responses divided by attempts | A harmless side statistic |
| Saturation | Resource or queue pressure: CPU, memory, workers, DB pool, I/O, network | Proven solely by high latency |

Little's Law is a useful sanity check: average in-flight requests approximately equal throughput multiplied by average response time. A test with 1,000 open connections does not establish a 3,000 RPS arrival rate.

## Required test design

Before running a benchmark, the agent must record:

1. Target URL, HTTP method, headers, payload shape, authentication mode and expected status/body.
2. Application commit/image digest, dependency versions, runtime topology and configuration.
3. Generator host, OS, WSL version, Docker engine/resource limits and generator version.
4. Test type: smoke, baseline, fixed-concurrency capacity, fixed-arrival-rate, stress, spike, soak or regression.
5. Warm-up, measured duration, ramp profile, target rate/concurrency, and cooldown.
6. Data state, cache state, database size, background jobs and external dependency behavior.
7. Acceptance thresholds for p50/p90/p95/p99, successful RPS, error rate, dropped iterations and resource saturation.
8. Safety limits, stop conditions and whether the environment is isolated from real users.

Keep generator and server on separate hosts for realistic network measurements where possible. For local diagnostics, state clearly that loopback/WSL/Docker measurements are not production network capacity.

## Workload scenarios

Use these as a starting matrix. Scale values to the target host; do not assume the example's 3,000 RPS target is achievable.

| Scenario | Workload | Duration | Purpose |
|---|---|---:|---|
| S0 Smoke | 1–5 VUs/connections | 30–60s | Verify endpoint, response contract and test script |
| S1 Baseline | 10 concurrent clients | 2–5m | Establish latency and throughput at low load |
| S2 Concurrency ramp | 10, 25, 50, 100, 250, 500, 1,000 connections | 60–120s per step | Find queueing knee and saturation |
| S3 Arrival-rate target | 250, 500, 1,000, 2,000, 3,000 RPS | 2–5m per step | Determine whether a fixed offered load can be sustained |
| S4 Stress | Increase load until SLO breach or safety stop | Bounded | Find failure point and recovery behavior |
| S5 Spike | Baseline to 2–3x load, then back | 30–120s per phase | Observe burst handling and recovery |
| S6 Soak | Sustainable expected peak | 30–60m initially | Detect leaks, pool exhaustion and latency drift |
| S7 Cache comparison | Same request/data with cold and warm cache | Repeated | Quantify cache contribution without changing other variables |
| S8 DB comparison | Read-only DB route vs deterministic in-memory route | Repeated | Isolate database/query contribution |
| S9 Replica scaling | Same workload with 1, 2, 4 app replicas | Repeated | Check horizontal scaling and shared-resource bottlenecks |

Run each important scenario at least three times after warm-up. Report median run-level results and variability; preserve raw output. Change one variable at a time.

## Tool selection and command examples

### wrk — fixed concurrency / closed-loop load

`wrk` is useful for a quick concurrency-based benchmark. `-t` is generator threads, `-c` is total open connections, and `-d` is duration. It does not directly schedule an exact constant RPS arrival rate.

```bash
wrk -t4 -c50 -d60s --latency http://127.0.0.1:8000/health
wrk -t4 -c100 -d60s --latency http://127.0.0.1:8000/api/performance-smoke
```

Use a custom Lua script for required headers, request bodies or response validation. Confirm the exact `wrk` build and script support before relying on optional features.

### Autocannon — Node.js HTTP load generator

`-c` sets concurrent connections, `-p` pipelining depth, `-d` duration, and `-w` worker threads. Pipelining changes the workload and must not be used when comparing against a non-pipelined test.

```bash
npx autocannon -c 10 -p 1 -d 60 -w 2 http://127.0.0.1:8000/api/performance-smoke
npx autocannon -c 100 -p 1 -d 60 -w 4 http://127.0.0.1:8000/api/performance-smoke
```

### k6 — controlled arrival-rate workloads

Use k6's arrival-rate executors when the requirement is a fixed offered RPS. Size VUs so the generator does not become the bottleneck. A target rate is not proof that the rate was achieved: inspect dropped iterations and actual iteration/request rates.

Example command for a script that defines a `constant-arrival-rate` scenario and thresholds:

```bash
k6 run --summary-trend-stats=min,avg,med,p(90),p(95),p(99),max load-test.js
```

The script should validate expected status and payload, set thresholds for `http_req_failed`, `http_req_duration`, and `dropped_iterations`, and emit a machine-readable summary where practical. Do not claim a fixed RPS test from `wrk` or Autocannon merely because concurrency is high.

## Result validity gate

A benchmark is valid only when all are true:

- The response contract is checked, not just a TCP connection.
- HTTP status distribution is acceptable; 404/429/500 responses are not successful throughput.
- Transport errors, timeouts and generator-side dropped iterations are recorded.
- The target route is confirmed to execute the intended application code.
- The generator has sufficient CPU/network headroom.
- The server's resource and queue metrics are collected.
- Warm-up, test duration and environment are recorded.
- The same workload and data conditions are used for comparisons.

Report at minimum:

- Offered RPS (when the tool can control it).
- Attempted RPS, total completed RPS and successful 2xx RPS.
- Status-code distribution, error rate, timeouts and dropped iterations.
- p50, p90, p95, p99 and max latency.
- Bytes/sec, CPU, memory, container throttling, worker utilization, DB connections/latency and queue depth.
- Generator utilization and exact command/script.

Do not use average latency alone. Do not hide failed requests from the throughput denominator.

## Lessons from the RealEstateHub experiment

Observed evidence supplied in the discussion:

| Test | Result | Interpretation |
|---|---:|---|
| `wrk -t4 -c100 -d30s /test` | ~95.5 RPS; avg latency ~1.03s | Low throughput and high latency; bottleneck not identified |
| `wrk -t8 -c100 -d30s /test` | ~99.9 RPS; avg latency ~946ms | More generator threads did not materially improve throughput |
| `wrk -t8 -c100 -d30s /test-cache` | ~96.3 RPS; avg latency ~982ms | Cache route did not materially change result; this alone does not prove runtime bottleneck |
| `wrk -t8 -c1000 -d10s /test` | ~77,677 total RPS; every response counted non-2xx/3xx | Invalid success-throughput result; likely fast error response or wrong route/status |
| `wrk -t8 -c1000 -d10s /test-cache` | ~76,072 total RPS; every response counted non-2xx/3xx | Same invalidity; cannot claim Laravel throughput |

Earlier Autocannon output showed 0 B read, 0 RPS samples and many timeouts, while a later Autocannon run reported requests but still 0 B read. Those runs are not comparable or valid baselines. A separate `curl` returned HTTP 200 for the Laravel welcome page at `/`; that proves only that the root route responded at that time, not that `/test` was valid.

The earlier advice to infer a single PHP-FPM bottleneck, blindly raise `pm.max_children` to 200/500, or promise 500–2,000+ RPS was not supported by the evidence. Future agents must measure before attributing cause or promising improvements.

### Diagnostic sequence for a fast but failing benchmark

1. Run `curl -i` against the exact benchmark URL and inspect status, headers and body.
2. Add an explicit deterministic smoke route returning a known 200 JSON response; verify it is registered in the deployed image.
3. Inspect Nginx access/error logs and Laravel logs during the run.
4. Check whether Nginx is serving a static 404/health response rather than forwarding to Laravel.
5. Verify the expected PHP-FPM process, upstream and container are receiving requests.
6. Repeat with response validation and report only successful 2xx RPS as application throughput.

### Diagnostic sequence for ~100 RPS and ~1 second latency

1. Verify the process topology; `php artisan serve` is a development server, not a production benchmark stack.
2. Measure CPU, memory, cgroup throttling, PHP-FPM active/idle/max workers, listen queue and max-children events.
3. Measure PostgreSQL active connections, pool wait, query duration, locks and slow queries.
4. Check external HTTP calls, filesystem/session/cache calls and synchronous jobs.
5. Compare a minimal in-memory Laravel route, a representative DB route and a real user journey.
6. Profile one request and aggregate traces before changing worker counts or kernel settings.

## Reference architecture: Docker + Nginx + PHP-FPM + Laravel

Recommended production-like topology:

```text
wrk / k6 / Autocannon
        |
        v
Nginx edge (80/443, TLS, routing, optional rate limits)
        |
        v
Nginx app gateway (optional; static files + FastCGI)
        |
        v
PHP-FPM replicas (port 9000, not HTTP port 8000)
        |
        +---- PostgreSQL
        +---- Redis/cache/session/queue
```

For a small Compose benchmark, one Nginx service can serve static files and forward PHP requests directly to an FPM service. Add a separate edge/load-balancer Nginx only when it has a real purpose (TLS, routing, rate limiting, multiple app gateways or replicas). Avoid two Nginx server blocks in one config unless both listeners and their network path are intentionally used.

### Important Nginx corrections

- `upstream app_servers { server app:8000; }` is valid only if `app` exposes an HTTP server on port 8000. PHP-FPM speaks FastCGI, normally on port 9000; it is not an HTTP upstream.
- In a split-container design, app Nginx uses `fastcgi_pass app:9000;`. `127.0.0.1:9000` is correct only when Nginx and PHP-FPM share the same network namespace/container.
- An edge Nginx proxies HTTP to the app Nginx service, e.g. `proxy_pass http://app_gateway;`; it does not proxy HTTP directly to PHP-FPM.
- `limit_req` needs a corresponding `limit_req_zone` in the `http` context. Tune limits to the intended policy; rate limiting can distort a benchmark.
- `proxy_cache_valid` does not create or enable a cache by itself. Define a cache zone with `proxy_cache_path` and enable `proxy_cache` in the appropriate location.
- `fastcgi_cache_valid` does not create or enable FastCGI caching by itself. Define `fastcgi_cache_path`, a cache zone and a safe cache key. Bypass cache for authenticated, personalized, cookie/session, unsafe-method and sensitive responses.
- Do not send `Connection: upgrade` on every request. Use a conditional `map` for WebSocket upgrade requests; ordinary HTTP proxy connections should use correct keep-alive behavior.
- Static asset caching should be limited to fingerprinted/versioned assets. Do not apply `immutable` for a year to mutable filenames.
- A local self-signed certificate is for development only. Use managed certificates and reviewed TLS policy in production.
- Confirm directives against the exact Nginx version; removed/deprecated HTTP/2 header-size directives must not be copied from old examples.

### PHP-FPM sizing

Start from measured memory and CPU, not arbitrary large values:

```text
pm.max_children <= (container memory limit - non-FPM reserve) / measured peak RSS per FPM child
```

Then account for database connection limits, CPU cores, downstream concurrency and latency. A larger child count can multiply memory consumption and overload PostgreSQL. Monitor `active processes`, `idle processes`, `listen queue`, `max children reached`, worker RSS and request duration. Enable the FPM status endpoint only on a protected internal interface.

Use `pm = dynamic` for steady traffic or evaluate `ondemand` for sparse workloads. Tune `start_servers`, `min_spare_servers`, `max_spare_servers`, `max_requests` from measured startup cost, memory and request behavior. Do not assume `pm.max_children=200` or `500` is safe.

### PHP OPcache and Laravel

- Enable OPcache in the FPM SAPI; `opcache.enable_cli` is not required for web requests.
- Size memory and interned strings using the actual codebase; monitor cache-full/restart counters.
- Production can use `opcache.validate_timestamps=0` only when every deployment reliably rebuilds/restarts workers after code changes. Development needs timestamp validation.
- Run Laravel's config/route/view caches as appropriate for the application and deployment model. Do not cache routes containing unsupported closures.
- Keep debug mode off in production; do not expose exception pages or debug endpoints.
- Composer install must run after the files required by Composer scripts exist. The earlier `Could not open input file: artisan` failure occurred because Composer's Laravel post-autoload script ran before `artisan` was copied into the image.
- Use a multi-stage build or dependency layer that copies `composer.json` and `composer.lock`, then the required Laravel bootstrap files (including `artisan`) before running scripts. Alternatively, use `--no-scripts` only when the build explicitly runs the required scripts later after copying the app; do not silently skip package discovery.
- Prefer immutable image contents for production benchmarks. A bind mount from a Windows `/mnt/c` path can distort filesystem performance; keep the checkout in the WSL Linux filesystem and compare bind-mounted development mode separately.
- Do not use `php artisan serve` as the production performance baseline.

### Compose and lifecycle

- Separate app/FPM, Nginx, database, cache and optional admin UI services.
- Publish only ports required by the host. Keep PostgreSQL and pgAdmin off public interfaces; use private Compose networks and strong non-default credentials.
- Add health checks for dependencies and readiness checks for the app. `depends_on: service_healthy` controls startup ordering, not application resilience.
- Run migrations once as a controlled release/init job, not independently in every horizontally scaled app replica.
- Use named volumes for persistent database data. Do not bind-mount source into immutable production benchmark images.
- Set explicit CPU/memory limits for repeatable tests and record them. Avoid resource contention between generator and server.

## WSL2 and Linux host tuning

First measure and establish a repeatable baseline. WSL2 uses a Linux kernel, but available sysctls, limits and Docker resource behavior depend on WSL and Docker Desktop versions.

- Keep source code and benchmark artifacts in the WSL Linux filesystem (for example, under `~/work`), not under `/mnt/c`, for Linux-container I/O tests.
- Configure WSL memory/CPU/swap limits only when the host has sufficient resources; record the values and restart WSL after changing its configuration.
- Raise file descriptor limits only when the generator/server approaches the current limit. In a shell, `ulimit -n 65536` sets the soft limit subject to the hard limit; inspect both with `ulimit -Sn` and `ulimit -Hn`. The two-number form in the original discussion is not a portable way to set soft and hard limits.
- Apply sysctl settings only if the specific key exists, the kernel supports it, and measurements show a relevant bottleneck. Some values in copied tuning lists are obsolete, unsafe, or workload-specific; do not paste a large sysctl block blindly.
- Verify the effective values with `sysctl <key>`; record host and WSL kernel versions.
- Do not disable TCP safety features or alter ephemeral port, backlog, memory or TIME_WAIT behavior without a documented diagnosis and rollback.
- Ensure the load generator itself is not CPU, file-descriptor or ephemeral-port limited.

## AI-agent performance investigation workflow

### Roles and permissions

| Role | Responsibility | Permission |
|---|---|---|
| Architect/advisor | Define workload, SLOs, topology and hypotheses | Read-only; design proposal |
| Backend engineer | Inspect and optimize application code/queries | Write only assigned application files |
| Platform engineer | Inspect Docker, Nginx, FPM, host and resource limits | Write only approved deployment files |
| Performance/QA engineer | Build scripts, run bounded tests, preserve raw results | Run only approved targets and load bounds |
| Independent reviewer | Challenge causal claims, validate status/metrics and diff | Read-only |
| Human owner | Approve production load, infrastructure changes, migrations and deployment | Final authority |

### Workflow

1. **Understand:** identify user journey, business criticality and expected traffic.
2. **Inspect:** read project instructions, architecture, Docker/Compose, CI, route/controller code, database schema and current monitoring.
3. **Baseline:** verify endpoint semantics and collect a low-load baseline.
4. **Hypothesize:** list likely bottlenecks with evidence needed to confirm/refute each.
5. **Design:** select one controlled experiment per hypothesis; define safety stop conditions.
6. **Implement:** make the smallest change on a unique branch and exact file scope.
7. **Test:** run smoke, baseline and target workload; capture server and generator metrics.
8. **Review:** independent agent verifies response correctness, test comparability and resource attribution.
9. **Report:** publish commands, commit/image digest, environment, raw result references, status distribution, percentiles, successful RPS, resource metrics and remaining uncertainty.
10. **Submit PR:** include before/after measurements and rollback instructions. Never merge, deploy, or run an unapproved production stress test.

### Required benchmark report

```yaml
benchmark:
  id: ""
  target: ""
  commit: ""
  image_digest: ""
  tool: ""
  tool_version: ""
  host_os: ""
  wsl_kernel: ""
  docker_resources: {}
  workload:
    method: GET
    path: ""
    connections_or_vus: 0
    arrival_rate_rps: null
    duration_seconds: 0
    warmup_seconds: 0
  results:
    attempted_rps: null
    successful_2xx_rps: null
    p50_ms: null
    p90_ms: null
    p95_ms: null
    p99_ms: null
    error_rate: null
    dropped_iterations: null
    bytes_per_second: null
  resources:
    generator_cpu_percent: null
    server_cpu_percent: null
    server_memory_bytes: null
    fpm_active_workers: null
    fpm_listen_queue: null
    db_connections: null
    db_p95_ms: null
  validity:
    response_contract_verified: false
    status_distribution_recorded: false
    generator_headroom_verified: false
    repeated_runs: 0
  conclusion: ""
  evidence: []
```

Unknown fields stay null; agents must not invent measurements.

## Implementation phases and acceptance criteria

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| P0 Audit | Map existing production pack, observability, deployment and test contracts | Reuse canonical files; no duplicate runtime or registry |
| P1 Guidance | This framework-neutral guide and installable skill | Commands, metrics, safety, result validity and AI workflow documented |
| P2 Templates | Reusable benchmark plan/report and k6 starter template | Schema/validation tests; no live endpoint or secret in fixtures |
| P3 Tool adapters | Optional wrk/Autocannon/k6 runner wrappers | Version pinning, bounded duration/rate, response checks, redacted artifacts |
| P4 Observability | Link benchmark IDs to traces/metrics/logs | Correlation IDs; no sensitive payloads; resource evidence collected |
| P5 Project adoption | Target project installs skill and fills workload profile | Human-reviewed SLO, environment, allowed load and stop conditions |
| P6 Evaluation | Repeated before/after benchmark and regression gate | Comparable runs, successful-response thresholds, CI artifact retention |

P1 is documentation/skill work only in this change. P2–P6 are future implementation work; do not claim they exist until built and verified.

## Acceptance checklist for future implementation agents

- [ ] Repository instructions and existing performance/observability capabilities inspected.
- [ ] Target URL, method, payload and expected response verified.
- [ ] Workload type distinguishes concurrency from arrival rate.
- [ ] Baseline and repeated runs recorded.
- [ ] Successful 2xx RPS reported separately from total responses.
- [ ] Percentile latency, error distribution and dropped load recorded.
- [ ] Generator capacity and server saturation measured separately.
- [ ] One variable changed per experiment.
- [ ] Docker/FPM/Nginx changes are resource-calculated and version-compatible.
- [ ] WSL/sysctl changes are evidence-driven and reversible.
- [ ] Independent reviewer validates result interpretation.
- [ ] PR contains evidence and rollback; production actions have explicit approval.

## Rollback and failure handling

- Preserve original configuration and capture current effective settings before changes.
- Change one tunable at a time; keep a known-good image/config revision.
- Stop tests on error-rate/SLO breach, unexpected resource exhaustion, external dependency impact or any real-user impact.
- Revert the exact config/code commit and redeploy the known-good image; do not use destructive host cleanup commands.
- A failed benchmark is evidence, not a reason to raise limits blindly. Record the failure mode and return to diagnosis.
