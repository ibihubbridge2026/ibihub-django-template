# Backend overview

This backend is a **Django 6** application configured for **twelve-factor** style deployment: configuration from the environment, split settings modules, and explicit security defaults.

## Runtime entry points

| Entry | Default settings | Typical use |
|-------|-------------------|-------------|
| `manage.py` | `config.settings.dev` | Local development, migrations, `createsuperuser`. |
| `config.wsgi:application` | `config.settings.prod` (unless overridden) | Gunicorn / uWSGI. |
| `config.asgi:application` | `config.settings.prod` (unless overridden) | Uvicorn / Daphne / Channels. |

Override behavior with **`DJANGO_SETTINGS_MODULE`** and a populated **`.env`** file at `backend/.env`.

## Configuration layers

- **`config/settings/base.py`** — Installed applications, middleware order, authentication backends (including django-axes), password hashers (Argon2 first), CORS and CSRF defaults, static and media storage, cache, and security headers shared by all environments.

- **`config/settings/dev.py`** — Developer-friendly defaults: SQLite unless `DATABASE_URL` is set, relaxed secure cookies on HTTP, common localhost CORS and CSRF origins, `testserver` in `ALLOWED_HOSTS` for Django’s test client.

- **`config/settings/prod.py`** — **`DEBUG` is always `False`**, required `SECRET_KEY` / `ALLOWED_HOSTS` / `DATABASE_URL`, opt-in **`TRUST_SSL_PROXY_HEADERS`** for `SECURE_PROXY_SSL_HEADER`, secure cookies, HSTS, SSL redirect, and WhiteNoise **compressed manifest** static storage.

## Data and auth

- **Custom user** — `apps.users.models.User` extends Django’s `AbstractUser` with shared timestamp fields from `apps.core.models.TimeStampedModel`. Always use `get_user_model()` in new code instead of importing `User` directly where the swappable model pattern matters.

- **Migrations** — Live under each app’s `migrations/` package. Run `python manage.py makemigrations` after model changes and commit resulting files.

## Dependencies (summary)

Core libraries are listed in **`backend/requirements/base.txt`**; CI and contributors use **`backend/requirements/dev.txt`**; production images typically use **`backend/requirements/prod.txt`** (includes Gunicorn). Shims **`requirements.txt`** / **`requirements-dev.txt`** exist at `backend/` for convenience. Lint configuration is **`backend/flake8.ini`**; run **`./scripts/dev-check.sh`** from the repo root before opening a PR.

## Operational endpoints

- **Health** — `GET /api/core/health/` returns a small JSON payload and demonstrates IP-based rate limiting. Use it for load balancer and Kubernetes probes.

## Extending the backend

1. Add serializers, services, and views under the relevant **`apps/<domain>/`** package.
2. Keep cross-domain imports minimal; prefer events, tasks, or explicit service facades when domains must coordinate.
3. Register new URL modules in **`config/urls.py`** under a versioned prefix when the public API stabilizes (`api/v1/...`).

For HTTP contract details aimed at client developers, see **API_GUIDE.md**. For production rollout, see **DEPLOYMENT.md**.
