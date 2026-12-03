# Performance engineering and load-testing capability

**Status:** reusable design and operating guidance; no load tests have been run by this document.  
**Owner:** provider-independent engineering skills; consumes the technology-stack discovery catalog.  
**Scope:** local and CI performance testing for HTTP services and web applications, with Windows, Linux/WSL, macOS, and container execution paths.

## Purpose

Give coding agents a safe, repeatable method to plan and execute performance experiments, choose a suitable load generator, measure results, and report evidence. This guide is not an instruction to install every listed tool or to run high-volume traffic.

It complements:
- `docs/frontend-engineering/technology-capability-catalog.md` for evidence-based stack discovery;
- project-specific performance budgets, SLOs, architecture decisions, and operational runbooks;
- the existing review-loop and production-engineering workflows for independent review and release gates.

The target application repository remains authoritative for its endpoints, authentication, test data, environment, deployment, and acceptance thresholds.

## Core principles

1. **Authorize the target first.** Test only systems owned by the organization or explicitly authorized for testing. Production load tests require explicit human approval and a coordinated window.
2. **Inspect before generating traffic.** Identify the service, environment, endpoint, dependencies, authentication method, test-data requirements, and existing rate limits.
3. **Define the question before choosing a tool.** A quick endpoint benchmark, a constant-arrival-rate experiment, a realistic user journey, and a distributed soak test are different workloads.
4. **Use the smallest useful load.** Begin with a smoke test, then increase traffic in controlled stages. Set hard caps for duration, virtual users/connections, request rate, and total requests.
5. **Make experiments reproducible.** Pin tool versions, record scenario/configuration, target build/commit, environment, generator host, and exact command.
6. **Measure the generator as well as the service.** CPU, memory, network, file-descriptor/socket limits, and generator saturation can invalidate results.
7. **Report distributions, not just averages.** Include p50, p90, p95, p99 latency where available, throughput, errors/timeouts, and saturation signals.
8. **Separate observations from conclusions.** One run is not a stable baseline. Repeat comparable runs and record variance.
9. **Do not fabricate missing data.** Missing latency percentiles, resource metrics, request counts, or cost remain unknown.
10. **Keep the human in control.** Agents may prepare and run bounded, approved non-production tests; production traffic, destructive test data, paid load generators, and infrastructure scaling require explicit approval.

## Tool selection matrix

Choose the simplest tool that can express the workload and produce the required evidence.

| Tool | Main workload | Languages / scenario model | Windows execution | Guidance |
|---|---|---|---|---|
| wrk | High-throughput HTTP benchmarking | CLI flags and optional Lua scripts | WSL2/Linux; upstream targets Unix-like systems | Use for Linux-comparable low-level HTTP benchmarks |
| winrk | wrk-like HTTP benchmarking | Native CLI; Rust implementation | Native installer / Windows CLI | Experimental candidate; independently validate binary, source, maintenance, and output before use |
| k6 | Scripted load, stress, spike, soak, and API checks | JavaScript | Native Windows installer, WinGet, Docker, or binary | Preferred general-purpose default for reusable tests and CI |
| Autocannon | Fast HTTP/1.1 endpoint benchmark | CLI/API in Node.js | Native Node.js/npm | Best for quick local checks in Node.js environments; not a full user-journey framework |
| Bombardier | HTTP(S) throughput benchmark | CLI; Go implementation | Windows release binary or Go install | Useful alternative for compact CLI comparisons; choose HTTP client mode deliberately |
| Vegeta | Constant request-rate HTTP testing | CLI and Go library | Windows release binary; community Scoop manifest also exists | Useful when a controlled target rate matters |
| Fortio | HTTP load generation and latency analysis | CLI, server, Docker | Windows release ZIP / executable | Useful for repeatable load runs and its reporting UI |
| Apache JMeter | Complex protocol and test-plan scenarios | GUI-authored JMX plans; Java ecosystem | Native Windows ZIP and `jmeter.bat` | Use when test plans, plugins, or broad protocol coverage justify the JVM toolchain |
| Locust | User behavior and task-based workloads | Python | Native Python environment; `pip` or `uvx` | Useful for realistic user flows and Python-defined scenarios |
| Gatling | Test-as-code, CI load simulations | Java, Kotlin, Scala, JavaScript, TypeScript | JVM/build-tool or JS CLI on supported host | Strong choice for typed scenarios and build-integrated test suites |
| Siege | Traditional HTTP stress testing | CLI | Not native Windows; Cygwin/WSL | Low priority for Windows-native workflows |

