# API guide

This guide describes how HTTP APIs are organized in the **Ibihub Bridge template** today and how to extend them consistently—**not** product-specific business rules. **Django REST Framework** is installed with **Simple JWT** for bearer-token APIs alongside Django admin session authentication.

## Base URL and versioning

- **Current pattern** — Operational and domain routes use prefixes such as **`/api/core/`** and **`/api/auth/`** (JWT registration and login).  
- **Recommended evolution** — Introduce an explicit version prefix (`/api/v1/...`) before external clients depend on URLs, then freeze v1 while v2 is developed.

Document every externally visible path in this file or in OpenAPI / schema artifacts generated in CI.

## Authentication and sessions

- **Admin and session auth** — Django’s session middleware and CSRF protection apply to browser flows (admin, server-rendered forms).  
- **JWT (DRF)** — Default API authentication is **`JWTAuthentication`**. Clients send `Authorization: Bearer <access_token>`. Access and refresh lifetimes, rotation, and blacklist are configured in **`config/settings/base.py`** (`SIMPLE_JWT`). Environment overrides: **`JWT_ACCESS_MINUTES`**, **`JWT_REFRESH_DAYS`**.

Session CSRF does not apply to typical stateless JWT `POST`/`PATCH` calls with only the `Authorization` header; still use HTTPS and tight CORS when browsers hold tokens in memory.

## JWT auth endpoints (`/api/auth/`)

| Method | Path | Auth | Body (JSON) | Response |
|--------|------|------|-------------|----------|
| `POST` | `/api/auth/register/` | Public | `username`, `email`, `password`, `password_confirm`, optional `first_name`, `last_name` | `201` — created user fields (no tokens). |
| `POST` | `/api/auth/login/` | Public | `username`, `password` | `200` — `access`, `refresh`, and a compact `user` object. |
| `POST` | `/api/auth/refresh/` | Public | `refresh` | `200` — new `access` (and rotated `refresh` when rotation is enabled). |
| `GET` / `PATCH` | `/api/auth/profile/` | Bearer access | `PATCH`: partial profile (`email`, `first_name`, `last_name`) | Current user; `username` and `id` are read-only. |

URL names for `reverse()` live in the **`users`** namespace (for example `users:login`).

## CORS and CSRF (browser clients)

- **CORS** — Allowed origins come from **`CORS_ALLOWED_ORIGINS`** (comma-separated, full scheme and host). Credentials are opt-in via **`CORS_ALLOW_CREDENTIALS`**.  
- **CSRF** — For unsafe methods from browser apps on another origin, set **`CSRF_TRUSTED_ORIGINS`** to matching `https://` origins.

SPA and mobile native clients have different threat models; document your chosen approach per client type.

## Other public endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/core/health/` | Liveness / readiness style check; rate-limited per IP (`django-ratelimit`). |

Additional routes under `apps.billing` and `apps.analytics` should be registered in each app’s `urls.py` and summarized here when they become stable.

## Request and response conventions

Use these conventions for new JSON endpoints unless a house standard overrides them.

1. **Content type** — `application/json` for JSON request bodies where applicable.  
2. **Errors** — Prefer consistent problem shapes: machine-readable `code`, human-readable `message`, optional `details` for field errors. HTTP status codes should match semantics (400 validation, 401 unauthenticated, 403 forbidden, 404 missing, 409 conflict, 429 throttled, 5xx server).  
3. **Pagination** — For list endpoints, use cursor or page/limit parameters and document totals and next links if applicable.  
4. **Idempotency** — For mutating operations triggered by retries (payments, provisioning), support idempotency keys where appropriate.

## Rate limiting

Sensitive endpoints (login, password reset, search, exports) should use **`django-ratelimit`** or DRF throttles. The health endpoint demonstrates a simple IP-based limit; tune or remove for high-frequency probes if your orchestration requires it.

DRF defaults in this template include **`AnonRateThrottle`** and **`UserRateThrottle`** (see `REST_FRAMEWORK` in `base.py`). Tighten `DEFAULT_THROTTLE_RATES` or add scoped throttles for authentication routes under heavy abuse.

See **SECURITY_NOTES.md** for defense in depth at the edge.

## OpenAPI (recommended next step)

For partner and internal frontends, generate **OpenAPI 3** from DRF (spectacular) or Django Ninja and publish:

- `docs/openapi.yaml` in CI, or  
- A versioned artifact attached to releases.

Keep the human-readable **API_GUIDE.md** as the narrative companion to generated schemas.
