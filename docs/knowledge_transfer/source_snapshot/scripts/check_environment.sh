#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${ECI_PYTHON_BIN:-/Users/gauravyadav/miniconda3/envs/eci_v2/bin/python}"

echo "=== ECI TrustOps Environment Check ==="
echo "Project root: $ROOT_DIR"

for cmd in node npm; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: Required command '$cmd' not found." >&2
    exit 1
  fi
done

if [ ! -x "$PYTHON_BIN" ]; then
  echo "ERROR: Python binary not found at $PYTHON_BIN" >&2
  exit 1
fi

FREE_KB=$(df -k "$ROOT_DIR" | awk 'NR==2 {print $4}')
FREE_GB=$(awk -v kb="$FREE_KB" 'BEGIN {printf "%.2f", kb / 1048576}')
echo "Free disk space: ${FREE_GB} GiB"
if awk -v kb="$FREE_KB" 'BEGIN {exit !(kb < 8388608)}'; then
  echo "ERROR: Less than 8 GiB free disk space remaining. Aborting unsafe startup." >&2
  exit 1
fi

if ! /opt/homebrew/opt/libpq/bin/pg_isready -h localhost -p 5432 >/dev/null 2>&1; then
  echo "WARNING: PostgreSQL is not accepting connections on localhost:5432."
else
  echo "PostgreSQL: ready on localhost:5432"
fi

if ! /opt/homebrew/bin/redis-cli -h 127.0.0.1 -p 6379 ping >/dev/null 2>&1; then
  echo "WARNING: Redis is not responding on 127.0.0.1:6379."
else
  echo "Redis: PONG on 127.0.0.1:6379"
fi

echo "Node: $(node -v) | npm: $(npm -v)"
echo "Python: $("$PYTHON_BIN" --version)"