### Tool choice defaults

- Start with **k6** when a reusable, version-controlled scenario and CI integration are required.
- Use **Autocannon** for a short, isolated HTTP/1.1 benchmark when Node.js is already available.
- Use **wrk through WSL2** when comparing against existing wrk baselines or reproducing a Linux-oriented benchmark.
- Use **Vegeta** when a fixed request arrival rate is central to the experiment.
- Use **Locust** when the workload is naturally expressed as user/task behavior in Python.
- Use **JMeter** or **Gatling** when their scenario, protocol, ecosystem, or reporting capabilities are specifically needed.
- Treat **winrk** as experimental rather than a standard dependency. Its published SourceForge release history is limited; do not infer parity with upstream wrk from the name.
- Do not install multiple tools merely to create a larger toolkit. Select one primary tool and add a second only when it answers a distinct measurement question.

## Windows installation reference

Prefer the project's existing package manager and approved machine bootstrap. Never silently install software or alter PATH/system policy. Ask before package-manager actions if the environment's policy requires approval.

### k6

WinGet:
```powershell
winget install k6 --source winget
k6 version
```

Alternatively use the official Windows installer or Docker:
```powershell
docker pull grafana/k6
docker run --rm -i grafana/k6 run - < .\loadtest.js
```

The WinGet manifest is community-maintained; the official k6 documentation also provides a Windows installer and standalone binaries.

### Autocannon

Requires Node.js:
```powershell
npm install --global autocannon
autocannon --version
autocannon -c 20 -d 15 http://127.0.0.1:3000/health
```

Use a bounded local smoke test first. Do not treat this short command as a representative production capacity test.

### wrk through WSL2

Install/build inside a Linux distribution:
```bash
sudo apt-get update
sudo apt-get install -y build-essential libssl-dev git
git clone https://github.com/wg/wrk.git
cd wrk
make
./wrk --version
```

A Windows-hosted service may be reachable from WSL through localhost in current WSL networking modes, but networking differs by WSL configuration. Verify connectivity with a low-volume request before benchmarking. Bind development services appropriately; do not disable host firewalls as a workaround.

### Bombardier

Download the Windows executable from the project's official GitHub Releases, verify the release/checksum where published, place it in a user-owned tools directory, and add that directory to the user's PATH only with approval. Alternatively, when Go is already installed:
```powershell
go install github.com/codesenberg/bombardier@latest
bombardier --version
```

### Vegeta

Use the Windows archive from the official project's GitHub Releases, verify checksums, extract `vegeta.exe`, and put it on PATH. A community Scoop manifest is also available; distinguish that packaging source from the upstream release.

### Fortio

Download the Windows ZIP from the official Fortio release page, verify the release asset, extract `fortio.exe`, and run it from a user-owned tools directory:
```powershell
.\fortio.exe version
```

### Apache JMeter

Download and extract the official binary ZIP, install a compatible Java runtime, and run:
```powershell
.\apache-jmeter\bin\jmeter.bat --version
```

For non-GUI execution, use `jmeter.bat -n -t <plan.jmx> -l <results.jtl>` and generate a report separately. Do not run load tests through the GUI for measurement.

### Locust

Use the project's Python environment. With uv available:
```powershell
uvx locust --version
```

