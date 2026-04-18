# Ibihub Bridge — documentation index

| Document | Audience | Contents |
|----------|----------|----------|
| [**PROJECT_STRUCTURE.md**](PROJECT_STRUCTURE.md) | All developers | Repository map, separation of concerns, where to add code. |
| [**SECURITY_NOTES.md**](SECURITY_NOTES.md) | Backend / SRE / security | Controls in settings, env hygiene, static files, login hardening, incident checklist. |
| [**API_GUIDE.md**](API_GUIDE.md) | API consumers & backend | JWT auth routes, CORS/CSRF, conventions, rate limits. |
| [**TESTS.md**](TESTS.md) | All contributors | Test expectations, CI alignment, `scripts/dev-check.sh`. |
| [**DEPLOYMENT.md**](DEPLOYMENT.md) | SRE / release | Build, migrate, `check --deploy`, process managers, rollback. |
| [**BACKEND_OVERVIEW.md**](BACKEND_OVERVIEW.md) | Backend developers | Entry points, settings layers, dependency overview. |
| [**FRONTEND_PLAN.md**](FRONTEND_PLAN.md) | Frontend / full-stack | CORS, CSRF, and auth alignment for SPAs and mobile. |

**CLI (copy template into a new folder):** [**`ibihub-cli/README.md`**](../ibihub-cli/README.md) — `ibihub --version`, `ibihub doctor`, `ibihub startproject …` (optional Docker/Postgres/JWT flags; generated project **README** annotated).

The canonical quick start remains the root [**README.md**](../README.md).
