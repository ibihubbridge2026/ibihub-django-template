#!/usr/bin/env bash
# Local quality gate mirroring CI (run from repo root).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}/backend"

PY="python3"
[[ -x "./venv/bin/python" ]] && PY="./venv/bin/python"

echo "==> flake8"
flake8 --config flake8.ini --jobs 1 apps config

echo "==> bandit"
bandit -r apps config -f txt -ll -ii

echo "==> pip-audit"
mkdir -p .pip-audit-cache
pip-audit -r requirements/base.txt --cache-dir .pip-audit-cache

echo "==> django check"
python manage.py check

echo "==> django check --deploy (prod-like env)"
export DJANGO_SETTINGS_MODULE=config.settings.prod
export SECRET_KEY="$("${PY}" -c 'import secrets; print(secrets.token_urlsafe(64))')"
export ALLOWED_HOSTS=ci-template.invalid,www.ci-template.invalid
export DATABASE_URL="sqlite:////tmp/local_deploy_check.sqlite3"
export TRUST_SSL_PROXY_HEADERS=false
export SECURE_HSTS_PRELOAD=true
python manage.py check --deploy --fail-level WARNING
unset DJANGO_SETTINGS_MODULE SECRET_KEY ALLOWED_HOSTS DATABASE_URL TRUST_SSL_PROXY_HEADERS SECURE_HSTS_PRELOAD

echo "==> django test"
python manage.py test --verbosity 1

echo "All checks passed."
