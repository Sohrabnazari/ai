---
name: performance-engineering
description: Plan, select, run, and analyze safe, reproducible performance and load tests for web applications and APIs. Use for latency, throughput, capacity, stress, spike, soak, benchmark, or performance-regression work.
---

# Performance engineering

Use this skill when a task requires performance measurement. It provides a workload and evidence workflow; it does not authorize traffic against an arbitrary target or install tools automatically.

## Read first

1. Read project instructions and the project README.
2. Read `docs/performance-engineering/load-testing-capability.md` from this kit.
3. Read the technology stack discovery catalog and relevant project architecture, SLOs, performance budgets, API contracts, and operational runbooks.
4. Inspect existing test scripts, package manager, CI, environment, and available tooling before selecting a tool.

## Required workflow

1. **Authorize:** identify the target owner, environment, approved endpoints, test window, and human approval. Production testing requires explicit approval.
2. **Discover:** record observed language/runtime/tool versions and existing load-test capabilities. Do not inspect secrets or dump environment values.
3. **Plan:** define the performance question, workload type, tool, traffic profile, duration, request/concurrency caps, abort conditions, test data, cleanup, and acceptance reference.
4. **Baseline:** run a minimal connectivity check, verify target health, warm up, and record the application build and generator host.
5. **Execute:** start low, ramp within approved limits, collect raw output and service/generator telemetry, and stop on abort conditions.
6. **Analyze:** report throughput, request/error counts, latency percentiles, resource saturation, run variance, and limitations.
7. **Verify:** compare like-for-like runs, preserve missing values as unknown, and request independent review of methodology and conclusions.

## Tool selection

- Prefer k6 for reusable JavaScript scenarios and CI performance smoke tests.
- Use Autocannon for quick bounded HTTP/1.1 benchmarks when Node.js is already available.
- Use wrk through WSL2 for compatibility with existing wrk workflows or Linux-oriented comparisons.
- Use Vegeta for constant-arrival-rate experiments.
- Use Bombardier or Fortio for standalone CLI benchmarking where their HTTP semantics match the test.
- Use Locust for Python-based user/task behavior.
- Use JMeter or Gatling for complex test plans, protocols, or build-integrated simulations.
- Treat winrk as experimental; validate provenance, release activity, and parity before use.
- Do not recommend Siege as a native Windows tool.
- Do not install multiple tools unless each has a distinct justified role.

## Safety requirements

- Only test owned or explicitly authorized targets.
- Never run unapproved production load, destructive data workflows, or high-volume tests.
- Use synthetic data and approved secret storage; never commit credentials or sensitive payloads.
- Bound duration, request rate, VUs/connections, and total requests.
- Do not bypass authentication, rate limits, WAFs, or firewall controls.
- Do not automatically scale infrastructure, modify firewall/system limits, deploy, or change production settings.
- Stop if the service becomes unhealthy, errors surge, or the generator saturates.
- Keep sensitive logs and result artifacts private.

## Evidence requirements

Record exact tool/version, OS, command, target environment, application commit, workload profile, warm-up, repetitions, exit code, raw artifact path, and reviewer.

Report p50/p90/p95/p99 where available, throughput, request counts, status/error distribution, and service/load-generator resource metrics. Missing measurements stay null/unknown, never zero. A performance improvement requires a comparable baseline; do not infer causation from a single run.

## Output

Produce:
- concise discovery inventory and tool-selection rationale;
- approved experiment plan and hard traffic caps;
- exact commands and execution status;
- measured results with units and percentiles;
- comparison against an existing SLO/budget/baseline;
- resource saturation findings, limitations, and raw evidence locations;
- independent review status and remaining work.

For trivial local smoke tests, keep the report short. Never describe a proposed tool or unexecuted test as installed, supported, run, or verified.

## Agent boundaries

This skill does not own project architecture, SLOs, deployment, secrets, infrastructure scaling, task state, or provider routing. The target project and its operators retain those authorities. This skill guides safe planning and measurement only.
