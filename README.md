# Ibihub Bridge — Django Enterprise Template

Production-minded Django 6 layout for **Ibihub Bridge**: split settings, twelve-factor configuration, domain apps under `apps/`, and security controls suitable for regulated or high-trust deployments.

**Template charter:** this repository is a **starter template**—architecture, security defaults, conventions, and documentation—not a product codebase. Fork or copy it, then add **business features only in `apps/`** (or new apps), keeping `config/` thin.

---

## Project overview

This template is a **bridge** between product delivery and operational discipline: a small, opinionated codebase you can extend without fighting framework defaults. It targets teams that want:

- **Clear boundaries** — `config/` for project wiring, `apps/` for product domains (`core`, `users`, `billing`, `analytics`).
- **Environment-driven behavior** — `django-environ` loads `.env` at the backend root; `dev` and `prod` settings modules separate local ergonomics from deployment guarantees.
- **Security by default** — Argon2 password hashing, django-axes lockouts, CORS and CSRF explicitly configured, WhiteNoise for static assets in production, and HTTP hardening headers.

The default Django project package name is **`config`**. The custom user model lives in **`apps.users`** (`AUTH_USER_MODEL = "users.User"`).

**Contributing & quality:** see **`CONTRIBUTING.md`**. Local checks mirror CI: **`./scripts/dev-check.sh`** (from repo root).

---

## Features

| Area | What you get |
|------|----------------|
| **Settings** | `config/settings/base.py`, `dev.py`, `prod.py`; `manage.py` defaults to **dev**, WSGI/ASGI default to **prod** unless `DJANGO_SETTINGS_MODULE` overrides. |
| **Apps layout** | `apps/core` (shared `TimeStampedModel`, health check), `apps/users`, `apps/billing`, `apps/analytics`. |
| **Auth** | Custom `User` on `AbstractUser` + audit timestamps; admin wired with `UserAdmin`. |
| **Login protection** | **django-axes** — lockout after repeated failures, cool-off window, IP + username tracking. |
| **Passwords** | **Argon2** first in `PASSWORD_HASHERS`, with Django fallbacks for existing hashes until users rotate passwords. |
| **Cookies & CSRF** | `HttpOnly` session cookies, `SameSite` defaults, `CSRF_TRUSTED_ORIGINS` from environment; production forces secure cookies over HTTPS. |
| **CORS** | **django-cors-headers** — allow-list origins via `CORS_ALLOWED_ORIGINS`; credentials opt-in with `CORS_ALLOW_CREDENTIALS`. |
| **Static files** | **WhiteNoise** behind `SecurityMiddleware`; production uses **compressed manifest** storage (requires `collectstatic`). |
| **Security headers** | `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS = DENY`, `SECURE_REFERRER_POLICY`, `SECURE_CROSS_ORIGIN_OPENER_POLICY`; production adds **HSTS** (configurable) and TLS redirects. |
| **Rate limiting** | **django-ratelimit** available for views (example on `GET /api/core/health/`). See **Rate limiting** under Security below. |
| **REST API** | **Django REST Framework** + **Simple JWT** — register, login, refresh, and profile under **`/api/auth/`**; Argon2-backed users; refresh rotation with **token blacklist**. |

---

## Installation

### Prerequisites

- Python **3.12+** (template developed on 3.12)
- A virtual environment tool (`venv` is enough)

