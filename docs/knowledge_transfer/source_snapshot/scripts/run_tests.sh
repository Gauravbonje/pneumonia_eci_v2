#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${ECI_PYTHON_BIN:-/Users/gauravyadav/miniconda3/envs/eci_v2/bin/python}"
PYTEST_BIN="${ECI_PYTEST_BIN:-/Users/gauravyadav/miniconda3/envs/eci_v2/bin/pytest}"

cd "$ROOT_DIR"
export PYTHONPATH="$ROOT_DIR"

echo "1. Research Regression Suite..."
"$PYTHON_BIN" -m unittest discover -s tests -v

echo "2. Platform Unit, Security & Integration Suite..."
"$PYTEST_BIN" tests/platform -v

echo "3. Frontend Typecheck, Vitest & ESLint..."
npm --prefix "$ROOT_DIR/apps/web" run typecheck
npm --prefix "$ROOT_DIR/apps/web" run test
npm --prefix "$ROOT_DIR/apps/web" run lint
