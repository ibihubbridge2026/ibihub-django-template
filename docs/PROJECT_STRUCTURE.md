# Project structure

This document is the **map of the Ibihub Bridge Django Enterprise Template**. It explains separation of concerns so a new team can adopt the layout without redesigning folders or settings.

## Repository root

| Path | Responsibility |
|------|----------------|
| **`README.md`** | Quick start, feature summary, environment table, CI overview. |
| **`CONTRIBUTING.md`** | How to contribute to the *template* (quality gate, conventions, no business features). |
| **`.cursorrules`** | Short Cursor / AI contract; detailed rules live in **`.cursor/rules/*.mdc`**. |
| **`.editorconfig`** | Cross-editor indentation and line endings. |
| **`scripts/`** | Automation that should behave the same locally and in CI (see `dev-check.sh`). |
| **`ibihub-cli/`** | Optional **Python package** (`pip install -e ./ibihub-cli`): **`ibihub --version`** (package version), **`ibihub doctor`** (Python, pip, Docker, Git checks), **`ibihub startproject <name>`** with **`--docker`**, **`--postgres`**, **`--jwt`** for extra scaffolds. New copies get a **“From Ibihub Bridge CLI”** section in root **`README.md`** (name, UTC timestamp, attribution). See **`ibihub-cli/README.md`**; template path override: **`IBIHUB_TEMPLATE_ROOT`**. |
| **`infrastructure/`** | Optional reference material (e.g. commented Postgres compose); not required to run Django. |
| **`.github/workflows/`** | CI: install, flake8, bandit, pip-audit, Django check, tests. |
| **`docs/`** | Deep dives: structure, security, API, tests, deployment (this folder). |
| **`backend/`** | The Django project: `manage.py`, dependencies, `config/`, `apps/`, templates, static. |

## Backend (`backend/`)

| Path | Responsibility |
|------|----------------|
| **`manage.py`** | CLI; defaults `DJANGO_SETTINGS_MODULE` to **`config.settings.dev`**. |
| **`requirements/`** | **`base.txt`** runtime; **`dev.txt`** base + lint/security (CI); **`prod.txt`** base + Gunicorn. |
| **`requirements.txt`** / **`requirements-dev.txt`** | Root shims (`-r requirements/base.txt` and `-r requirements/dev.txt`) for familiar `pip install -r …` commands. |
| **`flake8.ini`** | Lint configuration (invoked as `flake8 --config flake8.ini`). |
| **`pyproject.toml`** | Tooling fragments (e.g. Bandit). |
| **`.env` / `.env.example`** | Local secrets and documented variables (never commit `.env`). |
| **`config/`** | Project package: **URLs**, **WSGI/ASGI**, **settings** only—no domain business logic. |
| **`config/settings/`** | **`base.py`** (shared), **`dev.py`** (local), **`prod.py`** (production hardening). |
| **`apps/`** | Pluggable domain apps; each owns models, views, URLs, tests, migrations. |
| **`templates/`** | Project-wide templates (e.g. landing `home.html`). |
| **`static/`** | Project-level static assets collected via `STATICFILES_DIRS`. |
| **`staticfiles/`** | Output of `collectstatic` (gitignored). |
| **`media/`** | User uploads root (gitignored in typical deploy policies). |

## Domain apps (`backend/apps/`)

| App | Template role |
|-----|----------------|
| **`apps.core`** | Shared primitives (`TimeStampedModel`), operational endpoints (health), landing view. |
| **`apps.users`** | `AUTH_USER_MODEL`, JWT registration/login/profile API, admin registration. |
| **`apps.billing`** | Empty scaffold—**remove or rename** in forks that do not need a billing bounded context (no business logic included). |
| **`apps.analytics`** | Empty scaffold—**remove or rename** when unused (kept only as a structural example). |

Add new bounded contexts as **`apps/<name>/`**, register **`AppConfig`** in **`INSTALLED_APPS`**, expose **`urls.py`** with **`app_name`**, and include routes from **`config/urls.py`** under a stable prefix. The **Ibihub Bridge** name in templates and docs is **branding for this starter**; forks may global-rename for their product while keeping `config` / `apps` layout.

## Design rules (non-negotiable for the template)

1. **`config/` wires; `apps/` implements.** Do not grow “god modules” under `config/`.
2. **Settings are env-driven.** No secrets or environment-specific host logic committed in Python.
3. **Imports** use the `apps.*` namespace for clarity and safe refactors.
4. **Tests** live beside the code they protect under **`apps/<app>/tests/`**.

## Scripts

| Script | Purpose |
|--------|---------|
| **`scripts/dev-check.sh`** | From repo root: runs flake8, bandit, pip-audit, `manage.py check`, and `manage.py test` in `backend/`. |

## Infrastructure

Optional patterns only—see **`infrastructure/README.md`**. Production topology (Kubernetes, PaaS, VMs) is intentionally left to each organization.