### Steps

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements/dev.txt
cp .env.example .env       # optional; edit values
python manage.py migrate
python manage.py createsuperuser
```

Runtime dependencies include **Django**, **django-environ**, **django-axes**, **argon2-cffi**, **django-cors-headers**, **WhiteNoise**, **django-ratelimit**, **djangorestframework**, and **djangorestframework-simplejwt**.

Dependencies are split under **`backend/requirements/`**: **`base.txt`** (runtime), **`dev.txt`** (CI + local tooling), **`prod.txt`** (runtime + **Gunicorn**). Root **`requirements.txt`** / **`requirements-dev.txt`** are thin shims for `pip install -r …`. Production images should use **`pip install -r requirements/prod.txt`** (or `base.txt` if you bring your own ASGI server).

---

## Ibihub Bridge CLI (optional)

The **`ibihub-cli/`** package installs the **`ibihub`** command to copy this template into a new folder (stdlib only). From the repository root:

```bash
pip install -e ./ibihub-cli   # or: pip install ./ibihub-cli
ibihub --version              # installed package version
ibihub doctor                 # Python, pip, Docker, Git — environment report
ibihub startproject my_api [--docker] [--postgres] [--jwt]
```

After **`startproject`**, the new project’s **`README.md`** gains a short **“From Ibihub Bridge CLI”** block (project name, UTC generation timestamp, tool attribution). Optional flags add Docker/Postgres/JWT scaffold files; override the template path with **`IBIHUB_TEMPLATE_ROOT`** when needed. Full command reference: **`ibihub-cli/README.md`**.

---

## Continuous integration

GitHub Actions workflow **`.github/workflows/ci.yml`** (on pushes and pull requests to `main` / `master`) installs **`requirements-dev.txt`**, then runs, from **`backend/`**:

1. **Flake8** (`flake8 --config flake8.ini --jobs 1 apps config`)  
2. **Bandit** at medium severity and confidence (`-ll -ii`) on `apps/` and `config/`  
3. **pip-audit** against `requirements/base.txt` (cache under `backend/.pip-audit-cache/`)  
4. **`python manage.py check`**  
5. **`python manage.py check --deploy`** with **`config.settings.prod`** and CI-only env (ephemeral `SECRET_KEY`, `.invalid` hosts, SQLite DB path, `SECURE_HSTS_PRELOAD=true`, `--fail-level WARNING`)  
6. **`python manage.py test`**

---

## Environment variables

Variables are read from **`backend/.env`** when present (see `config/settings/base.py`). Comma-separated lists map to Python lists (no spaces around commas unless part of the value).

| Variable | Purpose | Typical dev | Typical prod |
|----------|---------|-------------|--------------|
| `SECRET_KEY` | Django signing secret | Dev default in `dev.py` | **Required** — long random string |
| `DJANGO_DEBUG` | Debug mode | `true` | `false` |
| `ALLOWED_HOSTS` | Host header allow-list | `localhost,127.0.0.1` | Your real hostnames |
| `DATABASE_URL` | Default database | SQLite path | Postgres URL |
| `DJANGO_SETTINGS_MODULE` | Settings package | `config.settings.dev` (default in `manage.py`) | `config.settings.prod` |
| `CSRF_TRUSTED_ORIGINS` | Trusted origins for unsafe methods (include scheme) | Defaults in `dev.py` | `https://…` for SPA/API |
| `CORS_ALLOWED_ORIGINS` | Browser CORS allow-list | Defaults for common dev ports | **Exact** frontend origins |
| `CORS_ALLOW_CREDENTIALS` | `Access-Control-Allow-Credentials` | `false` unless you need cookies cross-site | `true` only with tight CORS |
| `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` | Send cookies only on HTTPS | `false` on HTTP localhost | `true` (set in `prod.py` when `DEBUG` is off) |
| `SESSION_COOKIE_SAMESITE` / `CSRF_COOKIE_SAMESITE` | CSRF/session isolation | `Lax` | `Lax` or `Strict` per product |
| `SECURE_SSL_REDIRECT` | Redirect HTTP→HTTPS | N/A | `true` (default in prod when not `DEBUG`) |
| `SECURE_HSTS_SECONDS` | HSTS `max-age` | N/A | e.g. `31536000` |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | HSTS subdomain flag | N/A | `true`/`false` |
| `SECURE_HSTS_PRELOAD` | HSTS preload list | N/A | optional `true` |
| `AXES_FAILURE_LIMIT` | Failed logins before lockout | `5` | tune per risk |
| `AXES_COOLOFF_HOURS` | Axes cool-off duration | `1` | tune |
| `CACHE_BACKEND` / `CACHE_LOCATION` | Django cache | LocMem defaults | Point to **Redis** for multi-worker rate limits |
| `JWT_ACCESS_MINUTES` | SimpleJWT access token lifetime | `15` | Lower for high-risk APIs |
| `JWT_REFRESH_DAYS` | SimpleJWT refresh token lifetime | `7` | Align with refresh UX and revocation policy |
| `LOG_LEVEL` / `DJANGO_LOG_LEVEL` / `DJANGO_REQUEST_LOG_LEVEL` | Console logging verbosity | `INFO` / `INFO` / `WARNING` | Raise request log level when debugging 4xx/5xx |
| `USE_X_FORWARDED_HOST` | Trust `X-Forwarded-Host` from proxy | `false` | `true` only behind a **correctly configured** trusted proxy |
| `TRUST_SSL_PROXY_HEADERS` | Set `SECURE_PROXY_SSL_HEADER` in **prod** | `false` | **`true`** when TLS terminates at your reverse proxy (prevents client spoofing when off) |

Copy **`backend/.env.example`** as a starting point and document any team-specific variables in your wiki.

---

## Running locally

```bash
cd backend
source venv/bin/activate
export DJANGO_SETTINGS_MODULE=config.settings.dev   # optional; manage.py default
python manage.py runserver
```

- Admin: `http://127.0.0.1:8000/admin/`
- Health (rate-limited example): `http://127.0.0.1:8000/api/core/health/`
- **JWT auth (JSON)** — `POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/refresh/`, `GET|PATCH /api/auth/profile/` (see **`docs/API_GUIDE.md`**)

If you use a **separate frontend dev server** (e.g. Vite on `5173`), dev settings already include common localhost origins for **CORS** and you can extend them via `.env`.

Dev **`ALLOWED_HOSTS`** includes **`testserver`** so Django’s test client and automated checks work without extra configuration.

---

## Production deploy

