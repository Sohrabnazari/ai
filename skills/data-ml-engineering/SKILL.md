---
name: data-ml-engineering
description: Design, implement and verify data pipelines, notebook-to-production work, model evaluation, MLOps, reproducibility and data privacy, driven by the target repository's own tooling and data contracts. Use after technology discovery when an approved task changes data pipelines, feature or training code, model evaluation, model serving or experiment tracking.
---

# Data and ML Engineering

Use this skill **after technology discovery** when an approved task changes data pipelines, feature or training code, model evaluation, model serving or experiment tracking. It complements `python-engineering` (language and packaging), `backend-stack-engineering` (serving APIs) and `devops-engineering` (CI/CD and infrastructure); it does not replace repository discovery.

## Required workflow

1. Read the project's README, data/model documentation, architecture notes and approved scope.
2. Detect the stack from evidence, never from habit: orchestrator DAGs (Airflow, Dagster, Prefect), dbt projects, Spark/Beam jobs, notebooks, `dvc.yaml`, MLflow/W&B config, model registries, feature stores, `pyproject.toml`, lockfiles, CI config.
3. Select only the applicable sections of `references/capability-matrix.md`.
4. State data sources, schemas, volumes, freshness needs, evaluation metric, failure modes and privacy classification before changing code.
5. Reuse the existing orchestrator, storage layout and conventions. Do not switch frameworks, add a feature store, retrain models or install dependencies solely because this skill mentions them.
6. Verify with the repository's own commands (unit tests on transformations, schema checks, pipeline dry runs, evaluation scripts). Record exact commands, versions, data snapshot identifiers and exit codes. Mark unavailable tools as not configured, never as passed.

## Guardrails

- Never read, print or commit real personal data, production extracts, credentials or `.env` contents. Use synthetic or approved sample data for tests and examples.
- Pipelines are idempotent and re-runnable: deterministic outputs for the same inputs, partitioned or upsert writes, no append-only side effects without a dedupe key.
- Validate schema, nullability, ranges and freshness at pipeline boundaries; fail loudly or quarantine bad rows, never silently coerce.
- Reproducibility: pin dependencies, seeds, data snapshot or version, code revision and configuration for every training and evaluation run.
- Prevent leakage: split by time or entity before feature engineering; fit transforms on training data only; never tune on the test set.
- Report evaluation with the metric, dataset version, baseline and uncertainty; do not claim improvement from a single run or an unrepresentative split. Check subgroup performance where harm is plausible.
- Notebooks are exploration, not production: move reusable logic into tested modules, strip outputs and secrets before commit, and do not commit large data or model binaries.
- Model changes ship behind a registry version, a rollback target and monitoring for drift and quality; destructive backfills and retraining on production data need explicit approval.
- Respect retention, consent, minimisation and access rules for personal data; record lineage for sensitive datasets.

## Completion report

Report detected evidence, data and model assumptions, files changed, exact verification commands and results, data snapshot and seeds used, evaluation numbers with baseline, privacy and operational risks, and rollback. Generated code, a notebook that runs once or a single good metric is not proof of readiness.
