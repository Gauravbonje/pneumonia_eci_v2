#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${ECI_PYTHON_BIN:-/Users/gauravyadav/miniconda3/envs/eci_v2/bin/python}"
ALEMBIC_BIN="${ECI_ALEMBIC_BIN:-/Users/gauravyadav/miniconda3/envs/eci_v2/bin/alembic}"

cd "$ROOT_DIR"
bash "$ROOT_DIR/scripts/check_environment.sh"

if ! /opt/homebrew/bin/redis-cli -h 127.0.0.1 -p 6379 ping >/dev/null 2>&1; then
  echo "Starting local Redis server..."
  /opt/homebrew/bin/redis-server --daemonize yes --bind 127.0.0.1 --port 6379 --dir /opt/homebrew/var/db/redis
fi

PYTHONPATH="$ROOT_DIR" "$PYTHON_BIN" "$ROOT_DIR/scripts/bootstrap_env_and_db.py"
PYTHONPATH="$ROOT_DIR" "$ALEMBIC_BIN" upgrade head
PYTHONPATH="$ROOT_DIR" "$PYTHON_BIN" "$ROOT_DIR/scripts/seed_demo.py"

echo "Local setup complete. Demo credentials stored securely in .demo_credentials.local.json"
