# Python Engineering Capability Matrix

Use only rows matching the discovered stack. Verification columns list candidates "when configured": run the project's existing command, never invent one.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| Packaging and environments | pyproject.toml, setup.cfg, requirements*.txt, uv.lock, poetry.lock, Pipfile.lock, .python-version | Supported interpreter range, dependency groups, lockfile discipline, reproducible installs, editable vs built installs, entry points | Existing install/sync command, build backend (hatch, setuptools, poetry, uv build), tox/nox |
| Typing and static analysis | mypy.ini, pyproject [tool.mypy]/[tool.pyright], py.typed, ruff/flake8 config | Gradual typing, Protocols, generics, strictness level already in use, no blanket ignores | Existing mypy/pyright, ruff/flake8, formatter (ruff format/black) |
| Testing | pytest.ini, conftest.py, tests/, tox/nox, coverage config | Fixtures, parametrization, isolation, markers for slow/integration tests, flaky-test avoidance, deterministic time and randomness | Existing pytest/unittest targets, coverage thresholds already enforced |
| FastAPI / Starlette | fastapi/starlette dependencies, routers, dependency overrides, lifespan handlers | Pydantic models at the boundary, dependency injection, async vs sync endpoints, lifespan resources, auth dependencies, OpenAPI contract stability | Existing pytest with TestClient/httpx, schema snapshot or contract tests |
| Django / DRF | manage.py, settings modules, apps, migrations, urls, serializers | App boundaries, ORM query counts (N+1), migrations safety, settings per environment, permissions, CSRF/session handling | Existing manage.py test/check/makemigrations --check, pytest-django |
| Flask | Flask app factory, blueprints, extensions | App factory and context, extension init order, config per environment, blueprint boundaries | Existing pytest with test client |
| Async and concurrency | asyncio, anyio, trio, gather/TaskGroup, threads, multiprocessing, GIL-bound work | Event-loop blocking, cancellation, timeouts, bounded concurrency, thread/process pools for CPU or blocking work, shutdown | Async-aware tests (pytest-asyncio/anyio), deterministic timing fakes |
| Persistence | SQLAlchemy, Django ORM, Alembic, asyncpg, psycopg, redis clients | Session/transaction scope, connection pooling, migrations, idempotent writes, N+1, async driver correctness | Existing migration check, integration tests on a disposable database |
| Background jobs | Celery, RQ, Dramatiq, arq, APScheduler config | Idempotent tasks, retries with backoff, acks and visibility timeouts, serialization format, result backend, task routing | Disposable-broker integration tests for retry and duplicate delivery |
| CLI and scripts | argparse/click/typer, console_scripts, __main__ | Exit codes, stdin/stdout contracts, config precedence, no import-time side effects | Existing CLI smoke tests |
| Data and ML-adjacent code | pandas/polars/numpy, notebooks, model artifacts, DVC/MLflow config | Reproducibility (seeds, pinned data versions), memory behaviour, schema validation, no large data or models committed, notebooks kept out of production paths | Existing unit tests on transformations, schema/contract checks |
| Security | bandit/pip-audit/safety config, auth code, deserialization, subprocess use | Input validation, unsafe deserialization, SQL/command injection, SSRF, secret handling, dependency vulnerabilities | Existing bandit/pip-audit or CI scanners when configured |
| Container and deployment | Dockerfile, Compose, gunicorn/uvicorn/hypercorn config, CI | Slim pinned base image, non-root user, multi-stage builds, worker count and timeouts, health checks, graceful shutdown, no dev dependencies in final image | Existing image build/lint/scan and smoke-test commands |

## Rules by area

### Packaging
Follow the manager already in use (uv, poetry, pip-tools, pip+venv). Add dependencies through that manager so the lockfile updates consistently, and justify each new runtime dependency. Keep dev, test and docs dependencies in separate groups.

### Async
Choose one concurrency model per service. A sync call in an async path (blocking DB driver, `requests`, CPU loop, file I/O at scale) must go to a thread/process pool or be replaced. Use structured concurrency (`TaskGroup`, `anyio` task groups) so child tasks cannot leak.

### API boundaries
Request and response models are the contract. Do not return ORM objects or internal exceptions. Map domain errors to explicit status codes and a stable error shape. Version breaking changes.

### Testing
Prefer fast unit tests for domain logic and a small number of integration tests against disposable infrastructure. Do not mock what you own more than needed; fake at the network and process edges. Property-based tests (hypothesis) only where the project already uses them.
