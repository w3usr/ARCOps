#!/usr/bin/env bash
# Everything CI will run, in about two minutes.
#
# The two test suites are independent of each other, and inside each one the tests are
# independent too: the application tests share nothing, and the accessibility sweep is one
# browser per role, each mostly waiting rather than computing. So both fan out across cores
# (pytest-xdist), and the two run at the same time as each other.
#
#   tools/check.sh          everything
#   tools/check.sh quick    lint, guards, and the application tests; no browser
set -uo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin
QUICK="${1:-}"
fail=0
# WeasyPrint finds Homebrew's libraries on a Mac only through this variable, and macOS drops it
# when a script runs under /bin/bash, so it is set here rather than in the caller's shell.
if [[ "$(uname)" == Darwin && -d /opt/homebrew/lib ]]; then
    export DYLD_FALLBACK_LIBRARY_PATH="${DYLD_FALLBACK_LIBRARY_PATH:-/opt/homebrew/lib}"
fi

step() { printf '\n\033[1;35m==> %s\033[0m\n' "$1"; }

step "Lint and format"
$PY/ruff check . && $PY/ruff format --check . || fail=1
npx --yes prettier@3.6.2 --check static/css static/js static/sw.js || fail=1
# The templates' lint and format (djLint, pinned in requirements-dev; technical addendum A20).
$PY/djlint templates --lint || fail=1
$PY/djlint templates --check || fail=1

step "Repository guards"
for g in check_club_neutral check_no_requirement_ids check_interface check_no_attributions \
    check_migrations_deploy_safe; do
    bash "tools/$g.sh" || fail=1
done

step "The club's own words for a dependency's strings"
$PY/python manage.py compile_locale --settings=config.settings.test || fail=1

step "Types on the whole application (mypy, non-strict; technical addenda A22, A40)"
$PY/mypy || fail=1

step "Migrations are in step with the models"
$PY/python manage.py makemigrations --check --dry-run --settings=config.settings.test || fail=1

if [[ "$QUICK" == "quick" ]]; then
    step "Application tests"
    $PY/python -m pytest apps -q -p no:warnings -n auto --cov --cov-report= || fail=1
else
    step "Application tests and the accessibility sweep, together"
    $PY/python -m pytest apps -q -p no:warnings -n auto --cov --cov-report= > /tmp/arcops-apps.$$ 2>&1 &
    apps=$!
    $PY/python -m pytest tools/a11y -q -p no:warnings -n auto > /tmp/arcops-a11y.$$ 2>&1 &
    a11y=$!
    wait $apps || fail=1
    tail -3 "/tmp/arcops-apps.$$"; rm -f "/tmp/arcops-apps.$$"
    wait $a11y || fail=1
    tail -3 "/tmp/arcops-a11y.$$"; rm -f "/tmp/arcops-a11y.$$"
fi

step "Coverage: the service layer at 80 % or more (TR-35)"
$PY/coverage report --include='apps/*/services.py,apps/*/services/*.py' --fail-under=80 | tail -1 || fail=1
$PY/coverage report | tail -1

if (( fail )); then printf '\n\033[1;31msomething failed\033[0m\n'; exit 1; fi
printf '\n\033[1;32mall clear\033[0m\n'
