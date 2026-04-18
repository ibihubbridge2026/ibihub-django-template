# Contributing to Ibihub Bridge Django Enterprise Template

This project is a **reusable template**: contributions should improve **architecture, security, developer experience, and documentation**—not add product-specific business features.

## Before you start

- Read **`README.md`**, **`docs/PROJECT_STRUCTURE.md`**, and **`docs/SECURITY_NOTES.md`**.
- Use **Python 3.12+** and a virtual environment under `backend/venv` (or your own path; never commit `venv/`).
- Optional: install **`ibihub-cli`** with **`pip install -e ./ibihub-cli`** to run **`ibihub doctor`**, **`ibihub --version`**, or **`ibihub startproject`** while working on scaffolding (see **`ibihub-cli/README.md`**).

## Local setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements/dev.txt
cp .env.example .env       # optional
python manage.py migrate
```

## Quality gate (required for PRs)

From repository root:

```bash
./scripts/dev-check.sh
```

Or manually from `backend/`:

```bash
flake8 --config flake8.ini --jobs 1 apps config
bandit -r apps config -f txt -ll -ii
mkdir -p .pip-audit-cache && pip-audit -r requirements/base.txt --cache-dir .pip-audit-cache
python manage.py check
python manage.py test
```

CI runs the same checks in **`.github/workflows/ci.yml`**.

## Code conventions

- **Imports:** Prefer `from apps.<domain>.…` for project code.
- **Line length:** 100 characters (see **`backend/flake8.ini`**).
- **Settings:** Shared defaults in `base.py`; only `dev.py` / `prod.py` for environment differences.
- **Tests:** Add or update tests under `apps/<app>/tests/` for fixes and contract changes (`docs/TESTS.md`).

## Commits and reviews

- Use clear, imperative commit messages.
- PR description should state **what** changed and **why** (security/maintainability rationale where relevant).
- Do not commit `.env`, database files, or collected static artifacts.

## Documentation

- User-facing template changes should update **`README.md`** and the relevant file under **`docs/`**.
- New optional tooling (Docker, K8s) belongs under **`infrastructure/`** with explanation in `infrastructure/README.md`.

Thank you for keeping the template boring, safe, and easy to adopt.

## License (forking and redistribution)

The repository root **`LICENSE`** is the **MIT License**, which is the usual choice for a **public, reusable** company starter template: recipients may use, modify, and redistribute the code with minimal conditions, and it interoperates cleanly with other common open-source licenses.

Use a **private repository and a proprietary or internal license** written by counsel only when the template must **not** be open-sourced or you are **not** willing to grant those broad rights to recipients. MIT is inappropriate if you intend to restrict copying—do not apply MIT in that case.
