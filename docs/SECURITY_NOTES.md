# Security notes

This document summarizes the **security posture** encoded in the template and **operational practices** that keep it effective in production. It complements the root **README.md** with rationale and checklists.

## Configuration hygiene (environment variables)

- **All sensitive and environment-specific values** flow through **`django-environ`** from the process environment or optional **`backend/.env`** (never committed).
- **Production** (`config.settings.prod`) refuses to start without **`SECRET_KEY`**, **`ALLOWED_HOSTS`**, and **`DATABASE_URL`**—fail-fast reduces misconfigured deploys.
- **Optional tuning:** `LOG_LEVEL`, `DJANGO_LOG_LEVEL`, `DJANGO_REQUEST_LOG_LEVEL`, `USE_X_FORWARDED_HOST` (set when a trusted proxy sets `Host` / forwarding headers—only enable with a correct proxy configuration).

Document every new variable in **`backend/.env.example`**.

## Controls implemented in settings

| Control | Implementation | Notes |
|---------|----------------|--------|
| **Secrets & config** | `django-environ`, split settings | No secrets in Git; prod validates required keys. |
| **Login abuse** | django-axes (`AxesStandaloneBackend`, `AxesMiddleware`) | Tune `AXES_FAILURE_LIMIT` and `AXES_COOLOFF_HOURS`. |
| **Password storage** | Argon2 first in `PASSWORD_HASHERS` | Legacy hashes remain until users change passwords. |
| **Transport** | Prod: `DEBUG=False` (forced in `prod.py`), secure cookies, HSTS, `SECURE_SSL_REDIRECT` | TLS usually terminates at the proxy. **`SECURE_PROXY_SSL_HEADER`** is set **only** when **`TRUST_SSL_PROXY_HEADERS=true`** — safer default than always trusting `X-Forwarded-Proto`. |
| **CSRF** | `CsrfViewMiddleware`, `CSRF_TRUSTED_ORIGINS` | Required for session-backed browser POST flows. |
| **CORS** | django-cors-headers, explicit allow-list | Never enable global allow-all in production. |
| **Static files** | WhiteNoise; **compressed manifest** storage in prod | Content-hashed filenames reduce cache poisoning and support immutable caching at the CDN. Run **`collectstatic`** in CI/build. |
| **Headers** | `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS`, referrer policy, COOP | Add **CSP** at the proxy or via `django-csp` when you have a clear policy for third-party scripts. |
| **Rate limiting (example)** | `django-ratelimit` on health | Extend to sensitive routes; use **Redis** (or similar) for `CACHES` when multiple workers share counters. |
| **JWT** | SimpleJWT rotation + **`token_blacklist`** | Tune `JWT_ACCESS_MINUTES` / `JWT_REFRESH_DAYS`; never log refresh tokens. |

## Static file security (summary)

- **Development:** `StaticFilesStorage` + WhiteNoise middleware for convenience.  
- **Production:** `CompressedManifestStaticFilesStorage` ensures **hashed filenames** and **strict manifest**—missing assets fail at collect time, not silently in production.  
- **User uploads (`MEDIA_*`)** are not served by WhiteNoise; serve via object storage or a dedicated download path with **authz** checks—never as public static.

## Login protection (recommendations beyond the template)

| Layer | Recommendation |
|-------|----------------|
| **Operator accounts** | Enforce **MFA** at the IdP; restrict **admin** by VPN or allow-listed IPs where possible. |
| **Axes** | Monitor lockouts; set **`AXES_IPWARE_PROXY_COUNT`** when behind reverse proxies so IP attribution stays accurate. |
| **API auth** | Keep **DRF throttles** strict on `login` / `register`; add **WAF / gateway** rate limits for volumetric attacks. |
| **Session vs JWT** | Prefer **short access** lifetimes and **refresh rotation** (already on); document client storage rules (no localStorage for long-lived refresh tokens unless you accept the risk). |

## Defense in depth (outside Django)

- **Reverse proxy or API gateway** — TLS, bot management, geographic rules, request size limits.  
- **Secrets manager** — Database URLs, `SECRET_KEY`, third-party API keys.  
- **Dependency hygiene** — **`pip-audit`** in CI; subscribe to Django security releases.  
- **Backups & restore drills** — Especially before major migrations.

## Cookies and cross-site SPAs

- **`SESSION_COOKIE_HTTPONLY`** is enabled.  
- **`CSRF_COOKIE_HTTPONLY`** defaults to **false** to support common browser CSRF patterns; tightening requires an explicit strategy (document in **FRONTEND_PLAN.md**).

## Incident readiness (starter checklist)

- [ ] Runbooks for rotating `SECRET_KEY` and database credentials.  
- [ ] Centralized logging and alerts on 5xx and authentication anomalies.  
- [ ] Tested database backup and restore.  
- [ ] Security contacts and escalation path.

## Further reading

- [Django deployment checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)  
- [django-axes documentation](https://django-axes.readthedocs.io/)  
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