Or install into a dedicated virtual environment:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install locust
locust --version
```

### Gatling

Use the project's supported Java/JVM build wrapper or the official JavaScript/TypeScript CLI workflow. Check the exact Gatling version and runtime requirements before generating a project. Prefer the build-tool wrapper committed with the test project over a machine-global CLI.

### winrk and Siege

- winrk: only consider the official project/SourceForge distribution after reviewing the source repository, release history, binary provenance, checksums, and test parity. Never download an installer from an unofficial mirror.
- Siege: do not present it as a native Windows tool. Use WSL/Cygwin only if compatibility is specifically required; otherwise choose a supported Windows-native alternative.

## Workload design

Before running a test, write a small experiment plan:

| Field | Required content |
|---|---|
| Objective | Question being answered, e.g. endpoint capacity, regression, saturation, or user-journey latency |
| Target | Explicit base URL, service, environment, and approved endpoints |
| Authorization | Owner/approver and permitted test window |
| Build identity | Commit SHA, build/version, deployment identifier if applicable |
| Workload | Arrival rate or concurrency, ramp profile, duration, request mix, think time |
| Data | Synthetic test identities/data, reset strategy, and cleanup |
| Limits | Maximum VUs/connections, RPS, duration, request count, and abort thresholds |
| Generator | Tool/version, host/OS, CPU/memory/network, and command |
| Measurements | Latency percentiles, throughput, errors, resource saturation, and relevant dependency metrics |
| Acceptance | Existing SLO/performance budget or explicitly approved threshold |
| Repetitions | Warm-up and repeated measured runs |
| Artifacts | Raw results, summarized report, logs, configuration, and checksums where practical |

### Workload types

- **Smoke:** very low traffic to validate connectivity, script correctness, and result collection.
- **Load:** expected normal or forecast traffic.
- **Stress:** controlled increase beyond expected load to identify saturation and failure behavior.
- **Spike:** abrupt increase to evaluate burst handling and recovery.
- **Soak:** sustained load to expose leaks, queue growth, resource exhaustion, or degradation.
- **Capacity:** gradual increase to identify the highest sustainable throughput under defined SLOs.

Do not conflate concurrent connections, virtual users, arrival rate, and requests per second. They are different workload controls.

## Execution lifecycle for agents

### 1. Discover

- Read project instructions, architecture, API contract, environment documentation, and current performance objectives.
- Detect language, runtime, package manager, service framework, existing load-test scripts, CI and deployment topology.
- Inspect available load tools without reading secrets or dumping environment values.
- Identify whether the test is local, isolated CI, staging, or production.

### 2. Plan

- State the performance question and choose one tool with a short rationale.
- Prefer existing scripts and dependencies.
- Define workload, duration, caps, abort conditions, test data, cleanup, and expected artifacts.
- Use synthetic accounts and data. Obtain explicit approval for production or externally hosted targets.

### 3. Baseline

- Verify the target with a single request or minimal smoke test.
- Record target health, generator health, service version, and environment.
- Run a warm-up that is excluded from measured results.
- Perform multiple comparable measured repetitions. Five or more is a useful initial minimum for comparative experiments, not a universal statistical guarantee.

### 4. Execute

- Start at low load and increase only through planned stages.
- Capture raw output and resource telemetry.
- Stop when an abort threshold is reached, errors rise sharply, the service becomes unhealthy, or the generator saturates.
- Never retry by automatically increasing traffic after a failed or overloaded run.
- Do not bypass authentication, rate limits, WAF controls, or production safeguards.

### 5. Analyze

Report, where available:
- request count and successful/failed request count;
- throughput and achieved arrival rate;
- p50, p90, p95, and p99 latency;
- timeouts, connection errors, HTTP status distribution;
- service CPU/memory, queue depth, database pool/connection pressure, cache behavior;
- load-generator CPU/memory/network and evidence of generator saturation;
- warm-up, run duration, repetitions, and variability.

Explain whether the bottleneck appears to be in the application, database, network, external dependency, or load generator. Do not infer causation from correlation alone.

### 6. Verify and report

- Compare like-for-like builds, data, environment, tool versions, and workload profiles.
- Use existing SLOs/performance budgets; do not invent acceptance thresholds after seeing results.
- Have a separate reviewer inspect the scenario, raw results, and interpretation.
- Record exact commands, versions, exit codes, result artifact paths, limitations, and whether the result is reproducible.
- Do not claim a performance improvement unless a valid comparable baseline and measured evidence exist.

## Safety and operational controls

- Never load test third-party/public targets without explicit authorization.
- Production testing requires a human-approved plan, traffic cap, time window, monitoring owner, abort procedure, and incident contact.
- Keep credentials in the approved secret mechanism. Do not put tokens, cookies, passwords, or authorization headers in committed scripts, command history, logs, or reports.
- Do not commit real customer data or raw sensitive payloads. Use synthetic or approved anonymized fixtures.
- Keep result artifacts private if they contain internal URLs, identifiers, traces, or payload fragments.
- Do not run high-concurrency tests from a developer workstation if they can disrupt normal development, VPN, local services, or shared networks.
- Do not use benchmark scripts as a denial-of-service tool.
- Do not automatically provision larger infrastructure or scale a service in response to a benchmark.
- Ask before changing firewall rules, machine limits, service configuration, deployment topology, or production settings.

## Suggested result format

```yaml
experiment:
  id: "<unique-id>"
  objective: "<question>"
  target_environment: "local | isolated-ci | staging | production"
  target_authorization: "<approved-by / reference>"
  application_commit: "<sha>"
  tool:
    name: "k6"
    version: "<observed-version>"
    host_os: "windows | linux | wsl2 | macos"
  workload:
    type: "smoke | load | stress | spike | soak | capacity"
    duration: "<measured-duration>"
    arrival_rate_or_concurrency: "<configured-value>"
    repetitions: 5
  measurements:
    requests_total: null
    requests_failed: null
    throughput_rps: null
    latency_p50_ms: null
    latency_p95_ms: null
    latency_p99_ms: null
    generator_saturated: null
  outcome:
    status: "not-run | passed | failed | inconclusive"
    acceptance_reference: "<SLO or budget>"
    evidence_paths: []
    limitations: []
