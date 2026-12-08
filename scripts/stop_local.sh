#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNTIME_DIR="$ROOT_DIR/.runtime"

stop_service() {
  local name="$1"
  local pid_file="$RUNTIME_DIR/${name}.pid"
  if [ ! -f "$pid_file" ]; then
    echo "$name: not tracked"
    return 0
  fi
  local pid
  pid="$(cat "$pid_file")"
  if kill -0 "$pid" >/dev/null 2>&1; then
    kill "$pid" >/dev/null 2>&1 || true
    for _ in 1 2 3 4 5; do
      if ! kill -0 "$pid" >/dev/null 2>&1; then
        break
      fi
      sleep 1
    done
    if kill -0 "$pid" >/dev/null 2>&1; then
      kill -9 "$pid" >/dev/null 2>&1 || true
    fi
    echo "Stopped $name (PID $pid)."
  else
    echo "$name: stale PID file cleaned."
  fi
  rm -f "$pid_file"
}

stop_service "web"
stop_service "worker"
stop_service "api"
