#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNTIME_DIR="$ROOT_DIR/.runtime"
PYTHON_BIN="${ECI_PYTHON_BIN:-/Users/gauravyadav/miniconda3/envs/eci_v2/bin/python}"
CELERY_BIN="${ECI_CELERY_BIN:-/Users/gauravyadav/miniconda3/envs/eci_v2/bin/celery}"

mkdir -p "$RUNTIME_DIR"
cd "$ROOT_DIR"

bash "$ROOT_DIR/scripts/check_environment.sh"

if [ ! -f "$ROOT_DIR/.env" ]; then
  echo "ERROR: .env missing. Run bash scripts/setup_local.sh first." >&2
  exit 1
fi

if ! /opt/homebrew/opt/libpq/bin/pg_isready -h localhost -p 5432 >/dev/null 2>&1; then
  echo "ERROR: PostgreSQL must be running on localhost:5432 before starting TrustOps." >&2
  exit 1
fi

if ! /opt/homebrew/bin/redis-cli -h 127.0.0.1 -p 6379 ping >/dev/null 2>&1; then
  /opt/homebrew/bin/redis-server --daemonize yes --bind 127.0.0.1 --port 6379 --dir /opt/homebrew/var/db/redis
fi

start_service() {
  local name="$1"
  local pid_file="$RUNTIME_DIR/${name}.pid"
  local log_file="$RUNTIME_DIR/${name}.log"
  shift
  if [ -f "$pid_file" ] && kill -0 "$(cat "$pid_file")" >/dev/null 2>&1; then
    echo "$name is already running (PID $(cat "$pid_file"))."
    return 0
  fi
  nohup "$@" </dev/null >"$log_file" 2>&1 &
  echo $! >"$pid_file"
  echo "Started $name (PID $(cat "$pid_file"))."
}

if lsof -i :8000 -sTCP:LISTEN >/dev/null 2>&1 && [ ! -f "$RUNTIME_DIR/api.pid" ]; then
  echo "ERROR: Port 8000 is already occupied by an unrelated process." >&2
  exit 1
fi
if lsof -i :3000 -sTCP:LISTEN >/dev/null 2>&1 && [ ! -f "$RUNTIME_DIR/web.pid" ]; then
  echo "ERROR: Port 3000 is already occupied by an unrelated process." >&2
  exit 1
fi

export PYTHONPATH="$ROOT_DIR"
start_service "api" "$PYTHON_BIN" -m uvicorn apps.api.app.main:app --host 127.0.0.1 --port 8000
start_service "worker" "$CELERY_BIN" -A apps.worker.celery_app:celery_app worker --pool=solo --concurrency=1 -Q eci_inference --loglevel=info
start_service "web" "$ROOT_DIR/apps/web/node_modules/.bin/next" start "$ROOT_DIR/apps/web" -p 3000

sleep 2
bash "$ROOT_DIR/scripts/status_local.sh"
