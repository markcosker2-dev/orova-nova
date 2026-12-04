#!/usr/bin/env bash
# One-command setup for Nova (program 2026-12, Phase 1, item 5).
#
#   bash scripts/setup.sh            # venv + deps + gates + dry run
#   bash scripts/setup.sh --tests    # ...and the full pytest suite
#   bash scripts/setup.sh --no-venv  # install into the current Python
#
# Works on Linux, macOS and Git Bash on Windows. It never reads, creates or
# edits .env, never starts the app (startup re-registers the production
# Telegram webhook), and makes no network calls except pip's downloads.
# Re-running it is safe.
set -euo pipefail

cd "$(dirname "$0")/.."
ROOT="$(pwd)"

USE_VENV=1
RUN_TESTS=0
for arg in "$@"; do
  case "$arg" in
    --no-venv) USE_VENV=0 ;;
    --tests) RUN_TESTS=1 ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

step() { printf '\n==> %s\n' "$*"; }

# ── 1. Python 3.11+ ────────────────────────────────────────────────────
PY=""
for candidate in python3 python py python3.11; do
  if command -v "$candidate" >/dev/null 2>&1 &&
     "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    PY="$candidate"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Python 3.11 or newer is required (CI uses 3.11)." >&2
  exit 1
fi
step "Using $("$PY" --version) ($PY)"

# ── 2. Virtual environment ─────────────────────────────────────────────
if [ "$USE_VENV" = 1 ]; then
  if [ ! -d .venv ]; then
    step "Creating .venv"
    "$PY" -m venv .venv
  fi
  if [ -x .venv/bin/python ]; then PY="$ROOT/.venv/bin/python";
  else PY="$ROOT/.venv/Scripts/python.exe"; fi   # Windows
  if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
    echo "The existing .venv uses Python older than 3.11. Delete .venv and re-run." >&2
    exit 1
  fi
fi

# ── 3. Dependencies (same set CI installs) ─────────────────────────────
step "Installing requirements.txt + pytest + pytest-asyncio"
if [ "$USE_VENV" = 1 ]; then "$PY" -m pip install --quiet --upgrade pip; fi
"$PY" -m pip install --quiet -r requirements.txt pytest pytest-asyncio

# From here on, nothing may read the production .env.
export PYTHON_DOTENV_DISABLED=1

# ── 4. Gates ───────────────────────────────────────────────────────────
step "Secret scan"
"$PY" scripts/check_secrets.py
step "Knowledge compiler check"
"$PY" scripts/compile_knowledge.py --check

# ── 5. Dry run of every worker lane (temp DB, network blocked) ─────────
step "Dry run: every worker lane, zero real sends"
"$PY" scripts/dry_run.py

# ── 6. Optional full suite ─────────────────────────────────────────────
if [ "$RUN_TESTS" = 1 ]; then
  step "Full test suite"
  "$PY" -m pytest tests -q
fi

step "Setup complete."
if [ ! -f .env ]; then
  echo "No .env found. To run the app locally, copy .env.example to .env and fill it in."
  echo "Keep ZERO_BUDGET_MODE=1 and CALLS_AUTOPILOT=0."
else
  echo ".env exists and was not touched."
fi
echo "Next: bash scripts/run_dry.sh  (re-run the dry run any time)"
