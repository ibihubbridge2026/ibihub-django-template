# Infrastructure (optional)

This folder holds **reference and optional** deployment material. The Django app remains fully runnable with only `backend/` and a database URL; nothing here is required for `manage.py runserver`.

## Contents

| Path | Purpose |
|------|---------|
| `docker-compose.example.yml` | Commented pattern for a local **PostgreSQL** service to mirror production. Copy to `docker-compose.yml` (gitignored by policy in your clone if you prefer) and adapt credentials. |

## Guidance

- **Python dependencies in images:** install from **`backend/requirements/prod.txt`** (runtime + Gunicorn) unless you supply your own application server.
- **Production** should use your organization’s standards (Kubernetes, ECS, Cloud Run, VM images). Keep secrets in a **secret manager**, not in compose files committed to Git.
- **TLS** and **rate limits** usually terminate at a reverse proxy or API gateway in front of Gunicorn/Uvicorn.
- Point health checks at **`GET /api/core/health/`** and ensure probe rates respect application throttles.

See **`docs/DEPLOYMENT.md`** for release steps and **`docs/SECURITY_NOTES.md`** for defense in depth.