1. **Environment** — Set `DJANGO_SETTINGS_MODULE=config.settings.prod`, `SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASE_URL`, and HTTPS-aware **`CSRF_TRUSTED_ORIGINS`** / **`CORS_ALLOWED_ORIGINS`** if the UI is on another origin.
2. **TLS** — Terminate TLS at your load balancer or reverse proxy; keep `SECURE_PROXY_SSL_HEADER` (already set in prod when not debugging) so Django knows the client used HTTPS.
3. **Static files** — Run **`python manage.py collectstatic`** in CI or the image build; WhiteNoise serves from `STATIC_ROOT` using `CompressedManifestStaticFilesStorage`.
4. **Process** — Run Gunicorn/Uvicorn (ASGI) pointing at `config.wsgi:application` or `config.asgi:application`, with the same environment as the shell used for `collectstatic` and `migrate`.
5. **Database migrations** — `python manage.py migrate` against the production database before switching traffic.

Never enable `DJANGO_DEBUG` or commit `.env` in production.

---

## Security

### What is already enforced

- **Argon2** for new password hashes; older hashes remain readable until users change passwords.
- **django-axes** after `ModelBackend` in `AUTHENTICATION_BACKENDS`, with `AxesMiddleware` **last** in `MIDDLEWARE`.
- **CSRF** middleware on HTML forms and state-changing requests; trusted origins from configuration, not wildcards.
- **CORS** is **allow-list only** — there is no `CORS_ALLOW_ALL_ORIGINS` in this template.
- **Cookies** — `SESSION_COOKIE_HTTPONLY`; production sets secure flags when `DEBUG` is false.
- **WhiteNoise** — efficient static serving without exposing the app server to arbitrary filesystem reads for static assets.
- **Headers** — MIME sniffing protection, `X-Frame-Options: DENY`, referrer policy, and cross-origin opener policy defaults suitable for most APIs and server-rendered admin.

### Rate limiting

**In-app:** Use **`django-ratelimit`** on sensitive views (login wrappers, password reset, OTP, expensive queries). The health check demonstrates `@ratelimit(key="ip", rate="120/m", method="GET")`. For multi-node deployments, point **`CACHES['default']`** at **Redis** (add `django-redis` or your preferred backend) so counters are shared.

**At the edge:** Prefer **API gateway / reverse proxy** limits (nginx `limit_req`, Envoy, Cloudflare, AWS WAF) for volumetric protection and bot management.

**Django REST Framework** is enabled with **`AnonRateThrottle`** and **`UserRateThrottle`** defaults; tighten `DEFAULT_THROTTLE_RATES` or add scoped throttles for abusive clients. Keep **django-axes** for **session/admin login**; JWT login flows still hit Django’s `authenticate()` and participate in axes tracking where applicable.

### Ongoing hygiene

- Rotate `SECRET_KEY` only with a documented key-rotation runbook (sessions invalidate).
- Review **django-axes** lockouts and logs for credential-stuffing patterns.
- Subscribe to **Django security releases** and bump ranges in **`backend/requirements/base.txt`** deliberately.

---

## Team conventions

- **Imports** — Prefer absolute imports from the `apps` package (e.g. `from apps.core.models import TimeStampedModel`) so refactors and grep stay predictable.
- **Settings** — Do not branch on hostname inside Python; use **`DJANGO_SETTINGS_MODULE`** and environment variables. Shared defaults live in **`base.py`**; environment-specific overrides in **`dev.py`** / **`prod.py`** only.
- **New domains** — Add a package under **`apps/<domain>/`**, register `AppConfig` in `INSTALLED_APPS`, expose `urls.py` with an `app_name`, and include from `config/urls.py` under a versioned prefix (e.g. `api/v1/...`) when the API stabilizes.
- **Migrations** — One logical change per migration where possible; never edit applied migrations in shared environments.
- **Secrets** — Only in environment or a secret manager — never in Git, screenshots, or tickets.

---

## Repository layout (high level)

```text
backend/
  apps/                 # Domain Django apps
  config/               # Project settings, URLs, WSGI/ASGI
  manage.py
  requirements.txt          # → requirements/base.txt
  requirements-dev.txt     # → requirements/dev.txt
  requirements/
    base.txt
    dev.txt
    prod.txt
  .env.example
  flake8.ini
  pyproject.toml

../ibihub-cli/          # `ibihub --version`, `doctor`, `startproject <name> [--docker|--postgres|--jwt]`
  pyproject.toml
  src/ibihub/

../scripts/
  dev-check.sh          # flake8, bandit, pip-audit, Django check + tests

../infrastructure/
  README.md             # Optional deployment references
  docker-compose.example.yml

../.github/workflows/
  ci.yml                # GitHub Actions (lint, security audit, tests)

../docs/
  README.md             # Documentation index
```

See **`docs/PROJECT_STRUCTURE.md`** for the full map.

---

## License

Published under the **[MIT License](LICENSE)** (Copyright (c) 2026 Ibihub Bridge). See **`CONTRIBUTING.md`** for when MIT fits versus a private, counsel-reviewed license. Release history: **[`CHANGELOG.md`](CHANGELOG.md)**.

---

*Ibihub Bridge — Django Enterprise Template: structured defaults so your team can focus on product risk, not framework archaeology.*
