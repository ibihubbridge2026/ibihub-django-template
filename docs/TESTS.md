# Tests

This document describes how automated testing is expected to grow in the **Ibihub Bridge** template and how to run checks locally.

## Current state

- Each app under **`backend/apps/`** includes a **`tests/`** package ready for expansion.  
- **`config.settings.dev`** allows Django’s test client host **`testserver`** in **`ALLOWED_HOSTS`** by default.

There is no enforced test runner configuration in the template yet; choose **pytest** or Django’s built-in **`unittest`** discovery and commit the minimal configuration (for example `pytest.ini` or `[tool.pytest.ini_options]` in `pyproject.toml`) when you standardize.

## What to test first

| Layer | Focus |
|-------|--------|
| **Models** | Constraints, `clean()`, custom managers, and migration reversibility for risky data moves. |
| **Services** | Pure business logic with mocked I/O (database, HTTP clients, message queues). |
| **HTTP API** | Status codes, authz boundaries, validation errors, and pagination contracts. |
| **Security** | Rate limits, axes lockout behavior on repeated failures (integration or slow tests), CORS headers on representative responses. |

Keep unit tests fast; reserve integration tests for flows that need a real database or migrations.

## Running Django’s test discovery

From `backend/` with your virtual environment active:

```bash
python manage.py test
```

To target one app:

```bash
python manage.py test apps.core
```

## pytest (recommended addition)

Typical additions when adopting pytest:

- **`pytest-django`** — Django settings and database fixtures.  
- **`pytest-cov`** — Coverage reports in CI.  
- **`factory-boy`** — Readable object factories for models.

Example invocation after configuration:

```bash
pytest -q --maxfail=1
```

## Continuous integration

From the repository root, **`./scripts/dev-check.sh`** mirrors the CI quality gate (flake8, bandit, pip-audit, Django check, tests).

CI should, at minimum:

1. Install dependencies from **`requirements/dev.txt`** (or **`requirements-dev.txt`** at `backend/`).  
2. Run **Flake8** with **`flake8 --config flake8.ini`** (see **`backend/flake8.ini`**).  
3. Run **Bandit** (medium severity and above) and **pip-audit** (see **`.github/workflows/ci.yml`**).  
4. Run **`python manage.py check`**.  
5. Run **`python manage.py check --deploy`** with **`DJANGO_SETTINGS_MODULE=config.settings.prod`** and production-like environment variables (mirrored in **`.github/workflows/ci.yml`**).  
6. Run **`python manage.py test`** (or **`pytest`**).  
7. Optionally run **`python manage.py makemigrations --check --dry-run`** to catch missing migrations.

Document coverage thresholds and any allowed exclusions in your team wiki; keep **TESTS.md** as the index.

## Naming and layout conventions

- One test module per feature area (for example `apps/users/tests/test_models.py`).  
- Prefer descriptive test names that state intent: `test_user_email_normalization_strips_whitespace`.  
- Avoid coupling tests to implementation details that do not affect observable behavior.

Update this document when you add fixtures, snapshots, or contract tests against OpenAPI schemas.
