---
name: python-engineering
description: "Design, implement and verify Python services, libraries and data/ML-adjacent backends: packaging, typing, FastAPI/Django/Flask, async, testing, security and deployment, driven by the target repository's own tooling. Use after technology discovery when an approved task changes Python code such as web APIs, workers, CLIs, libraries or scripts."
---

# Python Engineering

Use this skill **after technology discovery** when an approved task changes Python code: web APIs, workers, CLIs, libraries or scripts. It complements `polyglot-application-engineering` (cross-language, messaging, DevOps) and `backend-stack-engineering` (service design); it does not replace repository discovery.

## Required workflow

1. Read the project's README, contributing/architecture notes and approved scope.
2. Detect the toolchain from evidence, never from habit: `pyproject.toml`, `setup.cfg`, `requirements*.txt`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `.python-version`, `tox.ini`, `noxfile.py`, CI config.
3. Select only the applicable sections of `references/capability-matrix.md`.
4. State the interpreter version, framework version, data contracts, failure modes and operational needs before changing code.
5. Reuse the existing layout, dependency manager and conventions. Do not switch package managers, add frameworks, bump the interpreter or install dependencies solely because this skill mentions them.
6. Verify with the repository's own commands (tests, type check, lint, build). Record exact commands, versions and exit codes. Mark unavailable tools as not configured, never as passed.

## Guardrails

- Pin and respect the supported Python versions; check the syntax and stdlib features you use exist there.
- Keep dependencies declared in the project's manifest and lockfile; never `pip install` into the system interpreter or edit a lockfile by hand.
- Type annotations follow the project's checker (mypy, pyright); do not add `Any`, `# type: ignore` or blanket `noqa` to silence errors without a reason.
- Never block the event loop in async code; do not mix sync DB drivers into async handlers. Bound concurrency, set timeouts, propagate cancellation.
- Validate all external input at the boundary (Pydantic, dataclasses with validation, serializers). Never use `pickle`, `eval`, `exec`, `yaml.load` without a safe loader, `subprocess(shell=True)` or string-built SQL on untrusted input.
- Database changes need a migration (Alembic/Django) that is reversible or explicitly documented as not; keep transactions short and explicit.
- Secrets come from the environment or a secret manager; never read or commit `.env` contents, credentials or production data.
- Tests are deterministic: no network, wall-clock or ordering dependence; use fixtures and fakes at module boundaries.

## Completion report

Report detected evidence, design decisions, files changed, the exact verification commands and results, unresolved compatibility questions, security/operational risks and rollback. Generated code or a clean import is not proof of readiness.
