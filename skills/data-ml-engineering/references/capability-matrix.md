# Data and ML Engineering Capability Matrix

Use only rows matching the discovered stack. Verification columns list candidates "when configured": run the project's existing command, never invent one.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| Orchestration | Airflow DAGs, Dagster/Prefect definitions, cron or workflow YAML | Idempotent tasks, retries with backoff, backfills, dependency and SLA definitions, no heavy work at import time | Existing DAG parse/import check, task-level tests, dry-run of a single partition |
| Batch and SQL transforms | dbt project, SQL models, Spark/Beam/pandas/polars jobs | Partitioning, incremental logic, join keys and duplicates, time zones, memory behaviour, deterministic ordering | Existing dbt test/compile, unit tests on transformations with small fixtures |
| Streaming | Kafka/Kinesis/PubSub consumers, Flink/Spark streaming | Exactly-once vs at-least-once, ordering, late data, dead-letter handling, offset and checkpoint management | Disposable-broker integration tests for replay and duplicates |
| Data quality and contracts | Great Expectations, dbt tests, pandera, schema files | Schema, nullability, ranges, uniqueness, freshness, contract versioning, quarantine of bad rows | Existing expectation/test suites, schema diff in CI |
| Storage and formats | Parquet/Delta/Iceberg, warehouse DDL, object-store layout | Partition keys, schema evolution, small-file problem, compression, retention, backward-compatible changes | Existing migration or DDL checks on a disposable dataset |
| Notebook to production | `.ipynb`, jupytext, nbstripout, scripts/ or src/ modules | Extract logic into modules with tests, parameterise paths, strip outputs, remove hidden state and ordering dependence | Existing tests on extracted modules, notebook execution check when configured |
| Features and training | Feature code, training scripts, config (Hydra/YAML), seeds | Train/serve skew, leakage, time-based splits, deterministic seeds, config-driven runs, resource limits | Existing unit tests, small-sample training smoke run |
| Model evaluation | Eval scripts, metric definitions, held-out sets, benchmarks | Metric fit to the decision, baseline comparison, confidence intervals, subgroup slices, calibration, regression gates on release | Existing eval command on a pinned dataset version, recorded thresholds |
| Experiment tracking and registry | MLflow, W&B, DVC, model registry config | Run metadata (code, data, params), artifact lineage, stage promotion, immutable model versions | Existing registry/tracking checks; confirm run is reproducible from recorded metadata |
| Serving and MLOps | Model server, batch scoring job, container, CI/CD for models | Versioned artifacts, input validation, latency and memory budgets, canary or shadow rollout, rollback to previous model | Existing serving tests, contract tests, load test when configured |
| Monitoring | Drift, data-quality and prediction-quality dashboards, alerts | Input and output drift, label delay, performance decay, alert thresholds, retraining triggers with human approval | Existing monitoring config validation; record that production dashboards were not inspected if unavailable |
| Privacy and governance | PII inventories, access policies, retention config, consent flags | Minimisation, pseudonymisation, access control, retention and deletion, lineage, no PII in logs, features or model artifacts | Existing privacy/lint scanners when configured; never use real data in tests |

## Rules by area

### Pipelines
Prefer idempotent, partition-scoped writes over append. A rerun of any window must produce the same output. Keep orchestration thin: tasks call tested library code.

### Reproducibility
Every reported result must name the code revision, data version, dependency lock, seed and configuration. If any is missing, say the result is not reproducible.

### Evaluation
Compare against a simple baseline and the current production model on the same data. State the decision the metric supports. A better aggregate metric with a worse critical subgroup is not a pass without explicit sign-off.

### Privacy
Treat any column that can identify a person as sensitive until classified. Do not copy production data to notebooks, tickets, prompts or logs. Deletion requests must reach derived datasets, features and, where required, retrained models.
