#!/usr/bin/env bash
# Dry run of every Nova worker lane with zero real sends (program 2026-12,
# Phase 1, item 6). Temp DB, network blocked, .env never read.
#
#   bash scripts/run_dry.sh            # human-readable report
#   bash scripts/run_dry.sh --json     # full report as JSON
#   bash scripts/run_dry.sh --keep-db  # keep the temp DB to inspect
#
# Exit code 0 = PASS, 1 = FAIL. See scripts/dry_run.py for what is checked.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -x .venv/bin/python ]; then PY=.venv/bin/python
elif [ -x .venv/Scripts/python.exe ]; then PY=.venv/Scripts/python.exe
elif command -v python3 >/dev/null 2>&1; then PY=python3
else PY=python; fi

PYTHON_DOTENV_DISABLED=1 exec "$PY" scripts/dry_run.py "$@"
