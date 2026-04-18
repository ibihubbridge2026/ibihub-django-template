# Changelog

All notable changes to the **Ibihub Bridge Django Enterprise Template** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html) for **template releases** (bump when architecture, security defaults, or developer contract change materially).

## [1.0.0] — 2026-04-18

First stable template release: production-minded Django 6 layout with split settings, security-by-default, documented operations, and automated quality gates—**no product business logic** beyond thin scaffolds.

### Architecture

- **Split Django settings** — `config/settings/base.py`, `dev.py`, and `prod.py` with `django-environ`; `manage.py` defaults to **dev**, WSGI/ASGI default to **prod** unless overridden.
- **Project vs domain separation** — `backend/config/` for URLs, ASGI/WSGI, and settings only; **`backend/apps/`** for pluggable domains (`core`, `users`, `billing`, `analytics` scaffolds).
- **Custom user model** — `AUTH_USER_MODEL = "users.User"` with shared timestamps from `apps.core`.
- **Requirements layout** — `backend/requirements/base.txt`, `dev.txt`, `prod.txt` (runtime, CI/tooling, runtime + Gunicorn); root **`requirements.txt`** / **`requirements-dev.txt`** as thin shims.
- **Static and templates** — `STATICFILES_DIRS`, landing page under `templates/`, WhiteNoise-ready static layout.
- **Optional infrastructure docs** — `infrastructure/` with commented compose example and README (no mandatory Docker coupling).
- **Scripts** — `scripts/dev-check.sh` for a single local quality gate aligned with CI.

### Security

- **Production module hardening** — `DEBUG` forced **`False`** in `prod.py`; fail-fast for `SECRET_KEY`, `ALLOWED_HOSTS`, and `DATABASE_URL`.
- **Trusted proxy** — `SECURE_PROXY_SSL_HEADER` enabled only when **`TRUST_SSL_PROXY_HEADERS=true`** to reduce spoofing risk on direct-to-app deployments.
- **Transport and cookies** — `SECURE_SSL_REDIRECT`, HSTS options, secure session/CSRF cookies in production; `USE_X_FORWARDED_HOST` and related knobs via environment.
- **Passwords** — Argon2 first in `PASSWORD_HASHERS` with Django fallbacks for legacy hashes.
- **Login abuse** — django-axes (`AxesStandaloneBackend`, `AxesMiddleware` last).
- **CSRF and CORS** — Explicit allow-lists from environment; no global CORS allow-all.
- **JWT** — Django REST Framework + SimpleJWT with refresh rotation and **token blacklist**; throttling defaults for anon/authenticated API traffic.
- **Static files** — WhiteNoise; **compressed manifest** storage in production for fingerprinted assets.
- **HTTP headers** — `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS`, referrer policy, COOP defaults; configurable via env where appropriate.
- **Rate limiting example** — `django-ratelimit` on the health endpoint as a pattern for sensitive routes.
- **Dependency audit** — `pip-audit` against the runtime requirement set in CI and `dev-check.sh`.
- **Security linting** — Bandit (medium+ severity/confidence) on `apps/` and `config/` in CI.

### Documentation

- **Root `README.md`** — Overview, features, installation, environment table, CI summary, license pointer.
- **`CONTRIBUTING.md`** — Template-only contribution rules, local setup, quality gate, license guidance (MIT vs private).
- **`docs/README.md`** — Index of all technical documents.
- **`docs/PROJECT_STRUCTURE.md`** — Repository map and design rules.
- **`docs/SECURITY_NOTES.md`** — Controls, env hygiene, static/media guidance, login-hardening recommendations, incident checklist.
- **`docs/API_GUIDE.md`** — JWT routes, CORS/CSRF notes, conventions.
- **`docs/TESTS.md`** — Testing expectations and alignment with CI / `dev-check.sh`.
- **`docs/DEPLOYMENT.md`** — Build, migrate, `check --deploy`, process managers, rollback, staging.
- **`docs/BACKEND_OVERVIEW.md`** and **`docs/FRONTEND_PLAN.md`** — Supporting narratives for backend entry points and frontend alignment.
- **`backend/.env.example`** — Documented variables for local and production-like configuration.
- **`infrastructure/README.md`** — Scope and non-goals for optional deployment material.

### CI/CD

- **GitHub Actions** — `.github/workflows/ci.yml` on `main` / `master` pushes and pull requests with least-privilege `contents: read`.
- **Dependency install** — `requirements-dev.txt` (shim to `requirements/dev.txt`) for lint and test tooling.
- **Flake8** — `flake8 --config flake8.ini --jobs 1` over `apps/` and `config/`.
- **Django checks** — `manage.py check` plus **`manage.py check --deploy`** under **`config.settings.prod`** with ephemeral `SECRET_KEY`, `.invalid` placeholder hosts, SQLite URL, `SECURE_HSTS_PRELOAD=true`, and **`--fail-level WARNING`**.
- **Tests** — `manage.py test` in CI.
- **pip cache** — Declared paths for requirements shims and `requirements/*.txt` files.

### Coding standards

- **Flake8** — Central config in `backend/flake8.ini` (line length 100, migration exclusions, per-file ignores for intentional `F405` in split settings).
- **Cursor rules** — `.cursorrules` plus `.cursor/rules/*.mdc` for core engineering, security-first backend work, and mandatory tests for behavior changes.
- **Editor defaults** — Root `.editorconfig` for UTF-8, LF, and indentation consistency.
- **Bandit** — Automated static analysis for common security anti-patterns in application code.
- **Python imports** — Convention: prefer absolute `apps.*` imports for domain code.

When you tag **`v1.0.0`** in your hosting platform, add a compare or release URL below for traceability (optional):

```text
[1.0.0]: https://github.com/<org>/<repo>/releases/tag/v1.0.0
```
