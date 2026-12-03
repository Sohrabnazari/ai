---
name: performance-engineering
description: Plan and interpret backend performance tests with wrk, k6, and Autocannon; diagnose application, database, Docker, Nginx, PHP-FPM, and WSL bottlenecks using measured evidence. Use for load testing, RPS/latency investigations, capacity planning, or performance regressions.
---

# Performance engineering

Read `docs/performance-engineering-and-load-testing.md` in the AI template repository and the target project's engineering, deployment, security, testing and observability instructions.

## Mandatory rules

1. Inspect before changing: routes, expected responses, runtime topology, Docker/Compose, reverse proxy, application workers, database pools, CI and existing telemetry.
2. Define the workload precisely. Concurrency, VUs, generator threads and arrival-rate RPS are different dimensions.
3. Validate the exact URL and response contract with `curl -i` before load testing.
4. Never report total responses as successful application RPS. Record status codes, timeouts, transport errors and dropped iterations.
5. Use k6 arrival-rate executors for a fixed offered-RPS target. Use wrk/Autocannon for controlled concurrency tests; do not claim they enforce an exact arrival rate.
6. Collect generator and server metrics. Do not attribute a bottleneck to PHP-FPM, a database, Nginx or WSL without evidence.
7. Change one variable per experiment and repeat important runs at least three times.
8. Bound duration, rate, data volume and target scope. Production stress tests require explicit human approval.
9. Preserve raw outputs and report commit/image digest, versions, environment, p50/p90/p95/p99, successful 2xx RPS, error rate and resource saturation.
10. Never promise a throughput improvement before measuring it.

## Workflow

- Verify endpoint, method, auth, response status/body and test-data safety.
- Record baseline environment and resource limits.
- Run smoke → baseline → concurrency ramp → arrival-rate test → stress/soak as justified.
- Inspect app logs, proxy logs, worker queues, database pools/queries, CPU, memory, I/O and generator headroom.
- Form a falsifiable bottleneck hypothesis; run one experiment.
- Independently review correctness and comparability before recommending a change.
- Submit code/config changes through the target repository's branch and PR workflow with before/after evidence and rollback.

## Quick commands

```bash
# Confirm the exact route first
curl -i http://127.0.0.1:8000/api/performance-smoke

# Closed-loop concurrency test
wrk -t4 -c100 -d60s --latency http://127.0.0.1:8000/api/performance-smoke

# Autocannon concurrency test
npx autocannon -c 100 -p 1 -d 60 -w 4 http://127.0.0.1:8000/api/performance-smoke

# k6 script with a configured arrival-rate scenario and thresholds
k6 run --summary-trend-stats=min,avg,med,p(90),p(95),p(99),max load-test.js
```

For the k6 script structure, Docker/Nginx/PHP-FPM topology, WSL guidance, benchmark report schema and acceptance checklist, follow the full guide. Do not copy example tuning values blindly.
