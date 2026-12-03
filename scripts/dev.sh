#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [[ ! -f "$ROOT/.env" && -f "$ROOT/.env.example" ]]; then
  echo "No .env found. Copy .env.example to .env and fill in provider keys."
fi

cleanup() {
  trap - EXIT INT TERM
  pids="$(jobs -p || true)"
  if [[ -n "${pids}" ]]; then
    # shellcheck disable=SC2086
    kill ${pids} 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

cd "$ROOT/backend"
uv sync --quiet
uv run uvicorn backend.api.app:app --reload --host 0.0.0.0 --port 7860 &

cd "$ROOT/web"
if [[ ! -d node_modules ]]; then
  npm install
fi
npm run dev &

echo "Backend http://localhost:7860  Web http://localhost:3000"
wait