```

Null means not measured; it must not be converted to zero. The sample is a reporting shape, not a validated machine schema.

## Implementation phases

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| P1 — Guidance | This guide and installable skill | Tool selection, Windows paths, workload design, safety, and evidence rules are documented |
| P2 — Project integration | Detect existing load-test setup and connect to project commands | No duplicate test framework; detected/declared/used/configured states remain distinct |
| P3 — Scenario templates | Minimal k6 and Autocannon examples, plus optional language-specific templates | Scripts are bounded, configurable, secret-free, and validated against a local fixture service |
| P4 — Evidence | Normalized run metadata and report adapter | Raw data retained; missing metrics remain null; reproducibility metadata included |
| P5 — CI integration | Opt-in, low-volume performance smoke job | No production traffic; explicit target allowlist; stable budgets and artifacts |
| P6 — Controlled pilot | Approved staging benchmark and independent review | Repeated runs, resource telemetry, abort behavior, and baseline comparison verified |

P1 is documentation/skill scope only. P2–P6 are proposals, not implemented runtime capabilities.

## Acceptance criteria for future implementation

- [ ] Agent detects project language, runtime, package manager, and existing test tooling from repository evidence.
- [ ] Agent selects a tool based on workload and host OS, not popularity.
- [ ] Windows install instructions distinguish native, WSL, Docker, and unsupported tools.
- [ ] The agent produces an experiment plan before generating traffic.
- [ ] Unsafe/unauthorized targets and unapproved production runs are blocked.
- [ ] Traffic, duration, concurrency, and request caps are explicit.
- [ ] Secrets and sensitive response bodies are excluded from source and artifacts.
- [ ] Baseline and measured runs use the same build and workload.
- [ ] Reports include latency percentiles, throughput, errors, generator saturation, and missing-data markers where available.
- [ ] A separate reviewer checks methodology and interpretation.
- [ ] CI uses a low-volume, opt-in test profile and never silently runs stress/soak tests.
- [ ] No infrastructure scaling, firewall change, deployment, or production action occurs without human approval.

## Authoritative references

- wrk installation and platform requirements: https://github.com/wg/wrk/blob/master/INSTALL
- k6 installation: https://grafana.com/docs/k6/latest/set-up/install-k6/
- Autocannon package and usage: https://www.npmjs.com/package/autocannon
- Bombardier source and installation: https://github.com/codesenberg/bombardier
- Vegeta source and releases: https://github.com/tsenart/vegeta
- Fortio installation: https://fortio.github.io/fortio-website/docs/getting-started/installation
- JMeter installation and execution: https://jmeter.apache.org/usermanual/get-started
- Locust installation: https://docs.locust.io/en/stable/installation.html
- Gatling installation: https://docs.gatling.io/reference/deploy/install-local/
- Gatling AI skills: https://docs.gatling.io/ai-plugins/skills/
- winrk project: https://github.com/fomalhaut88/winrk and https://sourceforge.net/projects/winrk/
- Siege platform support: https://www.joedog.org/siege/faq
