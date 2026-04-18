# Frontend plan

This repository is currently **backend-centric**. This document captures a practical plan for introducing or integrating a frontend without compromising security or deployment clarity.

## Goals

1. **Clear contract** — The UI consumes documented HTTP APIs (see **API_GUIDE.md**); the backend does not embed business rules in templates except where intentionally chosen for admin or internal tools.

2. **Aligned environments** — Local development uses explicit **CORS** and **CSRF** origins (`config/settings/dev.py` seeds common localhost ports). Production uses strict allow-lists from environment variables.

3. **Predictable auth** — Choose one primary model per surface: session cookies for same-site apps, or tokens for SPAs and mobile clients. Document cookie names, refresh strategy, and logout behavior.

## Recommended stacks (pick one track)

| Track | When it fits | Backend implications |
|-------|----------------|----------------------|
| **SPA (React / Vue / Svelte)** | Rich client, API-first | CORS + CSRF trusted origins; consider DRF or Ninja for JSON APIs; optional JWT with refresh rotation. |
| **Next.js / Nuxt** | SEO + app hybrid | Same as SPA for client-side data fetching; server-side calls may use internal network paths without CORS. |
| **Mobile (React Native / Flutter)** | Native clients | No browser CORS; token auth; attestation and refresh policies documented in security notes. |

## Local development workflow

1. Run Django on **`http://127.0.0.1:8000`** (or your chosen port).  
2. Run the frontend dev server on its default port (for example **3000** or **5173**).  
3. Extend **`CORS_ALLOWED_ORIGINS`** and **`CSRF_TRUSTED_ORIGINS`** in `.env` if you introduce a new origin or port.  
4. For cookie-based auth across origins, prefer **same-site deployment** (reverse proxy serving API and static UI under one site) over complex third-party cookie setups.

## Repository layout (future)

A common monorepo addition:

```
frontend/           # or web/, client/
  package.json
  src/
```

Alternatively, keep the frontend in a separate repository and version the API with **OpenAPI** contracts.

## Delivery checklist (starter)

- [ ] API base path and versioning policy agreed with backend.  
- [ ] Authentication mechanism chosen and documented.  
- [ ] CORS and CSRF origins listed for dev, staging, and production.  
- [ ] Error and loading UX patterns defined for 401 / 403 / 429 / 5xx.  
- [ ] CI runs lint, unit tests, and (if applicable) E2E smoke against a disposable API.

Update this checklist as Ibihub Bridge product requirements solidify.
