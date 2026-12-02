# Architecture comparison record

## Compared versions

- Baseline:
- Candidate:
- Commit SHAs:
- Date:
- Runtime/framework versions:
- Hardware/OS:
- Dataset and seed:
- Workload and concurrency:
- Commands:

## Behavioral parity

| Scenario | Baseline | Candidate | Evidence |
|---|---|---|---|
| Create valid order | | | |
| Reject inactive product | | | |
| Reject insufficient stock | | | |
| Handle payment failure | | | |
| Cancel and release inventory once | | | |
| Retry idempotent command | | | |
| Read order details | | | |
| Generate sales report | | | |

## Measurements

| Metric | Baseline | Candidate | Repetitions/raw file |
|---|---:|---:|---|
| p50 latency | | | |
| p95 latency | | | |
| p99 latency | | | |
| Throughput | | | |
| Error rate | | | |
| CPU | | | |
| Peak memory | | | |
| DB queries/request | | | |
| Queue lag (if applicable) | | | |
| Test runtime | | | |

## Qualitative trade-offs

| Dimension | Baseline | Candidate | Evidence |
|---|---|---|---|
| Change complexity | | | |
| Test isolation | | | |
| Deployment complexity | | | |
| Failure recovery | | | |
| Data consistency | | | |
| Operational burden | | | |

## Interpretation

- What improved:
- What regressed:
- What stayed equivalent:
- Confounding factors:
- Sample size and limitations:
- Recommendation:
- Scenarios where the simpler design is preferable:
