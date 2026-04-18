# Deployment

This guide describes how to take the **Ibihub Bridge Django Enterprise Template** from a development checkout to a **production-ready** deployment. Adapt names and platforms to your organization’s standards.

## Preconditions

- **Python 3.12+** on the build image and runtime image (or host).  
- A **PostgreSQL** (or other supported) database for production; avoid SQLite beyond local experiments.  
- A **reverse proxy** or load balancer that terminates TLS and forwards `X-Forwarded-Proto: https` when appropriate.

## Environment variables (production)

Set at least:

| Variable | Requirement |
|----------|-------------|
| `DJANGO_SETTINGS_MODULE` | `config.settings.prod` |
| `SECRET_KEY` | Long, random, unique per environment |
| `ALLOWED_HOSTS` | Comma-separated hostnames served by this deployment |
| `DATABASE_URL` | Production database URL understood by `django-environ` |
| `CSRF_TRUSTED_ORIGINS` | Full origins (`https://…`) for browser clients that POST across sites |
| `CORS_ALLOWED_ORIGINS` | If browsers call the API from other static origins |

Optional but common:

- `SECURE_SSL_REDIRECT`, `SECURE_HSTS_*` — already defaulted in prod settings; override only when you know the implications.  
- `CACHE_BACKEND` / `CACHE_LOCATION` — point to **Redis** when using distributed rate limits or shared caches.

Never set `DJANGO_DEBUG=true` in production.

## Build steps

Run from **`backend/`** (or equivalent working directory in the container build stage):

```bash
pip install --no-cache-dir -r requirements/prod.txt
python manage.py collectstatic --noinput
```

Use **`requirements/base.txt`** only if your image already includes a different WSGI/ASGI server (for example Uvicorn) and you manage it separately.

`collectstatic` is required because production uses **WhiteNoise** with **`CompressedManifestStaticFilesStorage`**.

## Release steps

1. Apply migrations against the target database:

   ```bash
   python manage.py migrate --noinput
   ```

2. Run a quick sanity check:

   ```bash
   python manage.py check --deploy
   ```

   Address reported warnings where they apply to your topology (for example TLS behind a proxy).

3. Start the application process (example with Gunicorn):

   ```bash
   gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
   ```

   For ASGI stacks, use `config.asgi:application` with Uvicorn or your platform’s worker model.

## Container and orchestration notes

- **Immutable images** — Bake code and collected static files into the image; inject secrets at runtime.  
- **Health checks** — Point orchestrators at **`GET /api/core/health/`**; ensure probe frequency respects rate limits or exempt probes at the proxy if needed.  
- **Graceful shutdown** — Configure worker timeout and graceful stop so in-flight requests complete during rollouts.

## Rollback

- Keep **database migrations** backward compatible for one release when possible, or maintain a documented rollback migration path.  
- Keep previous container images available for fast reverts.

## Staging

Mirror production as closely as possible: same settings module shape, TLS on, realistic `ALLOWED_HOSTS` and CORS origins, and anonymized production-like data where policy allows.

For day-to-day developer setup, see the root **README.md**; for security rationale, see **SECURITY_NOTES.md**. For the repository map and optional infra samples, see **PROJECT_STRUCTURE.md** and **`infrastructure/README.md`**.
